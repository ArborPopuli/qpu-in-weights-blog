# The exponential rule: the cost side, and how I would design/fix it

## The cost model (measured)
- dense statevector cost is LINEAR in 2^n: n18->n20 gate time x3.45 (~2^2=4); n20->n30 x862 (~2^10=1024)
- so: cost ~ 2^n (time AND memory). That's the negative side of the capacity law.
- compute side: n=30 -> 0.25 s/gate (55GB), n=31 -> 0.52 s/gate

## Fix idea 1: amortize (cheap, no accuracy loss)
- shots: taking 1e5 samples costs ~ the same as 1 (6.6 ms -> 10.1 ms; per-sample 1e-4 ms)
  -> getting the state is the cost; sampling is nearly free. Batch many queries per state.
- batching many parameter points on one state: earlier measured ~1.1x only (small gain).
=> helps when you need MANY answers from the SAME state; does not shrink the 2^n.

## Fix idea 2: change the representation (the real fix)
- MPS: cost ~ n*chi^2 (mem), ~ chi^3 per 2q gate -> LINEAR in n, not exponential
  measured: chi=16 fixed -> n=12:0.9ms, n=20:1.4ms, n=32:2.2ms  (linear in n!)
  mem: n=30 MPS 0.06 MB vs dense 8.6 GB ; n=100 0.2 MB
- but it is APPROXIMATE: truncation error vs chi:
    L=4: chi=8 -> 8.9e-35 (free), chi=16 -> 0
    L=8: chi=8 -> 0.472, chi=16 -> 0.016, chi=32 -> 0.0084
  => cost moves from 2^n (n) to chi^3 (entanglement), and the price is fidelity.
- also: Clifford n=2000 (Clifford-only), sparse n=40 (low support) — same idea: use structure.

## Fix idea 3: composition / hybrid
- split the circuit: the "hard part" (entangling) dense small n, the rest Clifford/MPS
- use the capacity law to pick per-regime: pick representation by (n, entanglement, gates)
- the design rule: cheapest representation that meets an accuracy target

## What the design would be
- a dispatcher: choose representation by n and structure: dense for n<=30 exact;
  MPS when entanglement is bounded (chi gives error up to target); Clifford when gates allow;
  sparse when support is small
- and price the error (chi needed to reach target) from the truncation curve.
