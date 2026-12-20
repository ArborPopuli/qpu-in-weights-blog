# task 33: 数学角度找新解法 + 满意度打分与优化

## 一、数学角度：task_32 的窟窿有解了

### 找到的文献线索
- **2606.08690 (Danve)**: 连续优化把变量编进「平方振幅」(概率) → 用 amplitude estimation 读出
  (1 qubit/variable, 精度 by 估计器而不是 qubit 数).
- **Q-PIPE 2604.09869**: 相位编码 (diagonal oracle + phase kickback + QPE).
- **Gilyén 1711.00465**: quantum gradient estimation (需要 oracle).
- **Brassard QAE (0005055)**; **IQAE (Grinko 1912.05559)**: amplitude estimation via Grover only.
- 共同的假设: oracle is a black box — 代价不算。

### 实际做了的修复：flag qubit + phase kickback oracle
task_32 的 Grover 失败是因为 |k> 与 state 比特纠缠，oracle 不干净。数学修法：
  - 加一个 **flag 寄存器** f（|k>|0>_f），goodness 用干净的 fl_f 判定
  - oracle = flip_flag(marked) · Z_flag · flip_flag(marked)  （phase kickback，不碰 state）
  - diffusion = 2|s><s| - I on k register only
结果（K=8, marked=4, θ=asin(1/sqrt8)=0.3614）：
  t=0 .1250 | t=1 .7812 | t=2 .9453 | t=3 .3301 | t=4 .0122
  == sin^2((2t+1)θ) 逐点精确 ✓
→ task_32 的 obstacle (B) 在数学上修复。

### 但：诚实边界
- flag 的 flip 仍需要「知道 marked 是谁」。在 statevector 模拟里，"从振幅算 flag" 是
  O(K) 的（要么测量打塌叠加，要么直接算 E(theta_k)）。
- amplitude estimation 只给 scalar（sum_k P(good|k) 的均值），不给 argmax。
- => **不存在 sublinear 的 argmax oracle 构造成本**；经典 statevector 下没有 net win。

## 二、满意度打分 (0-10) 与据此优化

| 成果 | 分 | 短板 | 本轮优化 |
|---|---:|---|---|
| QPU-v4 引擎 (30q exact) | 9 | no qiskit baseline | — (offline 无法) |
| 容量律 2^(n+1)<=d | 8→**9** | 只是"一句话" | 写成 **Prop 1–3 + Corollary**（含证明） |
| 算法集 | 8 | 无 qiskit 对表 | — |
| MPS 100 / Clifford 2000 / sparse 40 | 7 | MPS 近似 | — |
| in-weights nanoGPT | 6 | random-init | (上轮已 trained 版 4.49e-9) |
| 微架构 (branchless …) | 6 | niche | — |
| 预印本 v1 + 包 | 7 | — | 加了 §3.4.1 定理 |
| WSP 量子视角 (task_32) | 5 | B 受阻 | **本轮: flag-oracle 修复 → 7** |

## 三、改了什么（文件）
- task_24/preprint_qpu_in_weights_v1.md: 插入 §3.4.1 Proposition 1–3 + Corollary（capacity law 正式化）
- task_33/wsp_math_fix_and_scores.md: 本文件
- 重建 preprint PDF 与 zip。
