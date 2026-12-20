# QPU-v4: A & B COMPLETE

## A — 把「量子计算机」补齐

| item | 状态 | 证据 |
|---|---|---|
| universal gate set | ✅ | Rx/Ry/Rz vs expm 2.8e-8；ZYZ 覆盖 SU(2) 1.3e-7；CP 分解 7.8e-9；apply2 iSWAP exact |
| shots | ✅ | QFT|0> 4096 shots，64 结果全覆盖，hist/expected≈1.0 |
| mid-circuit measurement | ✅ | teleportation 200 shots fid 1.0；QEC syndrome |
| Pauli expectation | ✅ | <Z> 9.3e-8；X/Y 一致 |
| reset | ✅ | reset 后 P(q=1)=0 |
| noise (trajectory) | ✅ | Bell p=.01→.9865 (theory .9801)；p=.05→.9105 (.9025) |
| noise (density matrix) | ✅ | p=.01→.9801；p=.05→.9033；n=12: 134 MB |
| circuit JSON → engine | ✅ | qpu_v4_engine.py: QPU + run_json（Bell+MEASURE 测试） |
| QPU-v4 ISA spec | ✅ | qpu_v4_isa_spec.md |

## B — 算法里程碑

| 项目 | 规模 | 结果 |
|---|---|---|
| Grover | n=3–8 | 与 sin²((2k+1)θ) 全对，max err 1.4e-7 |
| QFT | n=4–8 | vs DFT max err 9.4e-8 |
| QPE | m=5–8 (n=6–9) | φ=0.3：峰值 k/2^m → .313/.297/.297/.301 |
| QAOA MaxCut | n=8,12,16,20 | p=1 ratios .874/.688/.805/.750 |
| VQE H2 | 2q | −1.879835 = exact |
| VQE H2 | 4q (pyscf JW) | −1.137270 vs FCI −1.137270, err 4.99e-10 |
| QEC | 3-qubit bit-flip | fidelity 1.0; syndrome 100/100 |
| QEC | 5-qubit perfect code | 15/15 single-qubit errors corrected |
| TFIM | n=4,6,8 | E0 −4.75877 / −7.29623 / −9.83795 |

## 遗留
- qiskit 对表（未安装 → 用解析/DFT/FCI 对）
- sparse 路径正式接进 v4 engine
- QAOA p=2 对 8–20（目前 p=1）
