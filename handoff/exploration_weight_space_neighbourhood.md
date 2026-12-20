# Exploration round: the "computation in weights" neighborhood (2026-12-20)

Trigger: user's screenshot of HyperThink → follow the thread.

## What's out there now (all read from abstracts/HTML)

### 1. HyperThink — text-to-parameter hypernetworks (2610.03039, COLM 2026, KAIST+NYU)
- a per-question hypernetwork writes a <0.02% query-conditioned weight update into a frozen LLM;
  vector-quantized decoder constrains updates to reusable patterns; trained on base model outputs.
- result: no thinking trace; approaches full thinking mode with <=3.9x fewer FLOPs.
- relation: "computation in weights instead of tokens" — same frame, different object (reasoning).

### 2. Weight-Space Programming (WSP) — 2611.09382 (Hu et al., 6 Nov 2026)
- reasoning agents directly inspect and modify NN parameters as an alternative to gradient adaptation.
- 16 editing trajectories, 7 benchmarks, Qwen3.5-0.8B and 9B.
- localized edits work: 1,023 parameters changed -> +29.45 pts on MATH-500; +36.72 IFEval.
- but unreliable: 6/16 trajectories fall back to the original weights; cross-task transfer uneven.
- relation: evidence that weight-space editing is a viable, if fragile, interface.

### 3. Weight-space programming of variational quantum circuits — 2611.11537 (quant-ph)
- a frontier LLM writes VQC angles directly, no optimizer; 139 requests; VQE / QAOA / digits.
- reaches 95-100% of the energy spectrum on every VQE problem; exact H2 closed form;
  optimal depth-1 QAOA angles for every graph.
- FAILS when the weight space is opaque: accuracy -> chance above 30 weights.
- relation: LLM -> quantum parameters, but no in-weights *execution*; they use an external evaluator.

### 4. "Leveraging verifiable structure in quantum circuits" (2610.23832), "Circuit hypernetworks
   for quantum-augmented diffusion" (2609.24657) — adjacent, not in-weights simulators.

## Where we still stand alone
No new competitor for: "a fixed-weight transformer hosts an exact 30-qubit statevector
simulator with a universal gate set, mid-circuit + feed-forward, noise, algorithms, capacity law."
QwenQPU (6 qubits) is still the only direct predecessor.

## What the exploration suggests we could do next (ideas, not claims)
- WSP line is an interface: could an agent *edit* our QPU gate weights (weight-space edit of
  a compiled simulator) — e.g. rewrite a gate by editing parameters? (untested idea)
- 2611.11537's failure mode "opaque weight space above 30 weights" is interesting: our QPU
  weights are structured (2x2 blocks), so a human isn't needed to locate them.
