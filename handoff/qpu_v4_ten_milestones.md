# QPU-v4：本轮 10 项（一起做完）

| # | 项目 | 结果 |
|---|---|---|
| 1 | Rx/Ry/Rz + 普适性 | 对 expm 误差 2.8e-8；ZYZ 参数化覆盖 SU(2)（1.3e-7） |
| 2 | Pauli 期望 | <Z>diag vs <Z>op 误差 9.3e-8（X/Y 也一致） |
| 3 | depolarizing 噪声（Bell） | p=0→1.0000；0.01→0.9865 (理论 0.9801)；0.05→0.9105 (0.9025) |
| 4 | Grover n=3–8 | 与 sin²((2k+1)θ) 全对，最大误差 1.4e-7 |
| 5 | QPE (m=4) | φ=0.3 → 峰值 k=5 (0.3125) prob 0.876；φ=0.625 → 10 prob 1.000 |
| 6 | QAOA MaxCut C4 | p=1: <cut>=3.0000；p=2: 3.9688（精确 4） |
| 7 | VQE H2 (2q, Qiskit H2 哈密顿量) | 精确 E0=-1.879835；VQE=-1.879835，err 1.5e-11 |
| 8 | TFIM 精确对角化 | n=4: -4.75877; n=6: -7.29623; n=8: -9.83795（E0/n → -1.23） |
| 9 | Clifford 路径 | n=14 G=48: statevector 4.14 ms vs stabilizer 0.210 ms → 20× |
| 10 | QPU-v4 ISA spec | 写成 qpu_v4_isa_spec.md |

## 还差
- sparse 路径接进 v4；qiskit 对表（未安装 qiskit）；QPE 更高位精度
