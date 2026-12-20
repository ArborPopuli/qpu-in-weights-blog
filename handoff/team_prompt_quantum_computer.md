# 研究任务（team prompt）：量子计算机 in transformer 权重 → 顶刊级

## 0. 一句话
从已有的 QPU-v3/v4 引擎出发，把「权重里的量子计算机」做成**可编程、可验证、可扩、有独有能力的量子计算机**，
并以**顶刊（Nature 系列 / PRX Quantum / Science Advances 级）**的完整工作收尾。

## 1. Scope（不要漂移）
- 只做“量子计算机”这条线。
- 不做：LLM 应用（自然语言问答）、模型压缩（DeltaTau）、另起炉灶的量子优化权重。
- 不宣称 quantum advantage：我们做的是经典 statevector 模拟（2^n 墙）。

## 2. 已有资产（从这接）
- QPU-v3/v4 引擎（task_24/qpu_v3.py 等）：
  - statevector 放 activation（D=2^(n+1)）；structured 2×2 门（O(2^n)）；numba in-place kernel；gate fusion
  - n=6/24 门 0.17 ms；n=30 ~0.25 s/门（69 GB/s 带宽上限）；n≤30（云）/ 31–32（Mac）
  - 同口径比 QwenQPU 快 ~10^6×
- 已验证：structured（14–69×）、kernel（5.8×）、fusion（1.7–1.9×）、Clifford stabilizer（n=500）、
  sparse、batching、readout cache
- 已有能力：mid-circuit measurement + classical feed-forward → teleportation 200 shots fidelity 1.0
- 相关文件：task_24/qpu_v3.py、qpu_v3_validation_results.md、qpu_v3_vs_qwenqpu_compare.md、
  collision_lit_scan.md、novelty_menu.md、qpu_research_plan_next.md
- 硬件：共享云 8 核 CPU / ~55 GB / 无 GPU；目标设备 MacBook M5 Max 64GB（~600 GB/s）
- 必读前作/撞车：
  - QwenQPU (xi-zhao, GitHub)：6-qubit statevector 编进 Qwen3.5-4B
  - arXiv 2612.04520 Compiling Deterministic and Continuous Programs into Pretrained Transformer Weights
  - arXiv 2611.26450 A CPU Inside an LLM
  - arXiv 2611.11537 Weight-Space Programming of VQC
  - arXiv 2410.06629、GroverGPT (2501.00135)、1912.11052

## 3. 阶段目标（按顺序）
### A. 把「量子计算机」补齐（1–2 周）
- universal gate set：任意单比特旋转 Rx/Ry/Rz(θ)、控相位/CZ、任意 2-qubit
- shots、mid-circuit measurement、Pauli 期望、reset
- noise：depolarizing trajectory（n≤12 密度矩阵）
- circuit JSON → engine 接口
- 交付：QPU-v4 “quantum ISA spec” + tests

### B. 算法里程碑（2–3 周）
- Grover 3–8（√N 放大曲线）
- QFT / QPE ≤10
- QAOA MaxCut 8–20（对 brute force）
- VQE H2（4q）
- QEC：3-qubit bit-flip → 5-qubit code
- TFIM 链
→ 每一项必须对 解析解 / Qiskit / 精确对角化 对答案

### C. scale + in-weights + theory
- n→30（云）/ 31–32（Mac）
- in-weights：v2 gate-bank block forward == simulator
- qubit capacity law（hidden d → n ≤ log2(d/2)）
- bandwidth lower bound

### D. 论文
- 题目候选：“QPU-30: A 30-Qubit Quantum Computer in Transformer Weights”
- contributions：architecture / scale / capability(mid-circuit) / algorithms / theory
- ablations + prior-art disclosure + reproducibility

## 4. 硬规则
- 先读前作、诚实 novelty（QwenQPU、2612.04520、2611.26450、2611.11537）。
- 同口径对比（同一条 6-qubit 24-gate 电路的速度 + 同题准确率）。
- 报告 speedup 时必须同时说不足 / 架构优劣 / scale 上限。
- 每个 claim 都要有可复现的编号/文件；Go/NoGo 判决点；失败要说失败。
- 中文汇报；给有序下一步 + 明确决策点；用户没有量子力学背景（从第一性解释）。

## 5. 团队分工
- Lead：hypothesis、排期、统稿
- Systems/Engineer：QPU-v4 实现 + benchmark
- Theory：capacity law、cost model、lower bound
- Validator：独立复核（对 qiskit/exact），找 bug
- Writer（可选）：paper / figures

## 6. 验收
- A + B 里程碑全过 → “quantum computer” claim 成立
- in-weights block forward == v3 exact → “in weights” claim 成立
- 论文草稿 or 完整 report 交付
