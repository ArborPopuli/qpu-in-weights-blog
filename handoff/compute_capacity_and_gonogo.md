# 算力实测 + 我们能走多远 + Go/NoGo 更新

日期：2026-12-20（task 24 续）

## 1. 实测：共享云电脑的 statevector 能到多少 qubit

云电脑：8 核 CPU，~55 GB 可用内存（实测），无 GPU。
（状态向量 numpy complex64；单比特门 reshape+einsum 计时）

| n | state 大小 | 1 个单比特门 |
|---:|---:|---:|
| 20 | 0.01 GB | 0.001 s |
| 22 | 0.03 GB | 0.004 s |
| 24 | 0.13 GB | 0.042 s |
| 26 | 0.54 GB | 0.156 s |
| 28 | 2.15 GB | 0.746 s |
| 30 | 8.59 GB | 2.66 s |
| 31 | 17.2 GB | **MemoryError** |

→ **实测上限 n=30**（complex64，8.6 GB）；24 门约 1 分钟。
（complex128 上限约 n=29；complex64 是 30。n=31 分配 16 GiB 直接失败。）

## 2. v2 dense gate-bank 实测

| n | 权重 | 24 门随机线路 | 对精确态矢误差 |
|---:|---:|---:|---:|
| 6 | 3.1 MB | 0.001 s | 2.2e-7 |
| 8 | 83.9 MB | 0.001 s | 1.2e-7 |
| 10 | 2.0 GB | (按内存可行) | — |
| 11 | 9.6 GB | 可行（55GB 内） | — |
| 12 | 45.1 GB | 不行 | — |

structured 版（只存 2×2 + permutation，不存 dense U）→ 只需 state，等于 §1 的 30 qubit。

## 3. 对比 QwenQPU（原版，A100 80GB）

| | 我们共享云（CPU） | MacBook 64GB | QwenQPU on A100 |
|---|---:|---:|---:|
| 内存 | ~55 GB 可用 | 64 GB 统一 | 80 GB，峰值 38.4 GB |
| QwenQPU v1 6-qubit | 不行（无 GPU；CPU 跑 9B 模型太慢） | 装得下 36.7GB FP32，但慢 | 6 qubit，520 s/任务 |
| v2 dense | n≤11 | n≤11（n=12 45GB 边缘） | — |
| 经典 statevector | n=30（实测） | n≈30–31 | — |

**一句话**：我们的“算力”不差，只是不对口——没有 GPU，跑不了 9B 的前向。
把 QPU 当普通 statevector 算，55GB 内存能到 n=30，比 QwenQPU 的 6 qubit 大得多（但不是 in-weights）。

## 4. 64GB 统一内存 MacBook 上能做到多大

假设 ~50 GB 可用：
- 经典 statevector：n=30 舒适（8.6GB complex64），n=31 34.4GB 边缘，n=32 不行
- v2 dense gate-bank：n≤11（9.6GB），n=12 45.1GB 边缘
- v2 structured：同 statevector → n≈30–31
- **QwenQPU 原版**：FP32 36.7GB 装得下（作者报峰值 38.4GB）；但 CPU/MPS 比 A100 慢得多。
  A100 上 48 题 benchmark ≈ 7h → Mac 上可能天级；先跑单题 example（A100 上 161s / 231s）。

Mac 上可做实验：
1. 复现 QwenQPU 单题（H3–T3–H3、GHZ）
2. 跑 v2 n=4..11 的正确性 + 权重/时间记录
3. 经典 statevector n≤30：随机线路采样、QAOA MaxCut（n≤20）、TFIM 等
4. v2 上跑小算法：Grover 3–4q、QEC 5/7q、H2 4q、QAOA 6–10q
5. 拟合 v2 的 scaling（n=6→11）对照我们的外推表

## 5. Go/NoGo 更新（用实测数字）

| 门 | 判决 | 依据 |
|---|---|---|
| G0 复现 QwenQPU v1（本云） | **NO-GO** | 无 GPU；9B FP32 36.7GB 可塞 RAM 但 CPU 前向太慢 |
| G0' 复现（Mac 64GB） | **条件 GO** | 36.7GB 装得下；先跑单题 |
| 6→8（v2 路线） | **GO** | n=8 84MB，24 门 1ms，误差 1e-7 |
| 6→8（QwenQPU v1 路线） | **NO-GO（本云）** | 需要 80GB A100 |
| 8→10（v2） | **GO（云上可做）** | n=10 2.0GB；n=11 9.6GB |
| 经典 statevector 到 30q | **GO** | 实测 n=30, 2.7s/门 |
| “实用 / 量子优势” | **NO-GO** | 不变（2^n 同源） |
| 小算法 demo（≤10q） | **GO** | 低成本，可对 Qiskit 验证 |
