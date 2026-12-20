# lefttosolve 物理题：都试了一轮 — 痛点记录

## 试了 3 个
| 题目 | verdict | 痛点 |
|---|---|---|
| square-lattice-heisenberg-ground-state-energy | ✗ 合同不收 finite torus | 4x4 精确 E0=-11.228483 ✓ 与文献一致；但合同要 thermo-limit bound |
| shastry-sutherland-dimer-phase-boundary | ✗ 簇几何不对 | LxL torus 破坏 dimer 匹配（L=4 g=0: E0/site=-0.25 vs 应 -0.375）；需 Low-Muller-Hartmann 的 31/32-site 簇；L=4 稠密 H 是 64GiB MemoryError，需稀疏 |
| bb84-one-way-error-threshold | ✗ 与模拟器无关 | 需协议设计 + interval arithmetic 证明；不是 statevector 能算的 |

## 主要痛点（跨题目）
1. **certified 合同要求「thermodynamic-limit」或「cluster decomposition 精确 PSD 证明」**，不是小簇数值
2. **没有「小 qubit 系统精确对角化」这类可做进度的问题**（Lean proof 类要形式证明）
3. **几何/边界细节**：周期 torus 的 dimer 匹配在奇数 L 破坏；SS 需专门簇
4. 稠密 H 上 L=4 → 65536^2 = 64 GiB 直接 MemoryError（必须稀疏）
5. run.py 限 10 分钟 / 1 core / 2 GB → 我们的 30-qubit statevector 用不上（内存）

## 可继续的（如果还想做）
- SS 下界: 重建正确的 cluster decomposition（读 cond-mat/0104385），做 PSD 检查
  （用我们的稀疏/statevector 对角化 → 但可能还是要 exact rational LDL^T）
- 换「certified」但纯经典/小规模 provable 的（如 percolation 阈值，非量子）
