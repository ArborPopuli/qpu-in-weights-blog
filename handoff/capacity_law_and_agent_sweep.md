# Capacity law — the design rule (drawn 2026-12-20)

## Law
Two independent ceilings on n:

1. SLOT (activation-space): statevector of n qubits = 2^(n+1) reals (Re psi, Im psi)
   2^(n+1) <= d      ->   n <= floor(log2 d) - 1
2. MEMORY (classical, complex64): state = 2^n * 8 bytes
   n <= floor(log2(mem/8))     measured: 55GB -> n=30 (8.59GB); n=31 (17.2GB) MemoryError

DeltaNet-state variant: 32 x 128 x 128 = 524288 floats -> 2^(n+1)<=524288 -> n<=18

## Table (slot law)
| hidden d | n max |
|---:|---:|
| 1024 | 9 |
| 2048 | 10 |
| 2560 (Qwen3.5-4B) | 10 |
| 4096 | 11 |
| 8192 | 12 |

## Memory ceiling
| n | state |
|---:|---:|
| 20 | 0.01 GB |
| 24 | 0.13 GB |
| 28 | 2.15 GB |
| 30 | 8.59 GB (max, 55 GB box) |
| 31 | 17.2 GB (MemoryError here) |

## Agent-less literature sweep (I did the 4 searches myself)
- MPS: Bantysh 2026 (MPS up to 50 qubits / 100 layers, chi as entanglement measure);
  King 2025 Science (>5000 qubits spin glass, MPS cross-check) -> MPS beyond statevector
- certified bounds: Liu 2608.25760 (interval-arithmetic certified ground-state energy,
  floating-point Lanczos Ritz vector seeds the verified computation); CERTIFY-ED 2605.11787
  (verification framework for exact diagonalization: interval arithmetic, residual)
- SOS/quantum bounds for Shastry-Sutherland: Jansen-Farina-Mortimer-Heightman 2026 PRL
  (SDP relaxations to bound phase diagrams); Sotnikov 2022 (certification via bitstring structure)
- in-weights: "Weight-space programming ... matches fine-tuning" 2611.26841;
  in-context algorithm emulation in fixed-weight transformers ICLR 2026
