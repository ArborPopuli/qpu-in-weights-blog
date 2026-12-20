# QPU-v3 效率工程：云端逐项验证结果

日期：2026-12-20（task 24 续）

| 项目 | 结果 | 备注 |
|---|---|---|
| 结构化门（2×2 block） | ✅ n=10 14×，n=12 69× vs dense | 之前实测 |
| numba in-place kernel | ✅ n=20 1.74→0.30 ms（5.8×），~57 GB/s | 之前实测 |
| **gate fusion** | ✅ n=6: 24→19 (−21%)；n=8: 48→34 (−29%)；n=10: 96→62 (−35%)；1.74–1.89×；状态差 ≤1.3e-7 | 本轮 |
| **稀疏支撑集** | ✅ n=6 终态 8/64 非零；n=10 终态 256/1024 | H30/X20/T20/CNOT30 随机电路（只有 H 扩支撑） |
| **fp16 per-gate 量化** | ⚠️ 误差 ~1e-4，超过 5e-5 阈值 | 每门量化；不能直接上 |
| **读出成本** | n=20 `|ψ|²` 0.66 ms，sum 0.26 ms | 与单门同量级（0.30 ms）→ 算一次多次查值钱 |
| **Clifford stabilizer** | ✅ 正确性：n=4–6，20 trials、20 gates；n=50 11.5 µs/门；n=500 127 µs/门 | statevector n=50 不可能 |
| **batched circuits** | ✅ n=16, B=32: loop 23.4 → batched 9.4 ms（2.5×） | 多条电路一起算 |
| prefix/state cache | 1 次模拟 + 2 event 查询 ≈ 7.9 ms vs 2 次模拟 14.4 ms | 省 ~50%（n=20，24 门） |

## v3 端到端（numba + fusion，对比 v2 einsum）

| n | G | fused | v2 einsum | v3 | speedup | max|diff| |
|---:|---:|---:|---:|---:|---:|---:|
| 6 | 24 | 18 | 1.0 ms | 0.17 ms | 5.7× | 6e-9 |
| 8 | 48 | 35 | 1.3 ms | 0.35 ms | 3.6× | 7e-8 |
| 10 | 96 | 76 | 2.7 ms | 0.81 ms | 3.3× | 3e-8 |
| 16 | 96 | 80 | 47–128 ms | 2.3–2.5 ms | 19–56× | 5e-9 |
| 20 | 96 | 78 | 710–930 ms | 21–43 ms | 16–45× | 4e-8 |
| 30 | 24 | 22 | ~2.66 s/门 | **548 ms/门**（22 门 12.1 s） | ~5× | norm 0.99999994 |

- 共享 CPU 上计时波动大（同上 range）。
- n=30 的 548 ms/门 比理论 0.30 s/门 还慢 ~1.8× → numba kernel 的 `(i&mask)==0` 分支扫全数组，还有优化空间。

## 要点

- 真能兑现的：structured 门、numba kernel、gate fusion、Clifford stabilizer、稀疏支撑集、读出缓存、batching。
- 没兑现：fp16 每门量化（误差 1e-4 > 5e-5）；bf16 未测。
- 未做：MPS、Clifford+T 分解、把 Clifford 分支接进 v3。
- 代码：`qpu_v3.py`
