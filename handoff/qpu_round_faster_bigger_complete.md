# Round: 更快 / 更大 / 更全

## 更快
| 项目 | before | after | 加速 |
|---|---:|---:|---:|
| circuit-level numba driver (n=6, 24门 一次性调用) | 151 µs | **3.8 µs** | 40× |
| 同上，换算 vs QwenQPU 662s | — | 3.8 µs | **1.7×10^8×** |
| in-weights 24 层 → 编译成 1 层 | 191 µs | **16.7 µs** | 11.5× |
| 线程扩展 n=20 96门 | 1T 106ms | 8T 27.2ms | 3.9× |

- 单次 numba 调用把 24 门的 Python 开销（~5µs/门）全消掉
- 线程: 1→2→4→8 = 106→54.9→28.4→27.2 ms（4 线程后饱和）
- 编译单层 U_total @ e0 == ref: 1.2e-10

## 更大
- **n=31 成功**: 用 split float32 (Re/Im 各 8.6GB) 分配避开 16GiB 单块 MemoryError
  - H(q0) 结果 0.7071/0.7071 正确；**单门 0.52 s**（n=30 是 0.25s）
- Clifford n=5000, 5000 门: **0.20 s**
- MPS χ=128: n=64 L=8 → 0.38s, err 1.5e-28; n=100 L=8 → 0.65s; n=128 L=4 → 0.01s

## 更全
- Toffoli (CCX): truth table 8/8
- CSWAP (Fredkin): truth table 8/8
- amplitude damping 轨迹: |1>, γ=0.3 → mean P1 = 0.7076 (理论 0.70)
