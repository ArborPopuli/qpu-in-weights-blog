# Shastry-Sutherland 下界（选 A）— 本轮进展与卡点

## 学到的（论文 cond-mat/0104385）
- 下界 = 把 H 分解成不重叠簇 H=Σ H_i^N；每簇的临界 x_c,N → min 是下界
- 4-site plaquette: x_c = 1/(2S+1) = 0.5 (S=1/2) ✓ 验证 (数值 x_c=0.5)
- 31-site cluster → 0.5914 (论文)
- 上界是 variational cluster ansatz（32-site → 0.7050）

## 本轮做成的
- 4-site plaquette 数值验证 x_c=0.5 ✓
- L=4 torus 用"对角完美匹配"（backtracking 找到）→ g=0 E0/site=-0.375 正确 ✓
- 但 L=4 torus 的 E0/site **总 < -0.375**（g=0.6: -0.44 … ) → 有限 torus 给不出下界（预期，论文也说）

## 卡点（未解决）
1. **簇的几何定义没找到**：论文 Fig 3 的 31-site 簇是图片，HTML 里没描述
2. torus 不能用（有限尺寸总比 infinite 低）；需要论文那种 cluster decomposition
3. 即便算出簇的 x_c，还要 interval arithmetic 的「精确 PSD 证明」（run.py + claim.json）
4. run.py 限 10 min / 1 core / 2 GB

## 若要继续
- 找出 31-site 簇的构造（读 PDF 的 Fig 3 描述 / 找 OpenRSI physics-commons issue #60 的论证）
- 或者建小簇（12/24 sites，论文 Fig 3 提到的）看 x_c 能否 > 0.63（要超过 AI 在 0.63 的 claim）
