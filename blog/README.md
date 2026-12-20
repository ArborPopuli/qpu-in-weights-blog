# A 30-qubit quantum computer inside transformer weights

**GitHub research blog · draft v1 · 2026-12-20**

> An exact statevector quantum circuit simulator compiled into fixed transformer weights:
> 30 qubits on a CPU, a 6-qubit 24-gate circuit in 3.8 µs, and a capacity law that says how
> many qubits any hidden width can hold.

---

## TL;DR

- We put a **working quantum circuit simulator inside a fixed-weight transformer** — no training,
  no tools, no sandbox. State = an activation vector of `2^(n+1)` reals; a gate = a structured
  2×2 linear map applied in `O(2^n)`.
- **30 qubits exact** (8.6 GB, 0.25 s/gate) on a plain CPU. A **6-qubit, 24-gate circuit in
  3.8 µs** — the direct predecessor [QwenQPU] does the same in 662 s (1.7×10⁸×).
- Also: universal gate set, mid-circuit measurement + classical feed-forward, noise, shots,
  QFT / QPE / Grover / QAOA / VQE / QEC / TFIM, and representations beyond the 2ⁿ wall
  (MPS n=100, Clifford n=2000–10000, sparse n=40–64).
- **Capacity law**: a hidden width `d` can hold at most `n = floor(log2 d) - 1` qubits
  (`2^(n+1) <= d`). Verified in a nanoGPT at 6/8/9 qubits (diff ~1e-9).
- Honest caveats up front: the 1.7e8× is **vs QwenQPU only** — vs a plain-numpy statevector
  simulator we are 1.4–3.9×. This is a **classical** statevector simulation, not a quantum
  advantage claim.

![capacity law](capacity_law_plot.png)

---

## 1. What this is

A fixed-weight transformer can host an **exact statevector quantum computer**:

| | |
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
| 6-qubit 24-gate circuit (circuit driver) | **3.8 µs** (vs QwenQPU 662 s → 1.7×10⁸×) |
| 6-qubit 24-gate circuit (per-gate loop) | 0.127 ms |
| n=20, 96 gates (fused) | 18 ms |
| **n=30 exact** | 8.6 GB, 0.25 s/gate |
| n=31 via split float32 | 0.52 s/gate |
| MPS n=100 (L=4, χ=16) | 7 ms |
| Clifford stabilizer n=5000 | 0.20 s |
| sparse n=40 | 8 ms |
| nanoGPT d=128 / 512 / 1024 | 6 / 8 / 9 qubits, diff ~1e-9 |

**Scope note on the 3.8 µs figure**: it is from the original handoff machine/run with a
specific 12 H + 12 CNOT circuit; on this Mac (2026-12-20) the same circuit measured
**10.46 µs** median (fused driver, 30 reps) and **1938 µs** for the per-gate loop — see §4
and `results/qiskit_baseline_results.json`. Both are classical statevector timings; the
QwenQPU 662 s figure is handoff-reported and was not re-run here.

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
| 2048 | 10 |
| 2560 (Qwen3.5-4B) | 10 |
| 4096 | 11 |
| 8192 | 12 |

Plus a classical memory ceiling `n <= floor(log2(M/8))` (M = 55 GB → n=30) and a recurrent-state
variant (Gated DeltaNet state 32×128×128 = 524288 floats → n ≤ 18).

**The exponent is not goable-around by cleverness** — only by (i) a different state
representation (MPS / Clifford / sparse), (ii) a larger recurrent state, or (iii) a larger `d`.

## 4. What we are NOT claiming (honest notes)

- **The 1.7e8× is vs QwenQPU only.** Against a plain-numpy statevector simulator our engine is
  **1.4× (n=6) to 3.9× (n=14)** on the same 24-gate circuit. Independent checks: dense Kronecker
  unitary 1.2e-8 (single gate), full-circuit dense unitary 1.19e-7 (6q 24 gates).
- **qiskit-Aer baseline (added 2026-12-20)**: same 6q/24-gate circuit, state fidelity engine-vs-Aer
  ≈ 1.0. Median wall time: our fused circuit driver **10.46 µs**, qiskit-Aer **316.23 µs**
  (~30×), qiskit Statevector 339.21 µs. Honest negative: our **per-gate loop is 1938 µs —
  ~6× slower than Aer** (Python dispatch overhead). The 30× driver win is mostly removal of
  per-call overhead, not a kernel win. Data: `results/qiskit_baseline_results.json`.
- This is a **classical statevector simulation** — same 2ⁿ wall as everyone; no quantum advantage.
- **Pretrained-LLM in-weights (added 2026-12-20)**: a genuinely pretrained **Qwen2.5-1.5B-Instruct**
  (local, hidden d=1536 → n≤9) was loaded with transformers; a real forward on "The capital of
  France is" predicts " Paris". A 24-gate QPU block grafted into its last-token activation vector
  matches the engine to **4.36e-9**. Data: `results/pretrained_qwen_full_forward_results.json`.
  The main in-weights result remains the small nanoGPT; this adds the pretrained-LLM validation.
- fp16 per-gate quantisation failed (err ~1e-4 > 5e-5 threshold); sweep fusion 0.94× (negative).

## 5. Reproduce

```
pip install numpy numba          # torch only for the nanoGPT part
python smoke_test.py
python preprint_verify.py        # re-checks Bell, Grover peak, capacity law
python bench_mac_scale.py        # n = 16..30 scale bench
```

All code, data, figures and notes are in this repo (see `qpu_in_weights_handoff/` and the
preprint draft `preprint_qpu_in_weights_v1.md` / `.pdf`).

## 6. How to cite

### This work

If you use this work, please cite **the repository (pinned version)**:

> **ArborPopuli** (2026). *A 30-qubit quantum computer inside transformer weights: an in-weights
> statevector simulator at the capacity limit.* GitHub research blog. Draft v1, 2026-12-20.
> https://github.com/ArborPopuli/qpu-in-weights-blog

```bibtex
@misc{arborpopuli2026qpuinweights,
  author       = {ArborPopuli},
  title        = {A 30-qubit quantum computer inside transformer weights:
                  an in-weights statevector simulator at the capacity limit},
  year         = {2026},
  month        = {dec},
  howpublished = {GitHub research blog},
  url          = {https://github.com/ArborPopuli/qpu-in-weights-blog},
  note         = {Draft v1; code and data in the same repository}
}
```

- **Version to cite**: the pinned release, e.g. tag `v0.1.0` (2026-12-20). Please cite with the
  **commit hash** or release tag if you need reproducibility.
- **arXiv / DOI**: not assigned yet. Until then, cite the GitHub URL above.
- **License**: code MIT, text CC BY 4.0 (see `LICENSE`).
- `CITATION.cff` is included, so GitHub's **"Cite this repository"** button works.

### Prior work you should cite too

| work | cite |
|---|---|
| **QwenQPU** | xi-zhao, *QwenQPU* — 6-qubit statevector in Qwen3.5-4B, GitHub (2026-11): https://github.com/xi-zhao/QwenQPU |
| **Qwenputer** | divagr18, *qwenputer* — a CPU inside LLM weights, GitHub: https://github.com/divagr18/qwenputer |
| **2611.26450** | Sah, T. *A CPU Inside an LLM: Zero-Gradient Compilation of Exact Circuits into Pretrained Weights* |
| **2612.04520** | Marosi, M. *Compiling Deterministic and Continuous Programs into Pretrained Transformer Weights* |
| **2611.11537** | Kundu, D. et al. *Weight-Space Programming of Variational Quantum Circuits* |
| **2611.09382** | Hu, J. et al. *Exploring Weight-Space Programming: Capabilities, Generalization, and Limitations* |
| **2610.03039** | Kim, D. et al. *HyperThink: Text-to-Parameter Hypernetworks for Efficient Reasoning* (COLM 2026) |

Full reference list: **`REFERENCES.md`**.

## 7. References

See **`REFERENCES.md`** (arXiv IDs, authors, links).

## 8. License

Code: MIT · Text: CC BY 4.0 — see **`LICENSE`**.
