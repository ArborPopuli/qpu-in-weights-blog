# Side quest: component tests (numbers only)

## TESTED, works
| component | test | result |
|---|---|---|
| loop transformer | fixed block applied T times; Grover as looped block, n=4, marked=1010 | p(marked): T0 .0625, T1 .4727, T2 .9085, T3 **.9613** (peak = theory) -> depth is a runtime knob, works |
| MoE routing | skip gates on non-selected qubits (4/16) | 1.4 ms -> 0.5 ms (proportional to gates skipped) |
| sparse attention | sparse statevector support after k H-gates | support = 2^k (1->2->...->512 at k=10) -> exactly the top-k support picture |
| MPS (from DeltaNet/linear-attn) | n=12 L=4 chi=16 vs exact | fidelity 0.9999995 (doc 0.9999988) after FIXING bit order |

## TESTED, does NOT hold (honest negative)
| claim | test | result |
|---|---|---|
| DeltaNet recurrence == MPS bond (exact) | delta-rule step S' = S(I-βkk^T)+βvk^T | singular values CHANGE (3.04,1.69,1.16,0.32 -> 3.04,1.81,0.84,0.35) |
|  | => NOT a unitary conjugation, so not MPS gauge-preserving. Mapping is structural only |

## CAVEAT found while testing
- MPS qubit order is REVERSED vs the engine (MPS qubit i = bit n-1-i).
  My first fidelity compare was 1.41 because of this. Fix: reverse index bits.
  (worth documenting for anyone comparing the two)
