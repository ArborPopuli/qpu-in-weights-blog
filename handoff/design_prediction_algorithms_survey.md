# 离散结构预测 / 设计：算法谱系（以 mRNA / RNA 二级结构为主）

背景：我们的小规模 mask 搜索实验（从 32 个隐单元里挑 9 个）与「mRNA 二级结构预测/设计」
同属「指数大离散空间里做结构选择」的同一大类。下面是该领域已有的算法族，供借鉴。

## 一、RNA 二级结构预测（给定序列，预测结构）

| 方法 | 代表 | 核心算法 |
|---|---|---|
| Nussinov 1978 | 最大碱基对数 | O(n^3) 区间 DP（最简结构模型） |
| Zuker 1981 / RNAfold | 最小自由能 MFE | O(n^3) DP + Turner 最近邻能量参数（环分解） |
| McCaskill 1990 | 配分函数 Z = Σ_s exp(-ΔG(s)/RT) | DP 求 Z 及其偏导 → 碱基配对概率（marginals） |
| 采样 | RNAsubopt / Sfold | 从 Boltzmann 分布做随机回溯采样 |
| 学习参数 | CONTRAfold (2006) | 条件对数线性模型，用数据学能量权重 |
| 深度学习 | SPOT-RNA, E2efold, RNA-FM, RhoFold | 2D CNN / U-Net / 预训练 RNA 语言模型（transformer） |
| 混合 | 2025–26 若干 | 热力学约束 + 神经网络打分 |

近年综述：Ward et al. 2025 Briefings in Bioinformatics（mRNA folding algorithms for
structure and codon optimization）；Sacco et al. RNA 2026；Chaturvedi et al. 2025
（Transformers in RNA structure prediction）。

关键点：**配分函数 / marginal** 是 RNA 领域的“all-at-once”对象：DP 在多项式时间算
Z = Σ_s e^{-E(s)}，然后得到每个碱基配对的概率。这是经典精确的 ensemble 方法。

## 二、RNA 反向设计（给定目标结构，设计序列）

| 算法族 | 代表 | 备注 |
|---|---|---|
| 贪心自适应行走 | RNAinverse (Hofacker 1994) | 随机起始，逐位变异；最老也最常用 |
| 局部搜索 / MC / SA | NEMO, MODENA, ERD | 常做多起点 |
| 遗传算法 | RNA-SSD | |
| 约束规划 (CP) | RNAiFold (2013), RNAiFold2T, MoiRNAiFold | 精确、可枚举 |
| 树搜索 | MCTS-RNA | 蒙特卡洛树搜索 |
| 连续优化 + 采样 | SamplingDesign (Nat Commun 2026) | 连续变量 + Monte Carlo 采样 |
| 生成式 / RL | SentRNA, "Designing RNAs with Language Models" (2026), flow-matching + RL (2026), CodonRL | 近年主流方向 |
| 分治 | 2026 Motif-level divide-and-conquer；Montparnasse | 长序列可扩展 |

基准：Eterna100 / Eterna100V2。综述：Churkin et al. Briefings in Bioinformatics 2018；
Mukherjee et al. 2026 update。

## 三、mRNA 设计（更接近“设计”任务）

- **LinearDesign**（Zhang et al. 2023）：把密码子选择与二级结构放进同一个 DP（codon DAG），
  联合优化 CAI 与 MFE；
- CDSfold (2016)：设计 CDS 使二级结构最稳；
- CodonRL (2026)：RL 做多目标密码子优化；
- mRNAfold (2026)：suboptimal folding 联合优化全局稳定性/局部结构/密码子；
- 数学规划：codon optimization 的 ILP/凸优化（Şen et al. 2020）；
- **量子退火**：mRNA codon optimization with quantum computers（Fox et al. 2021）。

## 四、抽象出来的算法族（可迁移到我们的 mask 搜索）

1. 区间 DP / 分解式精确算法（仅当目标可分解）
2. 配分函数 + marginal + Boltzmann 采样（“all-at-once”）
3. 贪心 adaptive walk / local search
4. 模拟退火 / Monte Carlo（多起点）
5. 遗传算法
6. 约束规划 / ILP / SAT
7. MCTS / 分支限界 / beam search
8. RL / 生成模型（flow matching, 语言模型, diffusion）
9. 连续松弛 + 采样
10. 分治（长序列）
11. 量子退火（小规模 QUBO）

## 五、给我们 mask search 的借鉴点

- **指标演化**：RNA 领域从“MFE 结构对不对”进化到 **ensemble defect**（目标结构在
  Boltzmann 系综里的期望错误数）—— 与我们的“cheap proxy 指标 ≠ 真实指标”是同一问题：
  指标要覆盖整个分布，不能只看一个 argmin。
- **配分函数 / marginal**：我们对 mask 的 mean-field 是它的最粗版本；可试
  “belief propagation / cavity” 式 marginal。（我们 mask 的 energy 不可分解 → 没有 exact DP。）
- **多起点 + 局部搜索**（RNAinverse 的老套路）在我们这里 = random restart + greedy/SA。
- **CP / SAT** 只在约束是结构化的时候可行。
- **MCTS / RL** 我们还没试。

## 六、我们的 pilot 现状（中断点）

- dense (h=32) : test loss 1.429 / acc 0.804
- magnitude top-9  : E0=2.446 / E=1.340
- greedy(E0)      : E0=1.160 / E=0.709
- random 400 ×3   : E = [0.667, 0.681, 0.698]  （均值 0.682）
- 未跑：SA(E)、MF 多seed、CEM、oracle2000
