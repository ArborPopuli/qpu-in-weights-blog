# 撞车扫描：in-weights / 量子模拟 + LLM 相关（2026-12）

## 最相关（直接撞）

| 工作 | 时间 | 内容 | 重合度 |
|---|---|---|---|
| QwenQPU (xi-zhao, GitHub) | 2026-11 | 6-qubit statevector 编进 Qwen3.5-4B 的 4 层固定权重；48 tasks | 直接前作 |
| arXiv 2612.04520 "Compiling Deterministic and Continuous Programs into Pretrained Transformer Weights" (Marosi) | 2026-12-01 | MoE cold-experts 做 dormant 参数库；含 **continuous quantum simulation**、in-weight backprop、cellular automata、3D raycasting、game engine | 最像：in-weight 量子模拟 |
| arXiv 2611.26450 "A CPU Inside an LLM: Zero-Gradient Compilation of Exact Circuits into Pretrained Weights" (Sah) | 2026-11-18 | zero-gradient 把 exact circuits（多位算术、Boolean、Majority、Parity）编进 Qwen3.5-4B / Granite 4.2 3B / Gemma 4 E4B；<0.06% active weights；100% | 同路线（未提 quantum） |
| arXiv 2611.11537 "Weight-Space Programming of Variational Quantum Circuits" | 2026-11-08 | LLM 直接写 VQA 电路参数（不要 optimizer） | LLM→量子参数，相邻 |
| arXiv 2410.06629 "Application of LLMs to quantum state simulation" | 2025 | 用 LLM 学 1/2-qubit 量子态模拟 | 相关（learned, 不在权重） |
| GroverGPT (2501.00135) | 2025 | 8B LLM for Grover search | 相关 |
| 1912.11052 "Probabilistic Simulation of Quantum Circuits with the Transformer" | 2019 | transformer 概率模拟到 60 qubits | 相关但不同 |
| 2611.17246 "Programming Quantum Circuit Parameters with LLMs" | 2026-11 | frozen LLM 生成电路参数 | 相邻 |

## 结论
- "把精确程序编译进预训练权重" 在 2026-11~12 已经是一个方向（多篇互引）。
- "in-weight 量子模拟" 至少被 2612.04520 提到（continuous quantum simulation）。
- QwenQPU 是直接的 6-qubit 前作。
- 我们能占的新空间：更快/更大/更通用的 in-weights QPU（v3）、30 qubit、噪/测量/量子算法。
- 另：'自然语言接口'不是优势 → 对手是 LLM+Qiskit 工具。
