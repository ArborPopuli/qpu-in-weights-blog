# Capacity law — the picture, and what it means

## The law (two ceilings)
1. SLOT:  statevector of n qubits = 2^(n+1) reals (Re psi ; Im psi) as one slot per hidden dim
           2^(n+1) <= d   ->   n <= floor(log2 d) - 1
2. MEMORY: state = 2^n * 8 bytes (complex64)   ->  n <= log2(mem/8)
DeltaNet-state variant: 32x128x128 = 524288 -> n <= 18

| d        | n_max |
|----------|------:|
| 1024     | 9     |
| 2048     | 10    |
| 2560     | 10    |
| 4096     | 11    |
| 8192     | 12    |
| 16384    | 13    |

memory: n=24 0.13 GB; n=28 2.15 GB; n=30 8.59 GB; n=31 17.2 GB (MemoryError here)

## Is it exponential?
YES — the law's inverse is exponential: n grows only LOGARITHMICALLY in d.
  n = log2 d  - 1   =>  to add ONE qubit you must DOUBLE the width d (2x).
  4 qubits need 16x width.  This is the "exponential wall" written as a design rule.
And the memory side is exponential in n: state ~ 2^n; each +1 qubit doubles the state.

## What it implies
- width -> qubits is LOG: more LLM width buys qubits only logarithmically.
  The LLM route's qubit count is hard-capped by d (Qwen3.5-4B hidden 2560 -> n<=10).
- the DeltaNet-state route: 524288 -> n<=18 is ~8 qubits more than the width route;
  the recurrent state is the real capacity lever.
- representation alternatives escape the 2^n wall: MPS n=100, Clifford n=2000, sparse n=40
- classical memory ceiling (n=30 on 55GB): statevector is 2^n — a wall, not a bug

## Implications for future research
- the capacity law is a rule: for any hidden width d you can compute the max n exactly
- to go beyond: (a) use the recurrent state (DeltaNet) not the width; (b) switch
  representation (MPS/Clifford/sparse); (c) grow d
- also: the law is a "what a given LLM can hold" quantifiable claim
