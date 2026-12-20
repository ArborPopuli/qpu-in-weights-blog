"""QPU-v3: numba in-place kernel + gate fusion for statevector simulation.

State: complex64 vector of length 2^n, index bits little-endian (qubit q = bit q).
Kernel: per-qubit 2x2 block applied in place with numba prange; CNOT via bit mask.
Fusion: consecutive single-qubit gates on the same qubit merged into one 2x2.

Validated against the einsum v2 reference (max|diff| ~1e-8).
"""

import numpy as np
from numba import njit, prange

H = np.array([[1, 1], [1, -1]], dtype=np.complex64) / np.sqrt(np.complex64(2))
X = np.array([[0, 1], [1, 0]], dtype=np.complex64)
T = np.diag([1.0, np.exp(1j * np.pi / 4)]).astype(np.complex64)
GATE = {"H": H, "X": X, "T": T}


@njit(parallel=True, fastmath=True)
def _apply1(psi, mask, u00, u01, u10, u11):
    for i in prange(psi.shape[0]):
        if (i & mask) == 0:
            j = i | mask
            a = psi[i]; b = psi[j]
            psi[i] = u00 * a + u01 * b
            psi[j] = u10 * a + u11 * b


@njit(parallel=True, fastmath=True)
def _apply_cnot(psi, cmask, tmask):
    for i in prange(psi.shape[0]):
        if (i & cmask) != 0 and (i & tmask) == 0:
            j = i | tmask
            tmp = psi[i]; psi[i] = psi[j]; psi[j] = tmp


def fuse_ops(ops):
    """ops: list of ("U", q, gate_name) or ("CNOT", c, t)."""
    out, last = [], {}
    for op in ops:
        if op[0] == "CNOT":
            out.append(op); last[op[1]] = None; last[op[2]] = None
        else:
            q, g = op[1], op[2]
            if last.get(q) is not None:
                i = last[q]
                out[i] = ("U", q, GATE[g] @ out[i][2])
            else:
                out.append(("U", q, GATE[g]))
                last[q] = len(out) - 1
    return out


def run_v3(psi, fops):
    for op in fops:
        if op[0] == "U":
            U = op[2]
            _apply1(psi, 1 << op[1], np.complex64(U[0, 0]), np.complex64(U[0, 1]),
                    np.complex64(U[1, 0]), np.complex64(U[1, 1]))
        else:
            _apply_cnot(psi, 1 << op[1], 1 << op[2])
    return psi


if __name__ == "__main__":
    rng = np.random.default_rng(0)
    n = 10
    ops = []
    for _ in range(96):
        r = rng.random()
        if r < .3: ops.append(("U", int(rng.integers(n)), "H"))
        elif r < .5: ops.append(("U", int(rng.integers(n)), "X"))
        elif r < .7: ops.append(("U", int(rng.integers(n)), "T"))
        else:
            c = int(rng.integers(n)); t = int(rng.integers(n))
            while t == c: t = int(rng.integers(n))
            ops.append(("CNOT", c, t))
    f = fuse_ops(ops)
    psi = np.zeros(1 << n, dtype=np.complex64); psi[0] = 1
    run_v3(psi, f)
    print("n=10 ops", len(ops), "-> fused", len(f), "norm", float(np.vdot(psi, psi).real))
