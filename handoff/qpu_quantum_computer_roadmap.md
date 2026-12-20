# 我们的东西 = 一台（经典模拟的）量子计算机：路线

日期：2026-12-20（task 24 续）

## “有用”的标准（量子计算机版）
- 能跑真的量子算法，并对上解析解 / Qiskit / 精确对角化
- 不是“量子概率问答”，不是 LLM 应用

## 已具备（v3）
- 可编程的 statevector 引擎：n ≤ 30（云）/ 31–32（Mac）
- 门：H/X/T/CNOT（v3 的 U 支持任意 2×2 → 加旋转门几乎免费）
- 精确；n=6 24 门 0.17 ms；n=30 548 ms/门
- 已验：gate fusion、numba kernel、Clifford stabilizer（n=500）、稀疏 support

## 从“态矢模拟器”到“可编程量子计算机”还缺什么

1. **门集补全（通用门集）**
   - 任意单比特旋转 Rx/Ry/Rz(θ)（连续角度）
   - 控相位 / CZ / iSWAP / SU(4) 分解
   - Clifford+T 合成
2. **测量与采样**
   - shots（按 |ψ|² 采样）
   - 中段测量 + 经典反馈
   - Pauli 期望 ⟨O⟩
3. **噪声**
   - 密度矩阵（4^n，n≤12–14）或 trajectory
4. **程序接口**
   - 线路文本 / QASM-like → 编译 → 执行
5. **算法库**
   - QFT/QPE、Grover、QAOA、VQE、QEC、teleportation
6. **规模 + v4 性能**
   - kernel 分支优化 (~2×)、稀疏路径、Clifford 路径、batching

## 「有用」的里程碑（每个都可对答案）
- A. QFT n≤10：对解析解
- B. Grover n=3–8：√N 放大曲线
- C. QAOA MaxCut n=8–20：对 brute force
- D. VQE H2（4 qubit）：基态能量对精确值
- E. QEC：3-bit-flip / 5-qubit code
- F. 把量子计算机塞进权重（v2 block）→ “LLM 里有一台量子计算机”

## 下一步（我现在做）
1. v3 加任意 1-qubit 旋转门 + shots 采样
2. 跑 QFT + Grover 作为第一份“量子计算机”成绩单
