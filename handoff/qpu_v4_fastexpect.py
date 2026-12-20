"""qpu_v4_fastexpect.py -- numba expectation value + fast measurement.

Replaces the numpy einsum path in QPU.expectation (allocates a copy per term)
and the mask/rescale in QPU.measure.
"""
import numpy as np
from numba import njit, prange


@njit(parallel=True, fastmath=True)
def _k_expect(psi, xmask, zmask, ymask):
    """<psi|P|psi> for P = X^xmask Z^zmask Y^ymask (disjoint bit masks).

    Correct Y handling: Y|0> = i|1>, Y|1> = -i|0>  -> factor i*(-1)^bit.
    Returns the real part (the expectation is real for a Pauli string).
    """
    N = psi.shape[0]
    out = np.zeros(N, dtype=np.float64)
    for i in prange(N):
        j = i ^ xmask ^ ymask
        sgn = 1.0
        zz = i & zmask
        par = 0
        k = 0
        while (1 << k) < N:
            par += (zz >> k) & 1
            k += 1
        if par % 2 == 1:
            sgn = -1.0
        # Y contributes i * (-1)^bit  -> for a real part we need the imaginary
        # component of conj(psi[i])*psi[j] when ymask != 0.
        a = psi[i]; b = psi[j]
        re = a.real * b.real + a.imag * b.imag
        im = a.real * b.imag - a.imag * b.real
        if ymask != 0:
            out[i] = sgn * im * (1.0 if ((i & ymask) == 0) else -1.0)
        else:
            out[i] = sgn * re
    return out.sum()


@njit(parallel=True, fastmath=True)
def _k_measure_prob(psi, mask):
    """P(q=1) for qubit whose bit-mask is `mask`."""
    N = psi.shape[0]
    acc = np.zeros(1, dtype=np.float64)
    for i in prange(N):
        if (i & mask) != 0:
            a = psi[i]
            acc[0] += a.real*a.real + a.imag*a.imag
    return acc[0]


@njit(parallel=True, fastmath=True)
def _k_zero_outcome(psi, mask, outcome):
    """Zero the components inconsistent with the measured outcome."""
    N = psi.shape[0]
    for i in prange(N):
        if outcome == 0 and (i & mask) != 0: psi[i] = 0
        if outcome == 1 and (i & mask) == 0: psi[i] = 0
