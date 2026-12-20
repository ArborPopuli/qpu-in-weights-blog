# QPU 模拟：kernel 层加速 + 从 LLM attention 效率工程借招

日期：2026-12-20（task 24 续）

## A. Kernel 层：已实测

基准：statevector complex64，单比特门 H，n=20（state 8 MB）。

| 实现 | n=16 | n=18 | n=20 |
|---|---:|---:|---:|
| numpy einsum（原来） | 0.17 ms | 0.45 ms | **1.74 ms** |
| numba in-place parallel | **0.03 ms** | **0.08 ms** | **0.30 ms** |
| 加速 | 5.7× | 5.6× | **5.8×** |

- numba kernel：`prange(N)` + bitmask，原位改 `psi[i], psi[i|mask]`，complex64。
- 达到 ~57 GB/s（读+写 16 MB / 0.30 ms）≈ 内存带宽上限 → **再往下只能减少数据量或访问次数**。
- torch CPU 的 complex 支持很差（30 ms/gate），torch.compile 也不支持 complex inductor。
- 未做：GPU Triton kernel（M5 上可用 MPS + 实虚拆分 float32）；float32 实虚分离（AVX512）。

## B. 跟 LLM 的 “attention 效率工程” 对照

| LLM 技巧 | 我们的对应物 | 效果 |
|---|---|---|
| **KV cache** | 存中间 state / 按电路前缀 hash 缓存（prefix / radix caching） | 同电路多 query 复用末态；共享前缀不重算 |
| **FlashAttention**（tiling + 融合，少 HBM 读写） | **gate fusion kernel**：把一串门在 cache 里一次过 state | 减少 state 的读写趟数 |
| **KV 量化**（int8/int4） | state 量化：complex64 → complex32/bf16 | 带宽 ÷2 |
| **sliding window** | 只保留窗口内振幅（近似） | 有损 |
| **sparse attention** | 稀疏 support 集（早期深度 nnz 小） | 小-中 |
| **PagedAttention / 显存管理** | 分页 state；复用 buffer，避免 alloc+copy | 我们原来 einsum 的 copy 就浪费 → in-place 已修 |
| **speculative decoding** | 先用低精/截断近似“猜”，再精确验证 | 用于挑候选 |
| **chunked prefill / continuous batching** | batch 多条电路一起算 | 吞吐 |
| **linear attention / Mamba / DeltaNet**（recurrent state） | 用固定大小的 recurrent 表示（MPS/tensor network）代替 2^n | 省内存，但近似 |
| **GQA / MQA** | 共享 amplitude 块 | 不直接 |
| **MoE** | 条件执行：跳过当前没作用的门 | 小 |

## C. 优先级

1. numba/Triton kernel（已做原型，5.8×）
2. gate fusion + prefix cache
3. state 量化（complex32/bf16）→ 带宽再 ÷2
4. 稀疏 / MPS 近似

**注**：以上都是常数因子，2^n 的指数墙不变。
