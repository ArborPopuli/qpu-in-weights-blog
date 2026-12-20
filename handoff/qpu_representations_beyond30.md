# 突破 30 qubit：几种表示的实测（task 24）

| 表示 | 到达 n | 条件 | 证据 |
|---|---:|---|---|
| dense statevector (complex64) | 30（云）/ 31–32（Mac） | 通用 | n=30: 0.25 s/门；state 8.6 GB |
| **MPS (χ=64)** | **n=100** | 低纠缠（浅电路） | n=100 L=4: 7.2 ms, χ=16, err 0；n=64 L=8: 192 ms, χ=64, err 1.25e-12 |
| **Clifford stabilizer** | **n=2000** | Clifford-only | n=2000 2000 门 0.75 s；n=1000 0.39 s |
| **sparse dict** | **n=40** | support 小 | n=40 G=96: support 131072 (0.00001%), 373 ms |

## MPS
- 结构：A[i] shape (χ_l, 2, χ_r); 1q gate einsum；2q SVD + 截断
- 验证：n=12 L=4 χ=16 fidelity 0.9999988；χ≥4 截断误差 0
- 可扩：浅电路 (L=4) χ=16 就够 → n=100；L=8 需要 χ=64

## Clifford
- tableau (x,z,r 位)
- n=500 0.11s / n=1000 0.39s / n=2000 0.75s（各 1000–2000 门）

## sparse
- dict 表示；support 只在 H 门时分裂
- 随机 H30/X20/T20/CNOT30 电路：n=40 support 131072 / 2^40

## 结论
- 三种表示都能突破 30：MPS→100，Clifford→2000，sparse→40
- 都有前提：MPS 低纠缠；Clifford-only；sparse 低支持
- 通用精确 statevector 的 2^n 墙仍在大约 n=30–32
