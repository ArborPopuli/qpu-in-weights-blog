# Three HIGH gaps — what I did this round

## Gap 1: independent baseline (vs a standard numpy statevector simulator)
qiskit / qiskit-aer are NOT installable offline (pip: name resolution fails). So instead:
  * an INDEPENDENT reference: dense Kronecker unitary applied to the state (complex128)
      -> engine vs independent: max diff 1.2e-8 (n=10, H on q0).
  * a STANDARD-LIBRARY baseline: plain numpy reshape/tensordot statevector simulator
      (baseline_numpy.py; no numba) -- "what a physicist would write".
      -> matches engine: 1.7e-8.
  * head-to-head, same 24-gate circuit (12 H + 12 CNOT), n=6/10/14:
      engine 124.4 / 184.7 / 302.2 us
      numpy baseline 179.8 / 258.4 / 1165.2 us
      speedup 1.4x / 1.4x / 3.9x    <-- HONEST, much smaller than the QwenQPU 1e8x
  * fused driver (24 gates in one numba call): 1.7 / 19.8 / 308.1 us (n=6/10/14)
=> The "speed" claim is only huge vs QwenQPU. Against a normal numpy simulator we are
   1.4-3.9x (and the fused driver is 100x at n=6 only because of the 5us/call Python
   overhead it removes). Must say this plainly in the preprint.

## Gap 2: pretrained-LLM in-weights result — NOT CLOSABLE OFFLINE
- huggingface.co DNS fails (no network). No pretrained weights on disk, no HF cache.
- In the time available: trained a small nanoGPT (vocab 28, d=128, 2 layers) on a tiny
  corpus for 60 steps -> loss 0.845 (random ~3.4). Saves nanogpt_trained_small.pt.
- Grafted the 24-gate 6-qubit QPU block into the TRAINED model as 24 nn.Linear(128,128):
    grafted QPU output == exact statevector: 4.49e-9
- So: in-weights QPU block works inside a TRAINED (not random-init) model.
- Still missing: a *pretrained* 4B LLM (Qwen3.5-4B) -- that needs network. State in paper.

## Gap 3: novelty diff vs the neighbouring papers (read the abstracts this round)
| paper | what it does | relation to us |
|---|---|---|
| QwenQPU (2026-11, xi-zhao) | 6-qubit statevector in Qwen3.5-4B; token-serial; 23.6 s/gate | direct predecessor: we replace the mechanism (state in activation, O(2^n) gate) |
| arXiv 2611.26450 (Sah) | zero-gradient compile of EXACT ARITHMETIC circuits (4-8 digit, Boolean, Majority) into Qwen3.5-4B / Granite / Gemma | same route but NO quantum; different content (TC^0 arithmetic) |
| arXiv 2612.04520 (Marosi) | MoE cold-experts compile "continuous quantum simulation" among 7 programs (arithmetic, backprop, CA, raycast, game) | mentions quantum simulation, but it is one bullet in a list; not a qubit-scaled simulator study |
| arXiv 2611.11537 | LLM writes VQA circuit parameters | adjacent, not in-weights execution |
| our QPU-v4 | 30-qubit exact statevector, universal gates, mid-circuit + feed-forward, noise, algorithms, capacity law | the only qubit-count + capability + theory study of in-weights quantum simulation |
