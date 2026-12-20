"""Suzuki-Trotter TFIM time evolution on QPU-v4 engine (verified in round 3)."""
import numpy as np
from scipy.sparse.linalg import expm_multiply
from scipy.sparse import csr_matrix, kron
from qpu_v4_engine import QPU


def trotter_tfim(q, edges, h, t, steps):
    """2nd-order symmetric Trotter for H = -sum ZZ - h sum X."""
    dt = t / steps
    for _ in range(steps):
        half = dt / 2
        for (i, j) in edges:
            q.cnot(i, j); q.g1("Rz", j, -2 * half); q.cnot(i, j)
        for k in range(q.n):
            q.g1("Rx", k, -2 * h * dt)
        for (i, j) in edges:
            q.cnot(i, j); q.g1("Rz", j, -2 * half); q.cnot(i, j)


if __name__ == "__main__":
    n = 10; edges = [(i, (i + 1) % n) for i in range(n)]; h = 1.0
    Z = np.diag([1, -1]); X = np.array([[0, 1], [1, 0]])
    def op_sparse(n, mats):
        M = csr_matrix([[1]])
        for k in reversed(range(n)): M = kron(M, csr_matrix(mats.get(k, np.eye(2))))
        return M
    H = csr_matrix((1 << n, 1 << n), dtype=complex)
    for (i, j) in edges: H = H - op_sparse(n, {i: Z, j: Z})
    for k in range(n): H = H - h * op_sparse(n, {k: X})
    psi0 = np.zeros(1 << n, np.complex64); psi0[0] = 1
    ex = expm_multiply(-1j * H * 1.0, psi0).astype(np.complex64)
    for steps in [10, 20, 40]:
        q = QPU(n); trotter_tfim(q, edges, h, 1.0, steps)
        print("steps=%d err %.3e" % (steps, np.abs(q.psi - ex).max()))
