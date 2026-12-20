"""qpu_v4_hamiltonian.py -- Pauli-string Hamiltonians on the statevector engine."""
import numpy as np
from numba import njit

@njit
def _apply_term(v, pstr, coeff, out):
    n = pstr.shape[0]; N = v.shape[0]
    for i in range(N):
        j = i; ph = 1.0 + 0j
        for k in range(n):
            c = pstr[k]
            if c == 0: continue
            bit = (i >> k) & 1
            if c == 1: j ^= (1 << k)
            elif c == 2:
                j ^= (1 << k); ph *= (1j if bit == 0 else -1j)
            else: ph *= (1.0 if bit == 0 else -1.0)
        out[j] += coeff * ph * v[i]

@njit
def h_matvec(v, pstrs, coeffs):
    out = np.zeros_like(v)
    for t in range(pstrs.shape[0]):
        _apply_term(v, pstrs[t], coeffs[t], out)
    return out

def lanczos(matvec, N, iters=80, seed=1):
    rng = np.random.default_rng(seed)
    q = rng.normal(size=N) + 1j * rng.normal(size=N); q /= np.linalg.norm(q)
    Qs = [q.copy()]; al = []; be = []
    for it in range(iters):
        w = matvec(q); a = np.vdot(q, w).real; al.append(a)
        w = w - a * q - (be[-1] * Qs[-2] if len(Qs) >= 2 else 0)
        b = np.linalg.norm(w)
        if b < 1e-14: break
        be.append(b); q = w / b; Qs.append(q)
    m = len(al)
    T = np.diag(al) + np.diag(be[:m-1], 1) + np.diag(be[:m-1], -1)
    return np.linalg.eigvalsh(T), al, be, Qs

def ritz_enclosure(matvec, N, iters=80, seed=1):
    e, al, be, Qs = lanczos(matvec, N, iters, seed)
    m = len(al)
    T = np.diag(al) + np.diag(be[:m-1], 1) + np.diag(be[:m-1], -1)
    w, U = np.linalg.eigh(T)
    v = sum(U[k, 0] * Qs[k] for k in range(m)); v /= np.linalg.norm(v)
    mu = np.vdot(v, matvec(v)).real
    r = np.linalg.norm(matvec(v) - mu * v)
    return mu, r, mu - r, mu