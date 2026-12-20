# QPU-v4 里程碑：QFT (n=4–8) + 3-qubit bit-flip QEC

日期：2026-12-20（task 24，接 qpu_research_plan_next.md 第 1/3 步）

## 1. 新门：P(a) 相位门 + CP 门（CNOT 分解）
- P(a) = diag(1, e^{ia})
- CP(φ) = P(φ/2)_c · CNOT · P(−φ/2)_t · CNOT · P(φ/2)_t
- 对 diag(1,1,1,e^{iφ}) 的误差: 7.8e-9

## 2. QFT n=4–8（教科书电路：H + CP(π/2^k) + 末尾 swaps）
| n | max|QFT − DFT| |
|---:|---:|
| 4 | 1.35e-7 |
| 5 | 1.51e-7 |
| 6 | 1.34e-7 |
| 7 | 1.13e-7 |
| 8 | 9.40e-8 |
- QFT|0⟩ uniform: max |p−1/N| = 3.35e-8
- QFT⁻¹ QFT = I: 8.9e-7
- 4096 shots：64 个结果全覆盖，hist/expected ≈ 1.0

## 3. 3-qubit bit-flip QEC（5 qubit：3 data + 2 ancilla）
- syndrome s1=Z0Z1, s2=Z1Z2 → CNOT 到 ancilla → 测 ancilla
- syndrome 映射（每个 100 shots）：
  - no error → (0,0) 100/100
  - X0 → (1,0)；X1 → (1,1)；X2 → (0,1) 100/100
- 纠错后 fidelity 1.0000（100 shots 每个 case）

## 还差
- sparse + Clifford 路径接到 v4
- QPE、Grover 3–8
- qiskit 对表（qiskit 未安装；先用解析/DFT 对表）
- QPU-v4 ISA 文档
