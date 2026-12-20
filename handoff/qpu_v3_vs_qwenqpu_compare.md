# QPU-v3 vs QwenQPU：不足 / 架构 / scale

日期：2026-12-20（task 24）

## 1. 不足（相对 QwenQPU 或"有用的量子计算机"）

1. 身份：v3 是独立模拟器程序，不在 LLM 权重里。
2. 没有语言接口：QwenQPU 能自然语言出题→答题；v3 只吃 gate list。
3. 不可训练：v3 写死；QwenQPU 在可 finetune checkpoint 里。
4. 没有 benchmark 背书：QwenQPU 48/48 对 Qiskit max err 1.42e-5 + 成本核算；我们只有对 numpy 1e-7 一致性 + 随机电路。
5. 功能缺：没有 shots 采样、中段测量、噪声；门集只有 H/X/T/CNOT（可加任意 2×2）。
6. 平台：只有 numba CPU kernel（Mac 600GB/s 要 Metal/MPS）。
7. 不是量子加速：statevector 2^n 与 Qiskit 同源，对两家都成立。

## 2. 架构优劣

| 维度 | QwenQPU | QPU-v3 |
|---|---|---|
| 状态存放 | Gated DeltaNet 行（按地址 one-hot） | 扁平 activation 向量 D=2^(n+1) |
| 每门 | 514 预测 ×46ms ≈ 23.6 s | 一次 2×2 块 ≈ ~7 µs(n=6) |
| 规模 | 6 qubit 硬编码 | n≤30 云 / 31–32 Mac |
| 门槛 | 9.17B 参数 36.7GB（前缀 1.42GB） | state 512B @ n=6 |
| 门集 | H/X/T/CNOT | 同 + 任意 2×2 |
| 语言/接口 | 有（Qwen3.5-4B） | 无 |
| 可训练 | 是 | 否 |
| 精度 | 2×base-4096 定点 2^-22 | complex64 ~1e-7 |

- QwenQPU 强在"标准 Qwen3.5 层里跑"（token I/O、语言、可训练）；弱在逐地址串行寻址。
- v3 强在数据并行（O(2^n) 每门）；弱在不在模型里。

## 3. scale

| n | state | v3 时间/门 |
|---:|---:|---:|
| 6 | 512 B | ~7 µs |
| 16 | 512 KB | ~25 µs |
| 20 | 8.4 MB | ~0.3 ms |
| 30 | 8.6 GB | 548 ms（实测） |
| 32 | 34.4 GB | ~2 s（外推） |

- 上限 = 2^n×8B。云 n=30（n=31 分配失败），Mac 64GB → n=31–32。
- 再往上要换表示：MPS/tensor network、Clifford-only（已验 n=500）、Clifford+T。
- QwenQPU 6→8 需状态×4 + 3-digit 振幅 + token 预算（16,384→6 门；262k→126 门）。

## 一句话
赢在常数与 qubit 数（30 vs 6）；输在身份（不在权重里）与成品度（语言接口/benchmark/测量）。
