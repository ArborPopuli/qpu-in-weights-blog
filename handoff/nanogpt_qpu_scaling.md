# nanoGPT 里塞更多 qubit（加宽 n_embd）

| n_embd | n qubit | max|diff| vs engine | torch 24层 | 稠密 QPU 参数 |
|---:|---:|---:|---:|---:|
| 128 | 6 | 4.5e-9 | 0.15 ms | 0.39M |
| 512 | 8 | 3.1e-9 | 0.92 ms | 6.3M |
| 1024 | 9 | 3.0e-11 | 4.5 ms | 25.2M |

规则: 2^(n+1) <= n_embd  → n <= log2(n_embd)-1
- 256→7, 512→8, 1024→9, 2048→10, 4096→11

其余两条路子（未测）:
- 序列维度 T×d: block_size 32 × 128 = 4096 → n=11
- 一个 d 里塞多个寄存器: d=128 → 2×5-qubit 或 4×4-qubit

代价: 稠密 nn.Linear 是 4^n 增长；结构化时
- n=9: 1q gate 2048 非零 (8×N/2), CNOT 1024 非零，vs 稠密 1.05M → 省 ~500×
