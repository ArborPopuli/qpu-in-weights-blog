# AGENT PROMPT — "QPU in weights": an exact 30-qubit statevector quantum computer inside transformer weights

You are joining an ongoing research thread. Everything you need is in this zip.
Read this file first, then `preprint_qpu_in_weights_v1.md`.

## 1. What we are doing (one paragraph)

We compile an **exact statevector quantum circuit simulator** into **fixed transformer weights**.
The state is a real activation vector of length D = 2^(n+1) (Re psi; Im psi); a gate is a structured
2x2 linear map applied in O(2^n); no training (zero-gradient), no tools, no sandbox.
Direct predecessor: **QwenQPU** (6 qubits inside Qwen3.5-4B, token-serial, 23.6 s/gate, 662 s for a
24-gate circuit). Our **QPU-v4** reaches **n = 30 exact** (8.6 GB, 0.25 s/gate) on a plain CPU, does
the same 6-qubit 24-gate circuit in **3.8 us (1.7e8x vs QwenQPU)**, and adds a universal gate set,
mid-circuit measurement + classical feed-forward, reset, noise, an algorithm suite (QFT, QPE,
Grover, QAOA, VQE-H2, 3- and 5-qubit QEC, TFIM), representations beyond the 2^n wall
(MPS n=100, Clifford 2000–10000, sparse 40–64), and a **capacity law 2^(n+1) <= d**.

## 2. What is in this zip

| path | what |
|---|---|
| `preprint_qpu_in_weights_v1.md` / `.pdf` | preprint draft v1 (sections 1–11 + S12 gap-closure addendum) |
| `capacity_law_plot.png` | Figure 1: capacity law (qubits vs hidden width; statevector memory) |
| `preprint_numbers_table.csv` | all headline numbers, one row each (32 rows) |
| `qpu_v4_engine.py` | main engine: statevector, universal gates, measure/reset/shots, noise, JSON ISA |
| `qpu_v4_circuit_driver.py` | 24 gates in one numba call (3.8 us) |
| `qpu_v4_split32.py` | n=31 via split float32 |
| `qpu_v4_branchless.py`, `qpu_v4_fast2q.py`, `qpu_v4_fastexpect.py`, `qpu_v4_hamiltonian.py`, `qpu_v4_looped.py` | micro-optimised variants / Hamiltonian+Lanczos / looped blocks |
| `mps_sim.py`, `clifford_stab.py`, `sparse_sim.py` | representations beyond 2^n |
| `baseline_numpy.py` | independent plain-numpy statevector baseline |
| `nanogpt_trained_qpu.py`, `nanogpt_trained_small.pt`, `nanogpt_qpu_gates.npz`, `nanogpt_qpu_ref.npy` | in-weights nanoGPT experiment (trained model + gates + reference state) |
| `preprint_verify.py` | re-checks the headline numbers |
| `*.md` | all result notes (ISA spec, milestones, speed, representations, capacity law, novelty, …) |
| `wsp_notes/` | the Weight-Space-Programming (WSP) side quest: task 32/33/34 notes |

## 3. Status — what is already done (measured, in the preprint)

- 30-qubit exact statevector (8.6 GB, 0.25 s/gate); n=31 split float32 (0.52 s/gate).
- 6q 24-gate in 3.8 us = 1.7e8x vs QwenQPU; n=20 96 gates 18 ms.
- universal gates verified to ~1e-7; mid-circuit + feed-forward (teleportation fidelity 1.0);
  noise (trajectory + density matrix); shots; Pauli expectation.
- algorithms: QFT (n=4–8, 9.4e-8 vs DFT), QPE, Grover (1.4e-7), QAOA, VQE H2 4q (4.99e-10),
  3-qubit + 5-qubit QEC, TFIM; Hamiltonian + Lanczos Ritz enclosure; Suzuki-Trotter.
- capacity law: Prop 1–3 (+Corollary) in S3.4.1: n <= floor(log2 d) - 1; memory ceiling; DeltaNet state n<=18.
- independent baselines: dense Kronecker unitary 1.2e-8; full-circuit dense U 1.19e-7;
  plain-numpy simulator 1.4–3.9x slower (honest: the 1e8x is vs QwenQPU only).
- trained nanoGPT (loss 3.4 -> 0.845) with a grafted 24-gate QPU block matching exact to 4.49e-9.
- WSP side quest: parameter superposition exact (P(state=1|k) = sin^2(theta_k/2));
  Grover over the parameter grid fixed with a flag qubit + phase kickback (exact sin^2((2t+1)theta));
  honest boundary: the oracle construction is O(K), no sublinear argmax.

## 4. What is STILL OPEN (do these, in this order)

1. **[HIGH] qiskit-Aer / qsim baseline.** We were offline and never installed qiskit.
   `pip install qiskit qiskit-aer`, run the SAME 6-qubit 24-gate circuit (12 H + 12 CNOT), compare
   wall time and state fidelity. This is the first thing a referee will ask.
2. **[HIGH] a genuinely pretrained LLM in-weights run.** We only did a self-built nanoGPT.
   Recipe: d = hidden width -> n <= floor(log2 d) - 1. Qwen3.5-0.8B hidden 1024 -> n<=9;
   Qwen3.5-4B hidden 2560 -> n<=10. State = activation vector (Re,Im), gates = nn.Linear(2N,2N,bias=False)
   with weight = realify(gate) (careful: nn.Linear is y = x @ W.T, so put R, not R.T).
   Verify against the engine to ~1e-9.
3. **[MED] reproduce QwenQPU's 48-task protocol** (same tasks, same budget).
4. **[LOW] novelty diff** is already drafted in S12.3 of the preprint.

## 5. How to run

```
unzip qpu_in_weights_handoff.zip && cd qpu_in_weights_handoff
pip install numpy numba          # torch only for the nanoGPT part
python smoke_test.py
python preprint_verify.py        # re-checks headline numbers (Bell, Grover, capacity law)
python bench_mac_scale.py        # n = 16..30 scale bench
```

## 6. Rules (non-negotiable)

- Apples-to-apples comparisons only: the 6q 24-gate number is 3.8 us vs QwenQPU's 662 s.
- Any speedup must come with its shortcoming / architecture note / scale limit.
- Never claim quantum advantage: this is a classical statevector simulation.
- Cite QwenQPU with its reported numbers (514 predictions/gate x 46 ms).
- Honest negatives stay in the paper (S9): no qiskit baseline in the offline run, random-init
  nanoGPT in the main text, fp16 quantisation failed, sweep fusion 0.94x, etc.
- Use del on big arrays (n=31/32 are memory hungry).

## 7. Key numbers (quick reference)

| item | value |
|---|---:|
| 6q 24-gate (circuit driver) | 3.8 us (vs QwenQPU 662 s -> 1.7e8x) |
| 6q 24-gate (per-gate loop) | 0.127 ms |
| n=20 96 gates fused | 18 ms |
| n=30 | 8.6 GB, 0.25 s/gate |
| n=31 split float32 | 0.52 s/gate |
| MPS n=100 L=4 | 7 ms (chi=16) |
| Clifford n=5000 | 0.20 s (5000 gates) |
| sparse n=40 | 8 ms |
| nanoGPT d=128/512/1024 | 6/8/9 qubits, diff ~1e-9 |
| Qwen3.5-4B hidden 2560 | capacity n <= 10 |
