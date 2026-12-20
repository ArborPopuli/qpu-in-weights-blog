# Left-to-Solve 物理题：square-lattice Heisenberg ground-state energy — 探索

## 题目
ε0 = lim_{L→∞} E0(L)/L² (spin-1/2 Heisenberg AFM, square lattice, J=1)
- contract: certified computation → 输出有理数区间 [a,b] 包含 ε0
- progress 阈值: b < -0.668047 (上界) 或 a > -0.68 (下界)；目标宽度 1e-3
- 已知: QMC ε0 = -0.669441857(7) (Sandvik 2601.20189, 非 proof);
  upper -0.668047 (Chadha et al 2611.03241); 
  **不接受有限 torus 的 bound**（要 thermo limit relaxation / 无限格点态）
- Anderson star bound: ε0 ≥ -3/4; Néel: ε0 ≤ -1/2

## 我们做了什么（sanity check）
| L×L | n qubit | E0 | E0/site |
|---:|---:|---:|---:|
| 2×2 | 4 | -4.000000 | -1.000000 |
| 4×4 | 16 | -11.228483 | -0.701780 |

4×4: E0 = -11.228483 ✓ 与文献值 -11.22848321 一致
方法: 稀疏 H (1.09M nnz) + scipy eigsh (Lanczos), 0.08s

## 判断
- 4×4 只是 check，合同明确 "finite-torus bound alone is not accepted"
- 要有进步需：thermo-limit lower bound (SDP/relaxation) 或 infinite-lattice state
- 用我们的 statevector 模拟器本身不能给出 certified bound（numerics ≠ proof）
