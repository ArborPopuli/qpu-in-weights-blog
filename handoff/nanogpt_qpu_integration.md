# nanoGPT + QPU：in-weights 最小实例（task 24）

## 下载
- huggingface.co → DNS NameResolutionError（离线）
- hf-mirror.com → 同样 DNS 失败
- HF 缓存: CacheNotFound
→ 按用户指示：自建 nanoGPT

## nanoGPT（PyTorch, 自建）
- vocab 64, block 32, n_layer 2, n_head 2, n_embd **128** (=2^(6+1) → 6 qubit)
- 0.42M 参数；forward 正常 (1,8,64)；贪心采样 OK

## 集成
- n=6 → N=64 complex → D=128 real = n_embd
- 24 个随机 gate (H/X/T/CNOT) → 64×64 复矩阵 → realify [[Re,-Im],[Im,Re]] → 128×128
- 24 个 nn.Linear(128,128,bias=False) 固定权重
- 入口: nanoGPT wte 第 0 行 = e0 (state |0...0>)
- 结果: max|diff| vs engine = **4.5e-9**（先修了转置 bug: nn.Linear y=x@W.T ⇒ W=R）
- 时间: 24 层 torch forward **0.15 ms** （engine 0.127 ms；QwenQPU 662 s）
- 24 QPU 层 dense 参数 0.39M（nanoGPT 自身 0.42M）

## 注意
- nanoGPT 是 random-init，语言能力无意义 → 只是 in-weights 形态的 proof
- d=128 → n≤6 by capacity law (2^(n+1) ≤ d)
- 下一步可选：把 QPU 层做成稀疏（每门只 ~256 非零而非 16k）
