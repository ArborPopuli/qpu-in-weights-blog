"""qpu_v4_fast2q.py -- numba kernels for swap / general 2-qubit gate.

Replaces the numpy fancy-indexing paths in QPU.swap / QPU.apply2 (~16x slower).

Convention (matches QPU.apply2 exactly): for qubits (a,b) the 4x4 acts in the
"natural" order  index = a*2 + b  ->  basis (00, 01, 10, 11), i.e. b is the low bit.
"""
import numpy as np
from numba import njit, prange


@njit(parallel=True, fastmath=True)
def _k_swap(psi, amask, bmask):
    for i in prange(psi.shape[0]):
        if (i & amask) != 0 and (i & bmask) == 0:
            j = (i ^ amask) | bmask
            tmp = psi[i]; psi[i] = psi[j]; psi[j] = tmp


@njit(parallel=True, fastmath=True)
def _k_apply2(psi, amask, bmask, u):
    """apply a 4x4 u (flattened row-major) in the order index = a*2 + b."""
    N = psi.shape[0]
    allm = amask | bmask
    for i in prange(N):
        if (i & allm) == 0:
            i0 = i
            i1 = i | bmask
            i2 = i | amask
            i3 = i | amask | bmask
            a0 = psi[i0]; a1 = psi[i1]; a2 = psi[i2]; a3 = psi[i3]
            psi[i0] = u[0]*a0 + u[1]*a1 + u[2]*a2 + u[3]*a3
            psi[i1] = u[4]*a0 + u[5]*a1 + u[6]*a2 + u[7]*a3
            psi[i2] = u[8]*a0 + u[9]*a1 + u[10]*a2 + u[11]*a3
            psi[i3] = u[12]*a0 + u[13]*a1 + u[14]*a2 + u[15]*a3


def swap(qpu, a, b):
    _k_swap(qpu.psi, 1 << a, 1 << b)


def apply2(qpu, a, b, U4):
    u = np.ascontiguousarray(U4, dtype=np.complex64).ravel()
    _k_apply2(qpu.psi, 1 << a, 1 << b, u)
