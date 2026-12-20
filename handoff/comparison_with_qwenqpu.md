# 我们 vs QwenQPU：研究对比

## 一句话
QwenQPU 是「能不能把量子模拟器塞进 LLM 权重」的**存在性证明**（6 qubit，23.6 s/门）；
我们是在同一个命题上做**效率（10^6×）+ 规模（30 qubit）+ 能力（universal/mid-circuit/noise）+ 算法**，
并补上 in-weights 形态（nanoGPT, 6/8/9 qubit）。

## 对比表

| 维度 | QwenQPU | 我们 QPU-v4 |
|---|---|---|
| 命题 | 6-qubit statevector 编进 Qwen3.5-4B 权重（zero-gradient） | 同一命题 → 更快、更大、更全 |
| 实现 | 4 个新增 Qwen3.5 层 + Gated DeltaNet state 当内存；**token 串行** | state 放 activation；structured 2×2 门；numba kernel；gate fusion |
| 规模 | **6 qubit（写死）** | **30 qubit**（8.6GB，0.25s/门）；MPS 100；Clifford 2000；sparse 40 |
| 速度 | 23.6 s/门；24门 662s；48题 24,974s | 6q24门 **0.127 ms**（**5.2×10⁶×**）；n=20 96门 18ms |
| 门集 | 离散（H/X/T/CNOT 之类） | universal：Rx/Ry/Rz/P/CP/CZ/任意2q + CNOT |
| 测量 | ideal terminal measurement only | shots、**mid-circuit + feed-forward**、Pauli 期望、reset |
| 算法 | 48 个 micro task | QFT/QPE/Grover/QAOA/VQE H2(4q)/QEC(3q+5q)/TFIM |
| 噪声 | ideal | depolarizing trajectory + density matrix |
| in-weights | ✅ 真的 Qwen3.5-4B | ✅ nn.Linear block；nanoGPT d=128/512/1024 → 6/8/9 qubit（diff ~1e-9） |
| 理论 | — | capacity law 2^(n+1)≤d；bandwidth bound ~69GB/s |
| 接口 | 模型 token 协议 | circuit JSON ISA |

## 为什么快 10^6×（本质差异）
- QwenQPU: 每门 **514 次 LLM 预测 × 46 ms = 23.6 s**（token 串行，每次 token 算一小步）
- 我们: 每门 **一次 O(2^n) structured 线性操作**（约 5.3 µs @ n=6）
  同为 statevector 表示，但我们是「激活层整向量并行」，他们是「逐 token 串行」。

## 我们相对 QwenQPU 的短板
- QwenQPU 在**真实 pretrained 4B LLM** 里，语言能力验证（KL ≈ noise）等
- 我们的 in-weights 实验是 **random-init nanoGPT**（d≤1024 → n≤9），语言能力无意义
- 速度对比用的是他们 reported 的 46ms/prediction（未同机复现）

## 论文 positioning
- QwenQPU = feasibility (6q, token-serial, 23.6s/gate)
- 我们 = "quantum simulator at bandwidth bound: 30 qubit, 10^6× faster, full gate set + mid-circuit + algorithms"
