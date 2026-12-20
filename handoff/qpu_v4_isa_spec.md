# QPU-v4 ISA 规范 (v0.1)

## 1. 状态
- n qubits, statevector ψ ∈ C^{2^n}, complex64；index = Σ b_q 2^q（bit q = qubit q）
- 内存: 2^n × 8 B；耗时: structured 门 O(2^n)/门

## 2. 门集
- 单比特: H, X, Y, Z, T, P(θ)=diag(1,e^{iθ}), Rx(θ), Ry(θ), Rz(θ)
- 双比特: CNOT, CZ, CP(φ) = P(φ/2)_c · CNOT · P(−φ/2)_t · CNOT · P(φ/2)_t
- 通用性: {H, P, CNOT} 即可 → arbitrary 1-qubit + CNOT → universal

## 3. 测量
- shots: 按 |ψ|² 采样
- mid-circuit: 测 qubit q → 结果 r，态塌缩，写入经典寄存器
- 条件门: if c == v: apply q
- 期望: ⟨O⟩、Pauli expectation

## 4. 噪声
- depolarizing trajectory: 每门后以概率 p 施加随机 Pauli (X/Y/Z)
- density matrix（n≤12 可选）

## 5. 接口 JSON
{"n": 3, "ops": [["H",0],["CP",0,1,0.785],["CNOT",0,1],["MEASURE",0,"c0"]], "shots": 1024}

## 6. 已验证
见 qpu_v4_ten_milestones.md
