# 今晚: 六边形战士 -> 打到底（速度到 wall + Trotter）

## 速度——到瓶颈的证据
- n=20 单门 ~285 us，读写 2x16MB=32MB -> 112 GB/s
- memcpy 实测 ~87 GB/s → 已 >= memcpy 带宽
- circuit-level driver (n=20): 26.9 ms vs per-gate 27.4 ms → 无增益
- gate fusion 4 qubit: 0.45x（16x16 块乘贵）
- sweep fusion (2 相邻 1q): 0.94x（cache locality）
- fp16: numba NotImplementedError
- 线程: numba 上限 8（NUMBA_NUM_THREADS 在 import 时锁）；openblas MAX_THREADS=2
- => 速度轴 at bandwidth wall

## 规模——本轮没突破
- n=32: 16GiB 单块分配 MemoryError
- 内存探测被安全策略挡
- numba threads 8 上限; openblas 只 2 线程

## 能力——新增: Suzuki-Trotter 时间演化
- 二阶对称 Trotter: exp(-iH dt) ~ exp(-iH_ZZ dt/2) exp(-iH_X dt) exp(-iH_ZZ dt/2)
- ZZ: cnot(i,j) Rz(j,-2*half) cnot(i,j); X: Rx(k, -2h dt)
- 验证 n=3: dt=0.1..0.0125 -> err 1.3e-3/3.3e-4/8.2e-5/2.1e-5 (∝dt²) OK
- n=10 t=1.0: steps 10/20/40 -> 1.2e-2 / 3.1e-3 / 7.7e-4 OK
- 符号: H=-ZZ-hX; expm_multiply(-1j H t, psi0)
