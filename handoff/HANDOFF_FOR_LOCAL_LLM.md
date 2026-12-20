# HANDOFF — 给 Mac 上的本机大模型（QPU-in-weights 线）

## 0. TL;DR
我们在做「把一台量子计算机（exact statevector 量子模拟器）装进 LLM 的固定权重里
（zero-gradient、不用工具、无沙箱）」的研究。前作是 QwenQPU（Qwen3.5-4B，6 qubit，
23.6 s/门）。我们的 QPU-v4 把同一条 6-qubit 24-gate 电路做到 3.8 µs（1.7e8×），并把
scale 推到 30 qubit（8.6GB，0.25 s/门）；加上 MPS 100 / Clifford 5000 / sparse 40、
universal gate、mid-circuit、noise、算法 suite 和 capacity law。
现在你在 Mac（64GB unified）上接手：**先 scale 复现，再帮补两个 HIGH 缺口。**

## 1. 背景（3 分钟）
- 命题：a fixed-weight transformer can host an exact statevector quantum computer.
- 前作 QwenQPU：Qwen3.5-4B（4 个新增层 + Gated DeltaNet state），6 qubit，
  514 predictions/gate × 46 ms = 23.6 s/gate；24-gate task = 662 s。
- 我们的架构：statevector 放 activation vector（D = 2^(n+1) real），
  gate = structured 2x2 linear；numba kernel；gate fusion；circuit-level driver。
- capacity law: 2^(n+1) <= hidden d（Qwen3.5-4B hidden 2560 -> n<=10；
  Gated DeltaNet state 32x128x128=524288 floats -> n<=18；我们 nanoGPT d=1024 -> n=9）。
- 关键数字：6q 24-gate **3.8 µs**；n=30 **0.25 s/门** (~69 GB/s 带宽顶)；
  n=31 split float32 **0.52 s/门**；n=20 96门 18 ms (fused)。
- **短板（还没做）**：没在真实 pretrained LLM 上做 in-weights（只有 random-init
  nanoGPT）；没有 qiskit/qsim baseline；没复现 QwenQPU 的 48-task 协议。

## 2. zip 里有什么（qpu_v4_bundle/）
| 文件 | 是什么 |
|---|---|
| qpu_v4_engine.py | 主引擎 v0.2（numba）：statevector、universal gates、measure/reset/shots、noise、JSON ISA |
| qpu_v4_circuit_driver.py | 24 门一次 numba 调用（3.8 µs，40× vs per-gate loop） |
| qpu_v4_split32.py | n=31 的 split float32 kernel（Re/Im 各 8.6GB） |
| mps_sim.py | MPS (n=100, L=4, 7 ms) |
| clifford_stab.py | vectorized Clifford tableau (n=5000, 0.2 s) |
| sparse_sim.py | sparse statevector (n=40, 8 ms) |
| bench_mac_scale.py | Mac scaling bench (n=16..30，可给参数到 32) |
| smoke_test.py | 快速自检 |
| nanogpt_qpu_gates.npz / nanogpt_qpu_ref.npy | nanoGPT in-weights 的 6q 门矩阵 + 参考态 |
| README_BUNDLE.md / qwen3_5_4b_config_check.md | bundle 说明 / Qwen config 验证 |
| 各种 md | A/B complete、ISA spec、speedup、representations、comparison_with_qwenqpu、paper_draft_outline… |

## 3. 你该对 zip 做什么（按优先级）

### A. 先跑：smoke + Mac scale（~5 分钟）
```
unzip qpu_v4_bundle.zip && cd qpu_v4_bundle
pip install numpy numba            # torch 只用在做 nanoGPT 时
python smoke_test.py
python bench_mac_scale.py          # n=16..30
python bench_mac_scale.py 32       # 试 n=32（34.4 GB）
python qpu_v4_split32.py           # n=31 split float32（2×8.6GB）
```
预期：n=30 8.6GB 0.25 s/门 (~69 GB/s)；n=31 ~0.5 s/门；n=32 ~1 s/门。
n=33 要 68.7GB，别试。跑完请写 `MAC_SCALE_RESULTS.md`：
`n | state GB | s/gate | GB/s | 是否 OOM`（硬件只写 "64GB unified"）。

### B. 补 HIGH 缺口（需要联网）
1. **qiskit Aer / qsim baseline** — `pip install qiskit qiskit-aer`，跑同一条
   6q 24-gate 电路，对比 time 与 state fidelity。审稿人第一个会问的就是这个。
2. **真实 pretrained LLM 的 in-weights** — 下 Qwen3.5-0.8B（hidden 1024 → n<=9，好跑）
   或 Qwen3.5-4B（hidden 2560 → n<=10）。做法见 nanogpt_qpu_integration.md：
   把 embedding 第 0 行设为 e0（|0...0> 的实 statevector），24 个 nn.Linear(2N,2N,bias=False)
   的固定权重 = realify(gate matrix)（注意：nn.Linear 是 y=x@W.T，weight 要放 R 不是 R.T）。
3. 复现 QwenQPU 的 48-task 协议（同题同口径）。

### C. 写作
- paper_draft_outline.md 已有骨架（title/abstract/contributions/sections/figs）。
- 可以开始写 intro / abstract 的正文；缺口清单在该文件末尾。

## 4. 规矩
- 对比必须 apples-to-apples：6q 24-gate 用 3.8 µs vs 662 s。
- 任何 speedup 都要同时报 短板 / 架构 / scale limit。
- 不声称量子优势（这是经典 statevector）。
- 引 QwenQPU 用它们 reported 数字（514 predictions/gate × 46 ms）。
- 大数组用完 del（n=31/32 很吃内存）。

## 5. 速查数字
| 项目 | 数值 |
|---|---:|
| 6q 24-gate (circuit driver) | 3.8 µs (vs QwenQPU 662 s → 1.7e8×) |
| 6q 24-gate (per-gate loop) | 0.127 ms |
| n=20 96门 fused | 18 ms |
| n=30 | 8.6 GB, 0.25 s/门, ~69 GB/s |
| n=31 split float32 | 0.52 s/门 |
| MPS n=100 L=4 | 7 ms (χ=16) |
| Clifford n=5000 | 0.20 s (5000 门) |
| sparse n=40 | 8 ms (support 1.3e5) |
| nanoGPT d=128/512/1024 | 6/8/9 qubit, diff ~1e-9, 0.15/0.92/4.5 ms |
| Qwen3.5-4B hidden 2560 | capacity n<=10 |
