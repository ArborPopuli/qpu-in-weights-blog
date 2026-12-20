# WSP 方向探索：从量子角度直接找最优 (task 32, 2026-12-20)

用户: 对 Weight-Space Programming (WSP) 感兴趣, 想「从量子角度直接找最优」。

## 我试了三种解读

### A) 参数叠加 (superposition over angles) —— 可做, 但 readout 不给 argmax
- 构造: |phi> = sum_k |k>|theta_k> , K=8 (3 参数 qubits + 1 state qubit).
  用 controlled-Ry 让每个 k 的 state qubit 转到 theta_k.
- 结果: per-k 条件概率 P(state=1|k) = sin^2(theta_k/2) == 精确的理论值 (K=8 全对).
  => 一个 statevector 同时承载全部 K 个角度的态。
- 代价: n = n_state + log2 K qubits。
- 问题: Born readout 只给概率分布, 不给 argmax。

### B) 量子搜索 (Grover) 找 argmax —— 遇到障碍 (honest)
- 试着对 k register 做 amplitude amplification: 1 次 oracle+diffusion 把 P(k=4) 从 0.125
  提到 0.394, 但 2 次后 0.352, 3 次后 0.073 —— 不按 Grover 的 sin^2((2t+1)theta) 走。
- 原因: |k> 与 state qubit 纠缠, oracle 的相位翻是作用在 |k>|theta_k> 上的 (纠缠态),
  不是干净的 |k>-oracle -> 标准 Grover 论证不成立。
- 而且: 即使做对, oracle 要先知道 "哪个 k 最优" (要 O(K) 计算), 在经典 statevector 里
  净加速不入账 (还是 2^n 墙)。

### C) "量子视角" = 精确 expectation 的 oracle —— 这个有
- 我们的 QPU 引擎 = 精确 <H> 评估器 (statevector, 误差 ~1e-7)。
- 2611.11537 (WSP of VQC) 的缺口: LLM 写角度后要外部评估器; 它 >30 权重就崩。
- 自然合作: LLM 给角度 -> 我们的 exact 引擎给 <H> -> 反馈。
- 精度已验证: E(theta)=cos theta via engine; finite-diff vs analytic (误差 ~1e-4 阈值)

## 结论
- "从量子角度直接找最优" 里, **参数叠加是可行的**(已实测), 但 **argmax 的量子加速在
  statevector 经典模拟下不成立** (entangled oracle + O(K) 准备)。
- 真正可站得住的是 C: 我们的引擎是 "WSP 的那个缺失 oracle"。
