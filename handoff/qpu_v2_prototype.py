"""QPU-v2: a much leaner "compiled-in-weights" state-vector simulator.

Idea (vs QwenQPU v1):
  v1 stores amplitudes as addressed digits inside Gated DeltaNet state and scans
  them one address per token -> 514 "predictions" per gate at n=6, 1.42 GB QPU
  prefix, 36.7 GB full model (FP32), ~24 s per gate.

  v2 stores the WHOLE state vector in an activation vector (residual stream)
  and applies a gate as ONE fixed matrix-vector product.

  state  s = [Re psi ; Im psi]  in R^{2^(n+1)}   (D = 2^(n+1))
  gate g -> U_g in R^{D x D}, built analytically from the 2x2 complex gate:
      complex M -> [[Re M, -Im M], [Im M, Re M]]  then kron into n qubits.
  gate selection via one-hot z:  out = einsum('g,gij,j->i', z, U, s)

All weights are fixed (compiler-produced); no training.

Run:  python qpu_v2_prototype.py
"""

import json
import numpy as np

H = np.array([[1, 1], [1, -1]], complex) / np.sqrt(2)
X = np.array([[0, 1], [1, 0]], complex)
T = np.diag([1.0, np.exp(1j * np.pi / 4)]).astype(complex)
BASE = {"H": H, "X": X, "T": T}


def build_gate_matrices(n):
    """Return names and complex 2^n x 2^n matrices for all 3n + n(n-1) gates."""
    names, ops = [], []
    for q in range(n):
        for nm, M in BASE.items():
            # qubit q = bit q (little-endian index)
            O = np.kron(np.eye(1 << (n - 1 - q)), np.kron(M, np.eye(1 << q)))
            names.append((nm, q))
            ops.append(O)
    for c in range(n):
        for t in range(n):
            if c == t:
                continue
            O = np.zeros((1 << n, 1 << n), complex)
            for i in range(1 << n):
                j = i ^ (1 << t) if (i >> c) & 1 else i
                O[j, i] = 1.0
            names.append(("CNOT", c, t))
            ops.append(O)
    return names, ops


def realify(O):
    """Complex N x N -> real 2N x 2N acting on [Re; Im]."""
    return np.block([[O.real, -O.imag], [O.imag, O.real]])


def verify(n, n_gates=30, seed=0):
    rng = np.random.default_rng(seed)
    names, ops = build_gate_matrices(n)
    U = np.stack([realify(O) for O in ops]).astype(np.float32)
    N = 1 << n
    psi = np.zeros(N, complex); psi[0] = 1.0
    s = np.zeros(2 * N, dtype=np.float32); s[0] = 1.0
    for _ in range(n_gates):
        k = int(rng.integers(len(names)))
        psi = ops[k] @ psi
        s = U[k] @ s
    idx = np.arange(N)
    p_exact = float(np.sum(np.abs(psi[(idx & 1) == 1]) ** 2))
    re, im = s[:N].astype(np.float64), s[N:].astype(np.float64)
    p_mat = float(np.sum(re[(idx & 1) == 1] ** 2 + im[(idx & 1) == 1] ** 2))
    return abs(p_mat - p_exact)


if __name__ == "__main__":
    out = {"verification": {}, "scaling": {}}
    for n in [4, 5, 6, 7, 8]:
        err = verify(n)
        out["verification"][n] = err
        print(f"n={n}: 30-gate random circuit |p_mat - p_exact| = {err:.2e}")

    print()
    print(f"{'n':>2} {'gates G':>8} {'D=2^(n+1)':>10} {'weights MB':>10} {'FLOPs/gate':>12}")
    for n in [4, 5, 6, 7, 8]:
        G = 3 * n + n * (n - 1)
        D = 1 << (n + 1)
        mb = G * D * D * 4 / 1e6
        out["scaling"][n] = {"G": G, "D": D, "weights_MB": mb, "flops_per_gate": D * D}
        print(f"{n:2d} {G:8d} {D:10d} {mb:10.2f} {D*D:12d}")

    # Reference: QwenQPU (public docs): n=6 -> 514 predictions/gate, 1.42 GB prefix,
    # 9.17B params / 36.7GB FP32 full model, ~46 ms/prediction.
    out["qwenqpu_ref"] = {"n": 6, "pred_per_gate": 514, "prefix_GB": 1.42,
                          "full_model_GB": 36.7, "ms_per_prediction": 46}
    print()
    print("v2 n=6: 3.15 MB weights, 1 matvec (16,384 mults) per gate")
    print("v1 n=6: 1.42 GB prefix, 514 predictions per gate (~23.6 s/gate)")
    print(f"weight ratio prefix/v2 = {1.42e3/3.15:.0f}x")

    with open("qpu_v2_results.json", "w") as f:
        json.dump(out, f, indent=2)
    print("saved qpu_v2_results.json")
