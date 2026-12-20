# Paper draft outline (v0) — QPU-v4 / in-weights quantum computer

Title candidates:
- "A 30-qubit quantum computer inside transformer weights, at the memory-bandwidth bound"
- "QPU-v4: an in-weights quantum computer at the bandwidth limit"

## Abstract (draft)
We show that a fixed-weight transformer can host an exact statevector quantum computer that is
both far larger and orders of magnitude faster than the prior in-weights demonstration. Storing
the state in an activation vector and implementing gates as structured 2x2 linear maps lets a
single CPU run 30-qubit circuits at the memory-bandwidth limit (0.25 s/gate, 8.6 GB), while a
6-qubit 24-gate circuit takes 3.8 us — 1.7e8 times faster than QwenQPU. The design supports a
universal gate set, mid-circuit measurement with feed-forward, and noise, and executes QFT, QPE,
Grover, QAOA, VQE (H2, 4 qubits, err 5e-10), 3- and 5-qubit QEC, TFIM. Beyond the 2^n wall:
MPS (n=100), Clifford (n=2000), sparse (n=40). We derive the capacity law 2^(n+1) <= d and
demonstrate the simulator inside a nanoGPT at 6, 8, 9 qubits (err ~1e-9).

## Contributions (claim ladder)
- C1 architecture: statevector as activation; structured gates O(2^n); numba kernel; fusion
- C2 scale/speed: 30 qubit (8.6 GB, 0.25 s/gate); 6q 24门 3.8 us; QwenQPU 1.7e8x
- C3 capability: universal gates, mid-circuit + feed-forward, noise, shots, reset
- C4 representations beyond 30: MPS n=100, Clifford n=2000, sparse n=40; n=31 split-float32
- C5 theory: capacity law 2^(n+1) <= d; bandwidth bound ~69 GB/s
- C6 algorithms: QFT/QPE/Grover/QAOA/VQE H2(4q)/QEC(3q,5q)/TFIM
- C7 in-weights: nanoGPT d=128/512/1024 -> 6/8/9 qubit, diff ~1e-9

## Sections
1. Introduction
2. Related work (QwenQPU, Qwenputer, 2612.04520, 2611.26450, 2611.11537, GroverGPT, ...)
3. Architecture: state encoding, gate set, kernels, fusion, capacity law, cost model
4. Beyond the 2^n wall: MPS / Clifford / sparse
5. Capabilities: measurement, mid-circuit, noise, reset
6. Algorithms: QFT, QPE, Grover, QAOA, VQE, QEC, TFIM
7. In-weights realization (nanoGPT 6/8/9 qubit)
8. Results, ablations, limitations
9. Methods

## Figures / Tables
- F1 architecture diagram
- F2 time/gate vs n + bandwidth bound line
- F3 algorithm zoo
- F4 representation reach (n vs cost)
- F5 nanoGPT in-weights
- F6 log-scale bar vs QwenQPU
- T1 comparison with QwenQPU; T2 algorithm results; T3 representation reach; T4 in-weights table

## Gaps before submission (priority)
1. [HIGH] baseline vs established statevector libraries (qiskit Aer / qsim / ProjectQ) — 目前没有
2. [HIGH] a real pretrained LLM in-weights result (Qwen3.5-4B) — 离线拿不到；只有 nanoGPT
3. [HIGH] novelty positioning vs 2612.04520 / 2611.26450 / 2611.11537
4. [MED] reproduce QwenQPU 48-task protocol（同题同口径）
5. [MED] formal write-up of capacity law / bound; more ablations
