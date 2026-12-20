"""qpu_v4_looped.py -- looped (weight-shared) block + Grover-as-a-loop.

Loop transformer analogue: ONE fixed block applied T times; T is a runtime choice.
Canonical case: the Grover iteration is one block, looped T times.
"""
import numpy as np


def xor_from_marked(q, n, marked):
    for i in range(n):
        if ((marked >> i) & 1) == 0:
            q.g1("X", i)


def grover_iter(q, n, marked):
    """one Grover iteration = one loop block."""
    xor_from_marked(q, n, marked)
    q.psi[(1 << n) - 1] *= -1.0
    xor_from_marked(q, n, marked)
    for i in range(n):
        q.g1("H", i)
    q.psi[0] *= -1.0
    for i in range(n):
        q.g1("H", i)


def looped_block(q, n, T, block):
    """apply a fixed block T times (weight sharing = loop)."""
    for _ in range(T):
        block(q)
    return q.psi
