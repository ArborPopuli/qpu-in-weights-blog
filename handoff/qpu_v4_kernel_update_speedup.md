# QPU-v4 kernel 更新 v0.2（numba）— 速度结果

## 改动（qpu_v4_engine.py）
- `_k_apply1`：半索引遍历 2×2 门（v4 kernel：只遍历 bit=0 的索引 → 一半）
- `_k_cnot`：bitmask CNOT
- `_k_phase`, `_k_cp`：对角门直接乘相位（CP 从 5 步降为 1 步）
- `measure`：reshape(hi,2,lo) 边际 + 清零（不再 arange）
- `shots`：cumsum + searchsorted
- 正确性：与旧 numpy engine 差 5e-8

## 速度（随机电路，含 H/Rx/P/CNOT/CP）

| n | G | old numpy | new numba | speedup |
|---:|---:|---:|---:|---:|
| 6 | 24 | 0.8 ms | 0.21 ms | 3.6× |
| 8 | 48 | 1.6 ms | 0.46 ms | 3.6× |
| 10 | 96 | 4.0 ms | 1.02 ms | 3.9× |
| 12 | 96 | 6.1 ms | 1.18 ms | 5.2× |
| 16 | 96 | 58.2 ms | 2.83 ms | 20.6× |
| 20 | 96 | 888.9 ms | 28.97 ms | 30.7× |

- n=20 shots(1000) 与 measure 见运行输出
