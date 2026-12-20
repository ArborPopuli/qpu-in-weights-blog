"""baseline_numpy.py -- an independent, standard-library statevector simulator (plain numpy).
Index: psi index = sum b_q 2^q (qubit q is bit q, LSB = qubit 0).
"""
import numpy as np


def _axis(n, q):
    return n - 1 - q          # after reshape([2]*n), axis 0 = MSB = qubit n-1


def apply1(psi, n, q, U):
    psi = psi.reshape([2] * n)
    psi = np.tensordot(psi, np.asarray(U, np.complex64), axes=([_axis(n, q)], [1]))
    psi = np.moveaxis(psi, -1, _axis(n, q))
    return psi.reshape(-1)


def cnot(psi, n, c, t):
    psi = psi.reshape([2] * n)
    psi = np.moveaxis(psi, [_axis(n, c), _axis(n, t)], [0, 1])
    rest = 2 ** (n - 2)
    psi = psi.reshape(2, 2, rest).transpose(1, 0, 2).reshape([2] * n)
    psi = np.moveaxis(psi, [0, 1], [_axis(n, c), _axis(n, t)])
    return psi.reshape(-1)
