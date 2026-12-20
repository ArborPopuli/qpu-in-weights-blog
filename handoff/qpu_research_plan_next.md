# 量子计算机主线：接下来的研究计划（task 24）

## 0. 定位（一句话）
做成一台 **可编程、可验证、可扩、有独有能力的量子计算机（在 transformer 权重里）** ——
不是“更快的 statevector 库”，也不是 LLM 应用。

## 1. 已有（asset）
- QPU-v3/v4 引擎：statevector 放 activation；structured 2×2 门；numba kernel；gate fusion
  - n=6, 24 门: 0.17 ms；n=30: ~0.25 s/门（带宽上限 ~69 GB/s）
  - 比 QwenQPU 同口径快 ~10^6×
- 已验优化：structured（14–69×）、kernel（5.8×）、fusion（1.7–1.9×）、
  Clifford stabilizer（n=500）、sparse support、batching、readout cache
- 已有能力：mid-circuit measurement + classical feed-forward → teleportation
  200 shots, fidelity 1.0000
- 前作/撞车：QwenQPU；2612.04520（cold-expert continuous quantum simulation）；
  2611.26450（exact circuits in weights）

## 2. 四个 stage

### A. 把「量子计算机」补齐（1–2 周）
- 门集：任意单比特旋转 Rx/Ry/Rz(θ)、控相位/CZ、任意 2-qubit（universality）
- 测量：shots、mid-circuit measurement + 经典反馈（已 demo）、Pauli 期望、reset
- 噪声：depolarizing trajectory（n≤12 密度矩阵）
- 程序接口：circuit JSON → engine → 概率 / shot samples
- 交付：QPU-v4 "quantum ISA spec" + tests

### B. 算法里程碑（2–3 周）
- Grover 3–8（√N 放大曲线）
- QFT / QPE（≤10）
- QAOA MaxCut 8–20（对 brute force）
- VQE H2 (4q) / HeH+
- QEC：3-qubit bit-flip → 5-qubit code（syndrome + correction，用 feed-forward）
- TFIM chain 量子模拟
→ 每一项都要对 解析解 / Qiskit / exact diag 对答案

### C. scale + in-weights + 理论
- n→30（云）/ 31–32（Mac）
- in-weights：v2 gate-bank block（n=6 3.15MB）/ structured weights；
  验证 forward pass == simulator
- 理论：qubit capacity law（hidden d → n ≤ log2(d/2)）；bandwidth lower bound

### D. 论文
- 题目候选："QPU-30: A 30-Qubit Quantum Computer in Transformer Weights"
- 贡献：architecture / scale / capability（mid-circuit）/ algorithms / theory
- prior-art 披露 + ablations + reproducibility

## 3. 最近两周的 ordered steps
1. 任意旋转门 + shots → QFT (n=4–8) 验证
2. sparse + Clifford 路径接进 v4
3. 3-qubit bit-flip QEC（用 mid-circuit measurement）
4. 与 qiskit 对表（速度/精度）
5. 写 QPU-v4 ISA 文档

## 4. Go/NoGo
- QFT/Grover 通过 → algorithm suite 可信
- in-weights block forward == v3 → "in weights" claim 成立
- 若 2612.04520 已做 continuous quantum simulation → 我们的差异 =
  scale / 效率 / mid-circuit / algorithm suite
