# Novelty 加码：候选清单

目标：超出「快 10^6× / 30 qubit」这种工程 novelty。

| # | 新意 | 对比现状 | 状态 |
|---|---|---|---|
| N1 | mid-circuit measurement + classical feed-forward | QwenQPU: "ideal terminal measurement only" | 已 demo：teleportation 200 shots，min fidelity 1.0000 |
| N2 | noisy in-weights simulation（trajectory / density） | 都是 ideal | 未做 |
| N3 | in-weights variational（VQE/QAOA，任意旋转门） | QwenQPU 只有 H/X/T/CNOT | 未做 |
| N4 | "qubit capacity law": hidden d 能装 n qubit 需 2^(n+1) ≤ d | 新增理论 | 未做 |
| N5 | 完整量子算法套件：QFT、Grover、QAOA、VQE、QEC | QwenQPU: 48 微任务 | 未做 |

## N1 刚做掉的结果
- 3-qubit teleportation with mid-circuit measurement + classical feed-forward
- 200 shots: min fidelity 1.0000, mean 1.0000
- outcome counts {(0,1):58, (1,1):38, (0,0):55, (1,0):49} ~ balanced

## 下一步
- N1: 3-qubit bit-flip code（syndrome 测量 + 纠错）
- N3: 任意旋转门 + QAOA/VQE
- N4: 写「qubit capacity」小定理
