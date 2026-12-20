"""quick smoke test for the QPU-v4 bundle: python smoke_test.py"""
import numpy as np
from qpu_v4_engine import QPU

# Bell via engine
q = QPU(2); q.g1("H", 0); q.cnot(0, 1)
p = np.abs(q.psi) ** 2
assert abs(p[0] - .5) < 1e-6 and abs(p[3] - .5) < 1e-6
print("engine Bell OK")

# MPS small
from mps_sim import MPS, Ry, CNOT4
m = MPS(2, chi=8)
m.g1(0, Ry(np.pi / 2)); m.g2(0, CNOT4)
print("MPS loaded OK")

# Clifford small
from clifford_stab import StabVec
s = StabVec(4); s.h(0); s.cnot(0, 1)
print("Clifford loaded OK")

# sparse small
from sparse_sim import SVec
sp = SVec(2); sp.h(0); sp.cnot(0, 1)
print("sparse loaded OK; support =", len(sp.idx))

# circuit driver small
import qpu_v4_circuit_driver as cd
print("circuit driver loaded OK")
