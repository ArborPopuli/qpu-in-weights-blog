# QPU-v3 → v4：继续优化 & 让它「有用」的路线

日期：2026-12-20（task 24 续）

## 现状
- QPU-v3 = numba in-place kernel + gate fusion
- n=6 / 24 门：0.17 ms；n=20 / 96 门：21–43 ms；n=30 / 22 门：12 s
- 同口径比 QwenQPU 快 ~10^6×（6 qubit, 24 门: 662 s → 0.17 ms）

## 1. 还剩下的 engine gap（约 1 天）
- numba kernel 的 (i & mask)==0 扫全数组 → 只遍历零位索引 → ~2×
- 稀疏路径：support 常稀疏（n=6: 8/64，n=10: 256/1024）→ 小 support 走 dict
- Clifford 路径：无 T 时用 stabilizer（已验）→ n=500 也 127 µs/门
- batching 2.5×、prefix cache（一次模拟多次 query）
- （可选）MPS / Clifford+T
- 预期 v4：v3 再 2–3×，最大 n 仍 ~30（云）/ 31–32（Mac）

## 2. 能力缺口（「有用」的前提）
v3 现在只有 H/X/T/CNOT + 末端读概率。要能用还差：
- 任意单比特连续旋转门（角度）
- shots 采样 / 中段测量 / 噪声
- 接口：自然语言 → 电路 → 概率 → 答案

## 3. 「有用」的 use case（重点，按推荐排序）
1. 自验证的量子推理：模型给答案 → 权重内 QPU 验 → 测准确率
   Go/NoGo：如果「调 Python/Qiskit」一样好，in-weights 无独特价值。
2. 无工具量子概率问答：把 v2 block 塞进 300M 模型，回答概率题
3. 量子算法设计 loop：模型提电路 → QPU 评 → 迭代
4. 数据生成器：exact statevector 造 curriculum 数据

## 4. 「有用」验收标准
- 任务：1000 条 random circuit (n=4..16)
- 对照：① 纯 LLM ② LLM + Python/qiskit ③ LLM + 权重内 QPU
- 赢：③ accuracy 追平 ② 且 latency 更低 / 无工具
- 不满足 → 停

## 建议第一步
- v4 的 kernel 优化 + 100 题 QA 评测集（exact statevector 生成 label）
