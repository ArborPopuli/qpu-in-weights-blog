# 针对性速度优化（3 种表示 + dense fusion）

| 表示 | 场景 | 优化前 | 优化后 | 加速 |
|---|---|---:|---:|---:|
| Clifford tableau | n=500, G=1000 | 0.11 s | 0.015 s | 7.3× |
| Clifford tableau | n=1000, G=2000 | 0.39 s | 0.034 s | 11.5× |
| Clifford tableau | n=2000, G=2000 | 0.75 s | 0.047 s | 16× |
| MPS (QR 快路) | n=64, L=8, χ=64 | 192 ms | 158 ms | 1.2× |
| MPS (QR 快路) | n=100, L=4 | 7.2 ms | 7.0 ms | ~1.0× |
| sparse dict→numpy | n=24, G=96 | 71 ms | 3.5 ms | 20× |
| sparse dict→numpy | n=30, G=96 | 581 ms | 14.3 ms | 40× |
| sparse dict→numpy | n=40, G=96 | 386 ms | 8.0 ms | 48× |
| dense 门融合 | n=16, G=96 | 2.32 ms | 1.91 ms | 1.21× |
| dense 门融合 | n=20, G=96 | 23.4 ms | 18.0 ms | 1.30× |

## 做法
- **Clifford**：Python 循环 tableau → numpy uint64 位矩阵向量化（x,z 各 (n,ceil(n/64))）；与旧版逐位一致
- **MPS**：当 min(l·2, 2·r) ≤ χ 时无需截断 → 用 QR 替 SVD
- **sparse**：dict → numpy idx/amp 数组（H 用 unique+inverse 分组）；与 dict 差 7e-9
- **dense**：相邻同 qubit 的 1q 门合并（u(q, U)）；96→80 门，状态差 3.3e-8

## 结论
- 稀疏 & Clifford 是最大赢家（20–48× / 7–16×）
- dense 已贴着带宽上限，fusion 还能再收 1.2–1.3×
- MPS 的 SVD 仍是瓶颈（只在 no-truncation 时拿了 QR 的小收益）
