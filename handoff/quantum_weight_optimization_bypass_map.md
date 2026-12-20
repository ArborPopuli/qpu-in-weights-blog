# 量子优化/得到大模型权重：瓶颈 → 结构性绕过 vs 直面

日期：2026-12-20（task 24 续）

## 总览

| # | 瓶颈 | 能否绕过 | 绕过的办法 | 直面要什么 |
|---|---|---|---|---|
| 1 | 叠加 10⁹ 权重要 10⁹ qubit | 能（改问低维离散问题） | 只量子化低维离散旋钮；低秩 latent + 码本；用 sampler 不用全叠加 | 证明 loss 在权重空间有效维度低/可分解 |
| 2 | Grover oracle 比经典还贵 | 能（不要黑箱 oracle） | 局部二阶 QUBO（2K 次经典 eval 预计算 g,H）；problem-inspired Hamiltonian；退火器本身即能量 | 全 forward 的可逆电路（目前不现实） |
| 3 | loss 连续/非凸/非局域 | 能（局部化） | 局部二次化 + trust region；只处理离散结构；Ising/QUBO 公式 | 非凸连续优化的量子优势定理（无） |
| 4 | VQA barren plateau | 能（不用 VQA） | 退火 / QAOA（problem-inspired）、warm start、local cost、小参数 | BP-free ansatz 类的理论 |
| 5 | dequantization + 数据加载 | 部分 | oracle sketching（2026）、classical shadows、low-rank | 找 provably 不可 dequantize 的问题 |
| 6 | 硬件规模 | 部分 | ≤20–30 qubit 经典模拟做验证；D-Wave 千-bit QUBO；error mitigation | 容错 |
| 7 | VQA 参数少 vs 10⁹ 权重 | 能 | 量子只输出少量系数；量子只做局部决策 | — |

## 逐条

### 1. 维度墙
- 绕过：**只把“离散结构旋钮”放进量子态**（block mask、量化 bit 分配、MoE 路由、layer skip）→
  10²–10⁴ 个二元变量。
- 低秩 latent / 码本：把选择空间压到可枚举的小集合。
- 不用“全叠加”，用采样式物理（退火）也可以。
- 直面：需要理论证明有效维度低。

### 2. Oracle
- 绕过核心：**不要 Grover 的黑箱 oracle**。
  取经典最优点附近的局部二次展开：L(x)≈L0+gᵀx+½xᵀHx，x∈{0,1}^K。
  g, H 用 2K 次经典前向/有限差分算；然后用 QAOA/退火解 QUBO。
- 另一条：把 loss 写成一个可从测量直接读的 problem-inspired Hamiltonian。
- 直面：把整网 forward 做成相干可逆电路。

### 3. loss 不友好
- 绕过的标准招：局部二次化 + trust region（在已训练模型周围）。
- 只对天然离散的决策做 Ising/QUBO（量化、剪枝 mask、路由）。
- 直面：连续非凸优化是否有量子优势（目前没有正面定理）。

### 4. barren plateau
- 绕开的做法：完全不用 hardware-efficient VQA；
  用退火/QAOA 这种 problem-inspired 的线路；用 warm start（经典初值）；
  local cost 的 observable；参数尽量少。
- 直面：BP-free ansatz 分类理论。

### 5. dequantization / 数据加载
- 绕过：oracle sketching（Zhao/Preskill 2026）、classical shadows；low-rank 数据。
- 直面：找到 provably 不可 dequantize 的问题（需要 quantum interference）。
- 注意：若被 dequantize 成一个更好的经典算法，那也是收获。

### 6. 硬件
- 绕过：先在 ≤30 qubit 的经典模拟上验证（我们本机就这个能力）；
  用 D-Wave 的千 bit 级 QUBO；error mitigation。

## 3 个可落地的 “bypass stack”

### A. 局部 QUBO 扰动（最推荐）
1. 取已训练模型；
2. 选 K 个离散自由度（量化 bit 宽 / block mask / 路由）；
3. 2K 次前向 + 二阶差分 → QUBO: L≈L0+gᵀx+½xᵀHx；
4. QAOA/量子退火解 QUBO；对比经典 SA / greedy；
5. 放回模型验 loss。
→ 同时绕过 #1 #2 #3 #4 #7；剩 #5（若 SA 同样好，就退化为经典结果）。

### B. 量子 Boltzmann 采样器
用退火做 Gibbs 采样，替换训练里的采样步（latent / routing / RBM）。
→ 有 D-Wave RBM 实验（正反都有）。

### C. 低维 latent 上的量子搜索
先低秩分解 W=W0+UV；在低维系数空间的码本选择上做 2^m (m≈10–20) 搜索。
→ 可用 statevector 做小规模验证。

## 判决
- 有实质希望的"结构性绕过"只有 A。
- A 的首要检验：在 toy 上 **QAOA 模拟 vs 经典 SA** 有没有差。
- 其他要么是已有子任务，要么需要新理论。
