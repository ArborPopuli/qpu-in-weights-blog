# Shastry-Sutherland 下界 — 继续（PBL 续）

## 新找到的关键信息
- Physics Commons dataset card: frontier-shastry-sutherland-063
- **0.63 证书** = 一个 **18-site spin-rotation-invariant operator**，其平移 + 8 个对称像
  求和 = H + 3N/8  →  operator sum-of-squares 分解（证 PSD）
- GPT-6.2 Astra，~29 min，L4 score 100
- 之前 LMH 0.5914 是用 31-site 簇
- 目标：>0.63 或 <0.7050

## 本轮做成的
- 找到了 SS 的周期性 torus 对角线规则: **x odd → diagonal (x,y)-(x+1,y+1)**
  → 2x2, 4x4, 2x4 都是完美匹配 ✓
- 4x4 torus: g=0 E0/site=-0.375 ✓
- 2x9 (18 sites) torus: g=0.5 → -0.375 (dimer) ✓; g=0.63 → -0.478 (< dimer) 
  → 有限 torus 不是好的 dier 簇 (finite-size effect 同前)
- 4-site plaquette x_c=0.5 ✓ (论文公式 1/(2S+1))

## 卡点
- 18-site SOS operator 的几何/构造没拿到 (dataset card 只给了 size)
- 要构造: 找 PSD operator O (18-site) 使 ∫translate+sym = H+3N/8 → 大 SDP (2^18 维)
- 不是 statevector/numba 能直接算的 → 与 QPU 主线无关

## 建议
- 若继续: 需要读 GPT-6.2 提交 (best_run/submission) — 要 access 权限 (HF dataset, 可申请)
- 否则: 收尾
