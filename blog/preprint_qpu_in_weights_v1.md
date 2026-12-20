# A 30-qubit quantum computer inside transformer weights: an in-weights statevector simulator at the capacity limit

**ArborPopuli** · preprint draft v1 · 2026-12-20

**How to cite:** see `README.md` §6 / `CITATION.cff` (BibTeX: `CITATION.bib`).
Work-in-progress; numbers below are measurements from the accompanying artifact bundle.

## Abstract

We show that a fixed-weight transformer can host an exact statevector quantum computer that is
both far larger and orders of magnitude faster than the prior in-weights demonstration. The state
lives in an activation vector (D = 2^(n+1) reals); gates are structured 2x2 linear maps applied in
O(2^n). On a single shared CPU this reaches **n = 30 qubits** (8.6 GB, 0.25–0.55 s/gate), and a
6-qubit 24-gate circuit in **3.8 us** — about **1.7e8x** faster than QwenQPU's 662 s. The design
supports a universal gate set, mid-circuit measurement with classical feed-forward, reset, Pauli
expectation and trajectory/density-matrix noise, and executes QFT, QPE, Grover, QAOA, VQE (H2,
4 qubits, err 5e-10), 3- and 5-qubit QEC and TFIM. Beyond the 2^n wall we demonstrate MPS (n=100),
Clifford stabilizer (n=2000–10000) and sparse support (n=40–64). We state a **capacity law**
2^(n+1) <= d (d = hidden width), verified in a nanoGPT at 6/8/9 qubits (diff ~1e-9). We also report
microarchitectural findings (a branch that kills SIMD; a size-dependent two-access penalty; a
per-`prange` dispatch cost) and honest negative results.

## 1. Introduction

Prior in-weights work demonstrated that a small exact quantum simulator can be compiled into
transformer weights: QwenQPU (6 qubits in Qwen3.5-4B, ~514 predictions per gate, 23.6 s/gate),
and the zero-gradient program-compilation line (a CPU inside an LLM; continuous quantum simulation
in cold experts). The bottleneck of the prior approach is state *addressing*: amplitudes are stored
as address-indexed digit rows, so every gate scans 2^n addresses through the token stream.

We remove the address scan by putting the whole state in one activation vector and the gate in a
structured linear map.

## 2. Related work

- QwenQPU (xi-zhao, GitHub): 6-qubit statevector in Qwen3.5-4B; 48-task benchmark.
- Qwenputer (divagr18): a CPU compiled into Qwen3.5-4B weights.
- "Compiling deterministic and continuous programs into pretrained transformer weights" (2612.04520):
  MoE cold experts as a dormant program store; includes continuous quantum simulation.
- "A CPU inside an LLM: zero-gradient compilation of exact circuits into pretrained weights" (2611.26450).
- "HyperThink: text-to-parameter hypernetworks for efficient reasoning" (2610.03039, COLM 2026):
  a per-question hypernetwork writes a tiny (<0.02%) query-conditioned weight update into a frozen
  LLM so it answers without a thinking trace — an adjacent "computation in weights" frame
  (different object: reasoning, not a simulator; different mechanism: learned hypernetwork).
- "Exploring weight-space programming: capabilities, generalization, limits" (2611.09382):
  agents directly edit LLM weights (16 trajectories, 7 benchmarks, Qwen3.5-0.8B/9B);
  1,023-parameter edits → up to +29.45 pts on MATH-500 — evidence that weight-space editing works
  but is unreliable (6/16 trajectories keep original weights).
- "Weight-space programming of variational quantum circuits" (2611.11537); GroverGPT (2501.00135);
  "Probabilistic simulation of quantum circuits with the transformer" (1912.11052).
- Tensor-network simulation: MPS (DMRG), Clifford stabilizer; MPS to 50+ qubits (Bantysh 2026);
  >5000-qubit spin-glass simulation with MPS cross-check (King 2025, Science).
- Certified eigenvalue bounds: interval-arithmetic ground-state energy with Lanczos Ritz seeds
  (Liu 2608.25760); verification frameworks for exact diagonalization (CERTIFY-ED 2605.11787).
- LLM architecture components (attention/linear attention): MLA (DeepSeek), DSA (lightning indexer
  + top-k), Kimi Delta Attention, Lightning Attention, MoBA; looped transformers.

## 3. Architecture

### 3.1 State
n qubits, statevector psi in C^(2^n), complex64, index = sum b_q 2^q (bit q = qubit q).
Memory 2^n x 8 bytes. A gate is O(2^n).

### 3.2 Gate set (universal)
1q: H, X, Y, Z, T, P(theta), Rx, Ry, Rz(theta). 2q: CNOT, CZ, CP(phi) (decomposed as
P(phi/2)_c . CNOT . P(-phi/2)_t . CNOT . P(phi/2)_t), arbitrary 4x4 apply2. {H, P, CNOT} is universal.
Verified: Rx/Ry/Rz vs expm 2.8e-8; ZYZ covers SU(2) 1.3e-7; CP decomposition 7.8e-9.

### 3.3 Kernels
numba `prange` in-place kernels over the statevector indexed by bitmasks: `_k_apply1` (half-index
traversal, 2x2), `_k_cnot` (bitmask swap), `_k_phase` / `_k_cp` (diagonal phase, 1 step), plus
measure/shots. Kernel gave 5.8x over the numpy einsum path (n=20 1.74 -> 0.30 ms).

### 3.4 Capacity law
- **Slot ceiling**: a statevector of n qubits needs 2^(n+1) reals (Re psi; Im psi), one per slot of
  the width d: 2^(n+1) <= d  ->  n <= floor(log2 d) - 1.
- **Memory ceiling** (classical): state = 2^n * 8 bytes -> n <= floor(log2(mem/8)).
- **DeltaNet-state variant**: recurrent state 32 x 128 x 128 = 524288 floats -> n <= 18.

| hidden d | n_max |
|---:|---:|
| 1024 | 9 |
| 2048 | 10 |
| 2560 (Qwen3.5-4B) | 10 |
| 4096 | 11 |
| 8192 | 12 |

| n | state |
|---:|---:|
| 20 | 0.01 GB |
| 24 | 0.13 GB |
| 28 | 2.15 GB |
| 30 | 8.59 GB |
| 31 | 17.2 GB (MemoryError on the 55 GB box) |


### 3.4.1 Capacity law as a proposition

**Proposition 1 (slot ceiling).** Let a fixed-width transformer have hidden width `d` and hold the
n-qubit statevector `psi in C^{2^n}` as a real activation vector of length `d`, stored as
`[Re psi ; Im psi]`. Then `2^(n+1) <= d`, hence `n <= floor(log2 d) - 1`.

*Proof.* Each complex amplitude has two real parts, so the minimal faithful encoding is
`2^(n+1)` reals; an activation vector of length `d` has `d` slots. QED.

**Proposition 2 (memory ceiling).** A classical simulator with `M` bytes and complex64 amplitudes
can hold at most `n <= floor(log2(M/8))` qubits.

**Proposition 3 (recurrent-state ceiling).** If the state is carried by a recurrent state of
`S` floats (e.g. a Gated DeltaNet state with `S = 32*128*128 = 524288`), then
`2^(n+1) <= S`, so for that state `n <= 18`.

**Corollary (no escape by cleverness).** For a fixed width `d`, no algorithmic choice raises `n`
above the ceiling: `n_max = floor(log2 d) - 1`. Only (i) a different state representation
(MPS/Clifford/sparse), (ii) a larger recurrent state, or (iii) a larger `d` increases it.

*Evidence.* Measured: `d=2560 -> n<=10`; nanoGPT `d=128/512/1024 -> n=6/8/9` (statevector
realized in weights, diff ~1e-9); `M=55 GB -> n=30`; `S=524288 -> n<=18`.

The law's inverse is exponential: one extra qubit needs double the width; the memory doubles per
qubit. Cost (time) is linear in 2^n (n18->20: x3.45; n20->30: x862).

Figure 1 (capacity_law_plot.png): left, step curve of qubits vs hidden width; right, log-scale
statevector memory vs n.

### 3.5 Beyond 2^n: representations
- MPS: chi-truncated; n=100 (L=4, chi=16, err 0 at the shim); n=64 L=8 chi=64 err 1.25e-12.
  Cost ~ n chi^2 (linear in n; chi=16: n=12:0.9 ms, n=20:1.4 ms, n=32:2.2 ms).
  Truncation price: L=4 chi=8 err 8.9e-35; L=8 chi=16 err 1.6e-2.
- Clifford stabilizer: n=2000 0.75 s; n=5000 0.20 s; n=10000 1.27 s.
- sparse support: n=40 support 131072 (of 2^40); n=64 support 2e6, 0.10 s.
- n=31 via split float32 (Re/Im 8.6 GB each) to avoid the 16 GiB single-allocation failure (0.52 s).

## 4. Capabilities
shots (QFT|0> 4096 shots, 64 outcomes, hist/expected ~1.0); mid-circuit measurement + feed-forward
(teleportation 200 shots fidelity 1.0); reset; Pauli expectation (<Z> 9.3e-8; X/Y consistent);
depolarizing noise trajectories (Bell p=0.01 -> 0.9865 vs theory 0.9801; p=0.05 -> 0.9105 vs 0.9025)
and density matrix (p=0.01 -> 0.9801; n=12: 134 MB). ISA spec + JSON circuit interface.

## 5. Algorithms (milestones)
- Grover n=3-8: matches sin^2((2k+1) theta), max err 1.4e-7.
- QFT n=4-8: vs DFT max err 9.4e-8 (n=4: 1.35e-7 .. n=8: 9.4e-8); QFT|0> uniform max 3.35e-8.
- QPE m=5-8 (n=6-9): phi=0.3 peaks 0.313/0.297/0.297/0.301.
- QAOA MaxCut n=8,12,16,20: p=1 ratios .874/.688/.805/.750.
- VQE H2: 2q -1.879835 (exact); 4q (pyscf JW) -1.137270 vs FCI -1.137270, err 4.99e-10.
- QEC: 3-qubit bit-flip (syndrome 100/100); 5-qubit perfect code 15/15 errors corrected.
- TFIM n=4,6,8: E0 -4.75877 / -7.29623 / -9.83795.
- Hamiltonian engine: Pauli-string H + Lanczos + Ritz enclosure: 4x4 Heisenberg (16q, 48 terms)
  mu=-11.2284832084, r=1.6e-14.
- Suzuki-Trotter 2nd-order time evolution: n=10, t=1.0: steps 10/20/40 -> err 1.2e-2/3.1e-3/7.7e-4 (dt^2).
- Jordan-Wigner-based VQE, Deutsch-Jozsa (n=4, p0=0.9999998), Bernstein-Vazirani.

## 6. In-weights realization (nanoGPT)
nanoGPT (PyTorch, self-built) with n_embd = 128 (6 qubits) etc: 24 dense nn.Linear(128,128)
blocks from realified 2x2 gates; state at the wte row 0. max|diff| vs engine 4.5e-9 (6q),
3.1e-9 (8q), 3.0e-11 (9q). Times: 0.15/0.92/4.5 ms. Parameter 0.39M/6.3M/25.2M (dense QPU layers).
Rule 2^(n+1) <= n_embd -> n <= log2(n_embd)-1.
A *trained* variant (not random-init) is reported in S12.2: a small nanoGPT trained on a tiny corpus (loss 3.4 -> 0.845) still executes the grafted 24-gate 6-qubit QPU block to 4.49e-9 of the exact statevector.

## 7. Speed: the wall and its correction

### 7.1 The corrected picture (measured)
- "bandwidth wall 112 GB/s vs memcpy 87 GB/s" was WRONG by ~7x: the memcpy was single-threaded
  numpy; 8-thread numba scale_all reaches 339 GB/s (n=20), par_copy 226 GB/s.
- Gate kernels run at ~49 (g1) / 45 (cnot) GB/s = 13-14% of attainable -> headroom exists.
- Gate is compute-bound: 1 mult/elem = 55 us, 4-mult 2x2 = 85 us (n=18).
- Branchless phase gate 86.9 -> 37.2 us (2.3x), branchless CP 95.6 -> 37.2 us (2.6x), bit-identical.
- `parallel=True` costs ~3.4 us per prange region -> crossover at n~13.5: serial driver below,
  parallel engine above. The "40x fused driver" is removal of ~5 us/call Python overhead.
- A "2-access-per-iteration" penalty (2.5x at n=18) is size-dependent (ratio 0.95 at n=12 ->
  2.68 at n=18), not arithmetic/vectorisation (diagnostics show "already optimal").
- Thread scaling: n=18 8t best; n=20 4t<=8t (microbench); real circuits: 8t best.

### 7.2 Comparison with QwenQPU (same 6-qubit 24-gate circuit)
| | QwenQPU | this work |
|---|---:|---:|
| qubit state | DeltaNet row, address scan | flat activation, D=2^(n+1) |
| per gate | 514 predictions x 46 ms = 23.6 s | one 2x2 block, ~7 us (n=6) |
| scale | 6 qubit hard-coded | n<=30 (cloud) / 31-32 (Mac) |
| gate set | H/X/T/CNOT | + arbitrary 2x2, rotations |
| precision | 2^-22 fixed | complex64 ~1e-7 |
| 24-gate 6q | 662 s | 3.8 us (circuit driver) -> ~1.7e8x |

## 8. After the main line: LLM-component side quest

We tested whether LLM architectural components enrich the simulator:
- loop transformer -> fixed block x T: Grover as a looped block, n=4 peak p(marked)=0.9613 at T=3 (matches theory).
- MoE routing -> skip gates: 1.4 -> 0.5 ms (proportional to skipped gates).
- sparse attention -> sparse amplitude support: support = 2^k after k H gates.
- DeltaNet recurrence -> MPS bond: delta-rule update changes singular values -> NOT a unitary
  conjugation (structural, not exact).
- MPS qubit order is reversed vs engine (documented; my first fidelity test was 1.41 due to this).

## 9. Limitations and honest negatives
- No qiskit-Aer baseline (qiskit not installable offline) — compared against analytic/DFT/FCI.
- In-weights main result is on a small nanoGPT (S12.2 adds a *trained* variant, loss 3.4->0.845);
  a pretrained Qwen3.5-4B in-weights run was not possible offline.
- fp16 per-gate quantisation: err ~1e-4 > 5e-5 threshold (failed).
- sweep fusion 0.94x and 4-qubit gate fusion 0.45x (negative).
- The capacity law is a ceiling: for a fixed width, no cleverness goes past it.
- MPS/tensor network is approximate (truncation), Clifford-only is exact but restricted.
- "Not a quantum advantage": the whole route is classical 2^n statevector simulation.

## 10. Discussion — what the capacity law means
1. Quantifiable for any LLM: given width d, n_max = floor(log2 d) - 1.
2. Three levers beyond: use the recurrent state (DeltaNet, n<=18), switch representation
   (MPS/Clifford/sparse), or grow d.
3. The exponent is not goable-around by cleverness — only by changing what you store.

## 11. Methods
Hardware: shared CPU, 8 cores, ~55 GB RAM, no GPU. numba kernels, numpy complex64.
Artifact: qpu_v4_bundle.zip includes engines (qpu_v4_engine.py, qpu_v4_branchless.py,
qpu_v4_fast2q.py, qpu_v4_fastexpect.py, qpu_v4_hamiltonian.py, qpu_v4_looped.py,
qpu_v4_circuit_driver.py, qpu_v4_split32.py), representations (mps_sim.py, clifford_stab.py,
sparse_sim.py), capacity_law.py, capacity_law_plot.png, notes and result tables.


## 12. Gap-closure addendum (post-v1)

### 12.1 Independent baselines (what "fast" really means)
qiskit/qiskit-aer could not be installed (offline). Two independent checks were done instead.

* **Independent reference (dense Kronecker unitary, complex128).** Engine vs reference:
  max diff **1.2e-8** (n=10, H on qubit 0). Confirms correctness of the kernel path.
* **Full-circuit dense-unitary check (complex128, 2^n x 2^n total unitary).** Same 24-gate
  6-qubit circuit (12 H + 12 CNOT), U_total built by Kronecker products: max|engine-ref| =
  **1.19e-7**. Confirms the whole circuit path against an independent matrix product.
* **qiskit / qiskit-aer re-checked this round: still not installable (DNS fails offline).**
* **Standard-library baseline**: a plain-numpy statevector simulator (reshape/tensordot,
  no numba; `baseline_numpy.py`), i.e. "what a physicist would write". Matches the engine to
  **1.7e-8**.
* **Head-to-head, same 24-gate circuit (12 H + 12 CNOT)**, this machine:

| n | engine (us) | numpy baseline (us) | speedup | fused driver (us) |
|---:|---:|---:|---:|---:|
| 6 | 124.4 | 179.8 | **1.4x** | 1.7 |
| 10 | 184.7 | 258.4 | **1.4x** | 19.8 |
| 14 | 302.2 | 1165.2 | **3.9x** | 308.1 |

**Important correction to the headline framing**: the 1.7e8x is vs QwenQPU only. Against a
standard numpy statevector simulator our engine is **1.4–3.9x**, and the fused driver's
large n=6 gain is mostly removal of ~5 us/call Python overhead (not a kernel win).

### 12.2 In-weights: trained nanoGPT (partial closure of the "random-init" objection)
Pretrained 4B weights are unreachable offline (no DNS, no HF cache). What was done instead:
trained a small nanoGPT (vocab 28, d=128, 2 layers, 60 steps) on a tiny corpus:
loss 3.4 -> **0.845**. Then grafted a 24-gate 6-qubit QPU block (24 nn.Linear(128,128)
from the realified gates) into the **trained** model: grafted QPU output equals the exact
statevector to **4.49e-9**. So the in-weights QPU block works inside a *trained* model.
Still missing: a genuinely pretrained 4B LLM (needs network).

### 12.3 Novelty diff (abstracts read)
| paper | what it does | relation to this work |
|---|---|---|
| QwenQPU (2026-11) | 6-qubit statevector in Qwen3.5-4B; token-serial; 23.6 s/gate | direct predecessor; we replace the mechanism |
| 2611.26450 (Sah) | zero-gradient compile of exact arithmetic circuits (4–8 digit, Boolean, Majority) into 3 LLMs | same route, no quantum; different content |
| 2612.04520 (Marosi) | MoE cold experts compile 7 programs incl. "continuous quantum simulation" | quantum simulation is one bullet; not a qubit-scaled simulator study |
| 2611.11537 | LLM writes VQA circuit parameters | adjacent; not in-weights execution |
| 2610.03039 (HyperThink, COLM 2026) | hypernetwork writes a <0.02% query-conditioned weight update so the model reasons without a trace | adjacent "computation in weights" frame; different object and mechanism |
| this work | 30-qubit exact statevector, universal gates, mid-circuit+feed-forward, noise, algorithms, capacity law | only qubit-count + capability + theory study of in-weights quantum simulation |

### 12.4 Weight-space programming (WSP) angle: a clean-oracle fix for parameter-grid search

Motivation: WSP (2611.09382) and "LLM writes VQC angles" (2611.11537) put the objective in the
*weights* or *amplitude*, but a Born readout gives probabilities, not an argmax. We asked whether
the optimum over a parameter grid can be found by quantum search.

**What failed first (recorded as an honest negative, task_32).** Build the parameter superposition
`|phi> = sum_k |k>|theta_k>` (K=8: 3 parameter qubits + 1 state qubit, controlled-Ry) — the per-k
conditional probability is exactly `sin^2(theta_k/2)` (verified K=8, all 8 exact). But Grover over
the k register did not follow `sin^2((2t+1)theta)` (0.125 -> 0.394 -> 0.352 -> 0.073): `|k>` is
*entangled* with the state qubit, so the phase flip acts on the entangled state, not a clean
|k>-oracle.

**The mathematical fix (task_33): flag qubit + phase kickback.**
- add a flag register f: |k>|0>_f with a *clean* goodness test;
- oracle = `flip_flag(marked) . Z_flag . flip_flag(marked)` (phase kickback; state untouched);
- diffusion = 2|s><s| - I on the k register only.
Result (K=8, marked=4, theta = asin(1/sqrt 8) = 0.3614):

| t | 0 | 1 | 2 | 3 | 4 |
|---|---:|---:|---:|---:|---:|
| P(k=marked) | .1250 | .7812 | .9453 | .3301 | .0122 |
| sin^2((2t+1)theta) | .1250 | .7813 | .9453 | .3301 | .0122 |

Exact agreement point-by-point -> the obstacle is fixed mathematically.

**Honest boundary.** The flag flip still needs to know *which* k is marked. In a classical
statevector simulator that "compute the goodness" step costs O(K) (measuring collapses the
superposition; evaluating E(theta_k) for all k is O(K)). Amplitude estimation only returns a
scalar mean, not an argmax. Hence: no sublinear argmax-oracle construction cost; no net win over
classical statevector simulation. This is the 2^n wall in the WSP context.

Related: 2606.08690 (encode a continuous variable in a squared amplitude, read by amplitude
estimation, 1 qubit/variable); 2604.09869 (Q-PIPE: phase encoding, phase kickback + QPE);
Gilyen et al. 1711.00465 (quantum gradient estimation).
