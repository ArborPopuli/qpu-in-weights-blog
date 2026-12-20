"""QPU-v4 engine (v0.2): numba kernels, statevector quantum computer."""
import numpy as np
from numba import njit, prange

H = np.array([[1,1],[1,-1]], dtype=np.complex64)/np.sqrt(np.complex64(2))
X = np.array([[0,1],[1,0]], dtype=np.complex64)
Y = np.array([[0,-1j],[1j,0]], dtype=np.complex64)
Z = np.diag([1,-1]).astype(np.complex64)
T = np.diag([1.0, np.exp(1j*np.pi/4)]).astype(np.complex64)

def Ph(a):  return np.diag([1.0, np.exp(1j*a)]).astype(np.complex64)
def Rx(t):
    c, s = np.cos(t/2), np.sin(t/2)
    return np.array([[c, -1j*s], [-1j*s, c]], dtype=np.complex64)
def Ry(t):
    c, s = np.cos(t/2), np.sin(t/2)
    return np.array([[c, -s], [s, c]], dtype=np.complex64)
def Rz(t):
    return np.diag([np.exp(-1j*t/2), np.exp(1j*t/2)]).astype(np.complex64)

G1 = {"H":H, "X":X, "Y":Y, "Z":Z, "T":T}

@njit(parallel=True, fastmath=True)
def _k_apply1(psi, mask, shift, u00, u01, u10, u11):
    m1 = mask - 1
    half = psi.shape[0] >> 1
    for i in prange(half):
        low = i & m1
        high = i >> shift
        i0 = (high << (shift + 1)) | low
        i1 = i0 | mask
        a = psi[i0]; b = psi[i1]
        psi[i0] = u00*a + u01*b
        psi[i1] = u10*a + u11*b

@njit(parallel=True, fastmath=True)
def _k_cnot(psi, cmask, tmask):
    for i in prange(psi.shape[0]):
        if (i & cmask) != 0 and (i & tmask) == 0:
            j = i | tmask
            tmp = psi[i]; psi[i] = psi[j]; psi[j] = tmp

@njit(parallel=True, fastmath=True)
def _k_phase(psi, mask, ph):
    for i in prange(psi.shape[0]):
        if (i & mask) != 0:
            psi[i] *= ph

@njit(parallel=True, fastmath=True)
def _k_cp(psi, cmask, tmask, ph):
    for i in prange(psi.shape[0]):
        if (i & cmask) != 0 and (i & tmask) != 0:
            psi[i] *= ph


class QPU:
    def __init__(self, n, seed=None):
        self.n = n; self.N = 1 << n
        self.rng = np.random.default_rng(seed)
        self.psi = np.zeros(self.N, dtype=np.complex64); self.psi[0] = 1
        self._hi = [1 << (n-q-1) for q in range(n)]
        self._lo = [1 << q for q in range(n)]

    def _a1(self, q, U):
        _k_apply1(self.psi, 1 << q, q,
                  np.complex64(U[0,0]), np.complex64(U[0,1]),
                  np.complex64(U[1,0]), np.complex64(U[1,1]))

    def u(self, q, U): self._a1(q, U)

    def g1(self, name, q, theta=None):
        if name == "P": U = Ph(theta)
        elif name == "Rx": U = Rx(theta)
        elif name == "Ry": U = Ry(theta)
        elif name == "Rz": U = Rz(theta)
        else: U = G1[name]
        self._a1(q, U)

    def cnot(self, c, t): _k_cnot(self.psi, 1 << c, 1 << t)

    def cp(self, c, t, phi):
        _k_cp(self.psi, 1 << c, 1 << t, np.complex64(np.exp(1j*phi)))

    def swap(self, a, b):
        v = self.psi.reshape(-1)
        # swap qubit a,b by 4-way index arithmetic (a,b arbitrary)
        N = self.N; ia = 1 << a; ib = 1 << b
        idx = np.arange(N)
        need = ((idx >> a) & 1) != ((idx >> b) & 1)
        j = idx[need] ^ ia ^ ib
        tmp = self.psi[idx[need]].copy(); self.psi[idx[need]] = self.psi[j]; self.psi[j] = tmp

    def apply2(self, a, b, U4):
        ia = 1 << a; ib = 1 << b
        idx = np.arange(self.N); rest = idx & ~(ia | ib); base = np.unique(rest)
        cols = [base, base|ia, base|ib, base|ia|ib]
        M = self.psi[cols][[0,2,1,3]]
        out = (U4 @ M)[[0,2,1,3]]
        for k, col in enumerate(cols): self.psi[col] = out[k]

    def measure(self, q):
        hi = self._hi[q]; lo = self._lo[q]
        v = self.psi.reshape(hi, 2, lo)
        p1 = float(np.sum(np.abs(v[:,1,:])**2))
        r = int(self.rng.random() < p1)
        if r == 0: v[:,1,:] = 0
        else: v[:,0,:] = 0
        self.psi /= np.linalg.norm(self.psi)
        return r

    def reset(self, q):
        r = self.measure(q)
        if r: self._a1(q, X)
        return r

    def shots(self, k):
        p = np.abs(self.psi)**2
        c = np.cumsum(p); c /= c[-1]
        u = self.rng.random(k)
        return np.searchsorted(c, u).astype(np.int64)

    def expectation(self, terms):
        out = 0.0
        for coeff, ops in terms:
            v = self.psi.copy()
            for q, p in ops:
                hi = self._hi[q]; lo = self._lo[q]
                v = np.einsum('ij,ajk->aik', {"X":X,"Y":Y,"Z":Z}[p], v.reshape(hi,2,lo), optimize=True).reshape(-1)
            out += coeff*np.real(np.vdot(self.psi, v))
        return float(out)


def run_json(spec):
    q = QPU(spec["n"], spec.get("seed"))
    c = {}
    for op in spec["ops"]:
        name = op[0]
        if name in ("H","X","Y","Z","T"): q.g1(name, op[1])
        elif name in ("P","Rx","Ry","Rz"): q.g1(name, op[1], op[2])
        elif name == "CNOT": q.cnot(op[1], op[2])
        elif name == "CP": q.cp(op[1], op[2], op[3])
        elif name == "MEASURE": c[op[2]] = q.measure(op[1])
        elif name == "RESET": q.reset(op[1])
        elif name == "IF":
            if c.get(op[1]) == op[2]: q.g1(op[3][0], op[3][1])
        else: raise ValueError(name)
    out = {"state": q.psi, "probs": np.abs(q.psi)**2, "classical": c}
    if "shots" in spec: out["shots"] = q.shots(spec["shots"])
    return out
