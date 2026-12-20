---
layout: post
title: "A 30-qubit quantum computer inside transformer weights"
date: 2026-12-20
tags: [quantum simulation, transformers, in-weights, statevector, capacity law]
---

> **Research blog — draft v1, 2026-12-20. Not peer reviewed.**
> An exact statevector quantum circuit simulator compiled into fixed transformer weights:
> 30 qubits on a CPU, a capacity law for any hidden width, and honest baselines.
> **This is a classical statevector simulation — no quantum advantage claim.**

## TL;DR

- We put a **working quantum circuit simulator inside a fixed-weight transformer** — no training,
  no tools, no sandbox. State = an activation vector of `2^(n+1)` reals; a gate = a structured
  2×2 linear map applied in `O(2^n)`.
- **30 qubits exact** (8.6 GB, 0.25 s/gate) on a plain CPU. A **6-qubit, 24-gate circuit in
  3.8 µs** (original handoff machine); the direct predecessor [QwenQPU] does the same in 662 s
  (1.7×10⁸×). On this Mac (2026-12-20) the same circuit measured **10.46 µs** median.
- Universal gate set, mid-circuit measurement + classical feed-forward, noise, shots,
  QFT / QPE / Grover / QAOA / VQE / QEC / TFIM, and representations beyond the 2ⁿ wall
  (MPS n=100, Clifford n=2000–10000, sparse n=40–64).
- **Capacity law**: a hidden width `d` can hold at most `n = floor(log2 d) - 1` qubits
  (`2^(n+1) <= d`). Verified in a nanoGPT at 6/8/9 qubits (diff ~1e-9) and in a
  **genuinely pretrained Qwen2.5-1.5B-Instruct** (hidden 1536 → n≤9, graft diff 4.36e-9).
- Honest caveats up front: the 1.7e8× is **vs QwenQPU only** — vs a plain-numpy statevector
  simulator we are 1.4–3.9×; vs qiskit-Aer our fused driver is ~30× but our per-gate loop is
  ~6× **slower** (Python dispatch overhead).

![capacity law](assets/capacity_law_plot.png)

## 1. What this is

A fixed-weight transformer can host an **exact statevector quantum computer**:

| aspect | how it works |
|---|---|
| **state** | `ψ ∈ C^(2^n)`, stored as a real activation vector of length `D = 2^(n+1)` (Re ψ ; Im ψ) |
| **gate** | structured 2×2 linear map on the state in `O(2^n)` (numba kernel) |
| **cost** | `O(2^n)` per gate, `2^n × 8 B` memory (complex64) |
| **needs** | no gradient, no tools, no sandbox |

The direct predecessor is **QwenQPU** (6 qubits inside Qwen3.5-4B, token-serial: 514 predictions
per gate × 46 ms = 23.6 s/gate, 662 s for a 24-gate circuit). We replace the mechanism: the
state lives in one activation vector and the gate is one structured linear map, so a gate is one
`O(2^n)` pass instead of an address scan through the token stream.

## 2. Headline results

| result | value |
|---|---:|
| 6-qubit 24-gate circuit (circuit driver, original run) | **3.8 µs** (vs QwenQPU 662 s → 1.7×10⁸×) |
| 6-qubit 24-gate circuit (this Mac, fused driver) | 10.46 µs median (30 reps) |
| 6-qubit 24-gate circuit (this Mac, per-gate loop) | 1938 µs median |
| n=20, 96 gates (fused) | 18 ms |
| **n=30 exact** | 8.6 GB, 0.25 s/gate |
| n=31 via split float32 | 0.52 s/gate |
| MPS n=100 (L=4, χ=16) | 7 ms |
| Clifford stabilizer n=5000 | 0.20 s |
| sparse n=40 | 8 ms |
| nanoGPT d=128 / 512 / 1024 | 6 / 8 / 9 qubits, diff ~1e-9 |
| pretrained Qwen2.5-1.5B graft (d=1536) | 9 qubits, diff 4.36e-9 |

**Capabilities**: universal 1q rotations + CNOT/CZ/CP; mid-circuit measurement with classical
feed-forward (teleportation, 200 shots, fidelity 1.0); reset; shots; Pauli expectation;
depolarizing noise (trajectory + density matrix).

**Algorithms**: QFT (n=4–8, 9.4e-8 vs DFT), QPE, Grover (1.4e-7 vs analytic),
QAOA MaxCut, VQE H2 4q (4.99e-10), 3- and 5-qubit QEC (5-qubit: 15/15 errors corrected),
TFIM; Hamiltonian + Lanczos Ritz interval; Suzuki–Trotter (dt² scaling).

## 3. The capacity law

> **Slot ceiling.** If a transformer of hidden width `d` stores `ψ ∈ C^(2^n)` as a real
> activation vector `[Re ψ ; Im ψ]`, then `2^(n+1) <= d`, hence `n <= floor(log2 d) - 1`.

| hidden d | n_max |
|---:|---:|
| 1024 | 9 |
| 1536 (Qwen2.5-1.5B) | 9 |
| 2048 | 10 |
| 2560 (Qwen3.5-4B) | 10 |
| 4096 | 11 |
| 8192 | 12 |

Plus a classical memory ceiling `n <= floor(log2(M/8))` (M = 55 GB → n=30) and a recurrent-state
variant (Gated DeltaNet state 32×128×128 = 524288 floats → n ≤ 18).

**The exponent is not goable-around by cleverness** — only by (i) a different state
representation (MPS / Clifford / sparse), (ii) a larger recurrent state, or (iii) a larger `d`.

## 4. Independent baselines (what "fast" really means)

- **qiskit-Aer (added 2026-12-20)**: same 6q/24-gate circuit (12 H + 12 CNOT), state fidelity
  engine-vs-Aer ≈ 1.0. Median wall time: our fused driver **10.46 µs**, qiskit-Aer **316.23 µs**
  (~30×), qiskit Statevector 339.21 µs. Honest negative: our **per-gate loop is 1938 µs —
  ~6× slower than Aer** (Python dispatch overhead). The 30× driver win is mostly removal of
  per-call overhead, not a kernel win. Raw data in the repo: `results/qiskit_baseline_results.json`.
- **Plain-numpy statevector**: our engine is 1.4× (n=6/10) to 3.9× (n=14) on the same circuit.
- **Dense Kronecker unitary**: max diff 1.2e-8 (single gate); full-circuit dense unitary 1.19e-7.

## 5. In-weights: from nanoGPT to a pretrained LLM

- nanoGPT (self-built): d=128/512/1024 → 6/8/9 qubits, diff ~1e-9; trained variant (loss
  3.4→0.845) grafted QPU = 4.49e-9.
- **Pretrained Qwen2.5-1.5B-Instruct (added 2026-12-20)**: local pretrained weights, d=1536 → n≤9.
  A real forward on "The capital of France is" predicts " Paris". A 24-gate QPU block grafted
  into the last-token activation vector (24 fixed `nn.Linear(1536,1536,bias=False)` layers,
  weight = realified gate, not its transpose) matches the engine to **4.36e-9**. Raw data:
  `results/pretrained_qwen_full_forward_results.json`.

The QPU state is injected by overwriting the first `2^(n+1)` hidden slots with `e0`; the
transformer's own weights are not modified. This is the same graft-after-the-stack recipe as
the nanoGPT experiment, now on a genuine pretrained model.

## 6. What we are NOT claiming

- The 1.7e8× is **vs QwenQPU only** (QwenQPU numbers are as reported in the handoff; not re-run).
- This is a **classical statevector simulation** — same 2ⁿ wall as everyone; no quantum advantage.
- fp16 per-gate quantisation failed (err ~1e-4 > 5e-5 threshold); sweep fusion 0.94× (negative).
- The capacity law is a ceiling: for a fixed width, no cleverness goes past it.
- MPS/tensor network is approximate; Clifford-only is exact but restricted.

## 7. Reproduce

See the repository's `handoff/` directory: `pip install numpy numba` → `python smoke_test.py`
→ `python preprint_verify.py`. For the new baselines: `bench_qiskit_baseline.py`,
`pretrained_qwen_full_forward.py` (needs torch + transformers + local model weights).

[QwenQPU]: https://github.com/xi-zhao/QwenQPU
