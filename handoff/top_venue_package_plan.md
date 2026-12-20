# 顶刊包：QPU-in-weights 的「一整套内容」清单

日期：2026-12-20（task 24）

## 核心 claim（草稿）
“In-weights quantum simulation can be made ~10^6× faster and scaled 6→30 qubits:
 a fixed-weight statevector simulator whose per-gate cost is memory-bandwidth-bound.”

## 要补齐的「一整套」

### 1. 理论
- 形式化：fixed-weight block = statevector 模拟器（state→activation, gate→structured 2×2）
- 复杂度：per gate O(2^n)（structured），state 2^(n+1) complex64
- lower bound：memory-bandwidth bound（我们已贴近）
- 精度：complex64 误差 ~1e-7；与 n 的关系

### 2. 主实验
- 同口径复现 QwenQPU 48 题（6 qubit）→ 速度/精度对比
- scaling n=6→30（时间/内存表）
- ablations：dense→structured、gate fusion、numba kernel、sparse、Clifford、batching
- 量子算法里程碑：QFT、Grover、QAOA、VQE(H2)、QEC

### 3. 对比
- QwenQPU；qsim/Qiskit（statevector 库）；LLM+tool（工具调用）

### 4. novelty 定位
- 引用/披露：QwenQPU、2612.04520、2611.26450、2611.11537 等

### 5. artifacts
- code repo、脚本、数据、图

### 6. 写作
- abstract / contributions / figure list

## 本轮已做
- v4 kernel（半索引遍历）：n=24 9.56→4.56 ms（2.1×）
- n=30：v3/v4 都 ~0.25 s/门（带宽上限 ~69 GB/s，17.2GB 流量）

## 下一轮（按序）
1. sparse 路径 + Clifford 路径接入 v4
2. 任意旋转门 + shots 采样 → QFT / Grover 里程碑
3. QAOA / VQE / QEC
4. 与 qiskit 对表
5. 写 paper
