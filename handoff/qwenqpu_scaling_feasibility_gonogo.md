# QwenQPU 扩规模与实用性：理论可行性判断 + Go/NoGo（v1）

日期：2026-12-20（task 24 交付）

## 0. 判决摘要

| 路线 | 判定 | 条件 |
|---|---|---|
| 6 → 8 qubit | **GO（有条件）** | 振幅精度 2 位→3 位；状态容量 ×4；实测误差 ≤5e-5 |
| 8 → 10 qubit | **条件 GO** | 16× token 预算；需吃满 262k 上下文（约 31 门）；状态 4096 cells |
| ≥12 qubit | **NO-GO（现阶段）** | 2^n 墙 + 精度 |
| “解决实用问题”（量子优势意义） | **NO-GO** | statevector 2^n 与经典模拟同源，永远打不过 Qiskit |
| “做点有意思的小事”（≤10 q 算法/化学 demo） | **GO（低成本）** | 教科书级：H2、QAOA、Grover、QEC |

一句话：**能做的不是“实用”，是“小而真的演示”**。

## 1. QwenQPU 的成本模型（从其公开数字反推）

已知（repo 文档 / weight manifest / compact_checkpoint.py）：
- 4 个新增层；1.42 GB QPU 前缀；全模型 9.17B 参数、FP32 36.7 GB；80GB A100 峰值 38.4 GB
- n=6：2,063 + 514·G 次预测；48 tasks；max prob error 1.42e-5（阈值 5e-5）
- 2^6 = 64 振幅；`Q=2^22`, `RADIX=4096`（2 个 12-bit digit，分辨率 2^-22）
- 543,120 predictions / 24,974 s → 46 ms / prediction
- 状态：`components=2·2^n`, `banks=2` → cells = 4·2^n (=256 @ n=6)
- compact layout: 16 key heads（0–5 读口、6 ctrl、7–10 rom、11–12 acc → 13 用了，3 空）
  `capacity 1..6` 在代码里 hard-coded（`1 <= n <= 6`）

假设“成本 ∝ 2^n”（n=6 时 514/64 = 8.03 predictions / 振幅 / 门）：

| n | 2^n | pred/gate | gates @16,384 预算 | gates @262k 上下文 | cells 4·2^n |
|---:|---:|---:|---:|---:|---:|
| 6 | 64 | 514 | 27 | 505 | 256 |
| 7 | 128 | 1,028 | 13 | 252 | 512 |
| 8 | 256 | 2,056 | 6 | 126 | 1,024 |
| 9 | 512 | 4,112 | 3 | 63 | 2,048 |
| 10 | 1,024 | 8,224 | 1 | 31 | 4,096 |
| 12 | 4,096 | 32,896 | 0 | 7 | 16,384 |

时间外推（46 ms / prediction）：
- n=8, G=24 → 51,407 pred → ~40 min
- n=10, G=24 → 199,000 pred → ~2.5 h
- n=12, G=24 → 790k pred → ~10 h

固定权重大小不随 n 变（算术逻辑不变；只有状态/地址变多）→ 权重不是瓶颈，**状态容量与 token 是**。

## 2. 精度：一个需要更正的假设

- 早先我按 `2^n · 2^-22` 推“n=6 → 1.53e-5 ≈ 观测 1.42e-5，n=8 → 6.1e-5 爆阈值”。
- 我用 numpy 做了粗略 emulation（每门后把振幅 round / floor 到 2^-22；n=6..12，24 门，20 条随机线路）：
  - round: max err 1.9e-6 (n=6) → 3.0e-6 (n=12)
  - floor: max err 3.7e-6 → 6.7e-6
  → 看不出 2^n 增长，也复现不了 1.42e-5。
- 结论：**`2^n·2^-22` 只是粗上界猜测，不是他们实测的机制**；真实误差来自它自己的
  定点流水线（digit 拆分、截断、readout、near-unit 修正）。
- 可用的硬事实：**误差余量只有 5e-5 / 1.42e-5 ≈ 3.5×**。
- 稳妥做法：扩 qubit 前先把振幅 digit 从 2 位升到 3 位（2^-34），代价 ~1.5× 预测。

## 3. Go/NoGo 门

### G0 复现（前置门，必须先过）
- 复现公开例子（H3–T3–H3：0.1464464664 vs Qiskit 0.1464466094，差 1.4e-7；
  或 GHZ 0.5/0.5）
- **Go**：误差 ≤ 文档值。**NoGo**：复现不出 → 全停。
- 资源：1×80GB A100（峰值 38.4GB）→ 本机（8 核 CPU / 61GB、无 GPU）不够，需 GPU 算力。

### G1 6 → 8 qubit
- 前置：(a) 状态容量 ×4（256→1024 cells，需要加 head 或 layer；现 16 key heads 已用 13）；
  (b) 振幅 3 digit；(c) 4× token 可接受。
- **Go**：8 qubit、≥12 门、对 Qiskit 误差 ≤5e-5，预算 ≤16,384 predictions。
- **NoGo**：要改动原始 Qwen 权重，或误差不下降。

### G2 8 → 10 qubit
- 需要 16×：cells 4,096；8,224 pred/门 → 16,384 预算只够 1 门 → 必须吃满 ~262k 上下文（31 门）。
- **Go**：10 qubit、≤31 门跑通（小时级可接受）。**NoGo**：不动语言层放不下。

### G3 “做点有意思的事”（应用门）
候选 + 需要 qubit：
- Bell/GHZ/teleportation：2–3
- Deutsch–Jozsa / Bernstein–Vazirani：3–4
- Grover：3–4（8–16 项）
- QEC：3-qubit bit-flip / 5-qubit code / Steane 7
- QAOA MaxCut：6–10 节点
- 化学：H2 (4q)、HeH+ (~6q)、LiH (12q，超)
- TFIM 自旋链：8–10

**Go**：≤10 qubit 可对 Qiskit 验证的 demo。
**NoGo**：任何 “quantum advantage / practical” 的说法。

### G4 side quest（非必须）
1. 加能力：连续旋转门 / 噪声 / mid-circuit measurement
2. 自验证 LLM：模型写线路 → 权重内 QPU 算 → 自己核
3. 压缩路线：MPS 代替 exact statevector（“tensor network 进权重”）

## 4. 从前面实验 / 文献借来的三条检查

1. **别用代理指标**：我们的 toy 里 cheap proxy 与真实指标 Spearman 仅 0.15–0.37
   → Go/NoGo 的判据直接用 Qiskit 精确比对（外部 verifier）。
2. **ensemble-defect 式**：报全部 48 题 / 全部 event 的分布，不报单个最好结果。
3. **“galactic”**：任何“渐近更好”都要在真实 n 上量。

## 5. 不需要 GPU 就能做的下一步

- 把本文件的外推表 + 精度 emulation 脚本化
- 6→8 的纸面改法：`linear_num_key_heads` 16→64、digit 2→3、其他配置
- G0 复现需 GPU（Mira 计算 / 云）
