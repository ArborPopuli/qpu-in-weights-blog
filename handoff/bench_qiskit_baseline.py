"""Apples-to-apples 6-qubit 24-gate baseline: our engine/driver vs qiskit-Aer.

Circuit: 12 H + 12 CNOT, exactly as in preprint S12.1 and qpu_v4_circuit_driver.
Scope (all three paths): n=6, 24 gates, complex amplitudes, same gate order,
statevector simulation, wall time on one machine. Not a quantum advantage claim.

Usage: python bench_qiskit_baseline.py [--reps N]
"""
import argparse, json, time, sys
import numpy as np

from qpu_v4_engine import QPU, H
from qpu_v4_circuit_driver import run_circuit
from qiskit import QuantumCircuit, transpile
from qiskit.quantum_info import Statevector
from qiskit_aer import AerSimulator

# 24-gate circuit: 12 H (one per qubit, twice) interleaved with 12 CNOT.
# This is the same pattern used in the preprint's dense-unitary check (S12.1).
OPS = []
for q in range(6):
    OPS.append(("H", q))
for q in range(6):
    OPS.append(("CNOT", q, (q + 1) % 6))
for q in range(6):
    OPS.append(("H", q))
for q in range(6):
    OPS.append(("CNOT", (q + 2) % 6, q))


def our_state():
    q = QPU(6)
    for op in OPS:
        if op[0] == "H":
            q.g1("H", op[1])
        else:
            q.cnot(op[1], op[2])
    return q.psi.copy()


def our_driver_state():
    psi = np.zeros(64, dtype=np.complex64)
    psi[0] = 1
    code = np.zeros(24, dtype=np.int64)
    q1 = np.zeros(24, dtype=np.int64)
    q2 = np.zeros(24, dtype=np.int64)
    U = np.zeros((24, 4), dtype=np.complex64)
    for k, op in enumerate(OPS):
        if op[0] == "H":
            code[k] = 0
            q1[k] = op[1]
            U[k] = [H[0, 0], H[0, 1], H[1, 0], H[1, 1]]
        else:
            code[k] = 1
            q1[k] = op[1]
            q2[k] = op[2]
    run_circuit(psi, code, q1, q2, U)
    return psi


def aer_state():
    # qiskit bit q is the least-significant classical bit; in Statevector's
    # integer index, qubit 0 is the most significant bit. Our engine uses
    # index = sum b_q * 2^q (qubit q = bit q), so reverse the qubit mapping.
    qc = QuantumCircuit(6)
    for op in OPS:
        if op[0] == "H":
            qc.h(5 - op[1])
        else:
            qc.cx(5 - op[1], 5 - op[2])
    sv = Statevector.from_instruction(qc)
    return np.asarray(sv.data, dtype=np.complex128)


def fidelity(a, b):
    a = np.asarray(a, dtype=np.complex128)
    b = np.asarray(b, dtype=np.complex128)
    a = a / np.linalg.norm(a)
    b = b / np.linalg.norm(b)
    return float(abs(np.vdot(a, b)) ** 2)


def bench(fn, reps, warmup=3):
    for _ in range(warmup):
        fn()
    ts = []
    for _ in range(reps):
        t0 = time.perf_counter()
        fn()
        ts.append((time.perf_counter() - t0) * 1e6)
    return float(np.median(ts)), float(np.min(ts)), float(np.max(ts))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--reps", type=int, default=30)
    args = ap.parse_args()

    ref = our_state()
    ref_d = our_driver_state()
    aer = aer_state()

    # Verify the mapping before timing (fidelity must be ~1).
    f_eng_driver = fidelity(ref, ref_d)
    f_eng_aer = fidelity(ref, aer)

    # AerSimulator (the actual Aer backend the handoff asks for), same circuit.
    qc = QuantumCircuit(6)
    for op in OPS:
        if op[0] == "H":
            qc.h(5 - op[1])
        else:
            qc.cx(5 - op[1], 5 - op[2])
    sim = AerSimulator(method="statevector")
    qc.save_statevector()
    compiled = transpile(qc, sim)

    def aer_sim_state():
        return np.asarray(sim.run(compiled).result().get_statevector(0), dtype=np.complex128)

    aer_sim = aer_sim_state()
    f_eng_aersim = fidelity(ref, aer_sim)

    results = {
        "scope": {
            "n": 6,
            "gates": "12 H + 12 CNOT (24 total)",
            "precision": "engine complex64; qiskit complex128",
            "machine": "Apple Silicon Mac, 8-core CPU, 64GB unified (handoff claim)",
            "python": sys.version.split()[0],
            "numpy": np.__version__,
            "engine": "qpu_v4_engine.py (numba prange) + qpu_v4_circuit_driver.py",
            "qiskit": __import__("qiskit").__version__,
            "qiskit_aer": __import__("qiskit_aer").__version__,
            "reps": args.reps,
            "statistic": "median wall time over reps after 3 warmups",
        },
        "fidelity_engine_vs_driver": f_eng_driver,
        "fidelity_engine_vs_qiskit_statevector": f_eng_aer,
        "fidelity_engine_vs_aer_simulator": f_eng_aersim,
        "times_us_median": {},
    }

    benches = {
        "our_engine_per_gate_loop": lambda: our_state(),
        "our_fused_circuit_driver": lambda: our_driver_state(),
        "qiskit_statevector_from_instruction": lambda: aer_state(),
        "qiskit_aer_simulator_backend": lambda: aer_sim_state(),
    }
    for name, fn in benches.items():
        med, lo, hi = bench(fn, args.reps)
        results["times_us_median"][name] = {"median": med, "min": lo, "max": hi}

    print(json.dumps(results, indent=2))
    with open("qiskit_baseline_results.json", "w") as f:
        json.dump(results, f, indent=2)


if __name__ == "__main__":
    main()
