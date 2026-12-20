# 痛点驱动的升级：Hamiltonian 引擎（qpu_v4_hamiltonian.py）

## 痛点 → 能力 对照
| lefttosolve 痛点 | 新能力 |
|---|---|
| 稠密 H 64GB MemoryError | Pauli-string H（稀疏），matvec O(terms·2^n) |
| 需要基态能 | Lanczos（numba matvec） |
| 需要"certified" 区间 | Ritz + 残差 enclosure：λ_min ∈ [μ−r, μ] |
| run.py 1 core / 2GB | 单核 numpy + numba，无大内存 |

## 新增模块
`qpu_v4_hamiltonian.py`（49 行）:
- `_apply_term(v, pstr, coeff, out)` numba: Pauli string 作用（bit k = qubit k, LSB=0）
- `h_matvec(v, pstrs, coeffs)` numba: Σ_terms
- `lanczos(matvec, N, iters, seed)`: Lanczos, 返回 eigvals + al,be,Qs
- `ritz_enclosure(...)`: 返回 (mu, r, lo, hi)

## 验证
- 4x4 Heisenberg (16 qubit, 48 Pauli terms):
  mu = -11.2284832084，r = 1.6e-14 → [−11.2284832084, −11.2284832084]
  = 前 2 轮稀疏 eigsh 的 -11.22848321 ✓；文献 -11.22848321 ✓
- 用时 3.6 s (单核)

## 约定（重要）
- bit k of basis index = qubit k (LSB = qubit 0)
- 稠密参考用 np.kron 时要注意 qubit 0 是最高位 -> 对比时用 kron(I, X) 之类
