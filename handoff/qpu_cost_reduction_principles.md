# 把「量子计算机 Transformer」的模拟开销压低：原理清单（QPU-v2 → v3）

日期：2026-12-20（task 24 续）

## 现状（QPU-v2 原型）

- 每门 = 一次 dense `D×D` 矩阵乘，D=2^(n+1) → **4^(n+1) 次乘法**
- state = 2^(n+1) 个 float
- gate-bank 权重 = G·4^(n+1)：n=6 3.15 MB，n=8 83.9 MB，n=10 2.0 GB
- 实测：n=8 24 门 1 ms；n=10 2GB 权重

## 0. 先分清：哪部分是指数、哪部分是常数

- **2^n 的状态向量是 statevector 的本质代价**（绕不掉；要绕只能换表示，见 §5）
- 但**每步的常数可以砍 2–3 个数量级**。

## 1. 结构化门（最大头，已测）

单比特门 = 2×2 block 作用在配对上；CNOT = 索引 bit 置换。
⇒ 代价 4^(n+1) → ~2^(n+1)·c。

| n | dense FLOPs | struct FLOPs | 实测加速 |
|---:|---:|---:|---:|
| 8 | 65,536 | 256 | ~0×（einsum 开销占主导） |
| 10 | 1,048,576 | 1,024 | **14×** |
| 12 | 16,777,216 | 4,096 | **69×** |

门库权重也从 G·4^(n+1)（n=8 → 84 MB）→ 几个 2×2 + CNOT 规则（**KB 级**）。

## 2. Gate fusion / 电路编译

- 相邻同 qubit 的单比特门合并成一个 2×2；测 n=6、G=24 随机电路：**平均 24 → 17 门（−29%）**。
- 还可做 inverse 抵消、跨越 CNOT 的 commute 简化。

## 3. Clifford 部分 → stabilizer tableau

- H, X, CNOT 是 Clifford → Gottesman–Knill O(n²)/门（几乎免费）；只有 T 需要 statevector。
- QwenQPU 的 48 题里 12 题是 Clifford controls。
- 低 T-count 还可以用 stabilizer-rank 分解。

## 4. 稀疏支持集

- 从 |0…0⟩ 起步，深度 d 后 support ≤ 2^d；小的时候用 dict/sparse，满了再换 dense。

## 5. 精度 / 内存带宽

- statevector 是带宽瓶颈：n=30 时 state 8.6 GB；理论上读+写 17 GB @ ~50GB/s ≈ 0.3 s，
  我们实测 2.66 s/门 → **还有 ~8× 的 in-place / 避免拷贝的空间**。
- complex64（已用）比 complex128 省一半；bf16/complex32 若误差可接受的化再省一半。
- einsum 产生拷贝 → 用 in-place block 运算。

## 6. 读出

- `p = |ψ|²` 算一次（O(2^n)），别每次 event query 重算（QwenQPU 是逐 query 做的）。

## 7. 去掉语言模型外壳（QwenQPU-specific）

- 算术只需要那 4 个 QPU 层；32 层 LM + 230k 词表 softmax 才是 514 predictions/门的来源。
- v2 已经是"只剩 QPU"：1 次 matvec / 门（vs 514 次预测）。
- 还能再问：4 层能不能压成 1 层？

## 8. 其它

- batch 多条电路 / GPU / SIMD
- 缓存相同前缀
- MPS/tensor network（低纠缠）：O(nχ²)；Clifford+T 分解
- 只需 sample 时用振幅采样

## 组合后的量级（n=12、24 门）

- dense: 24 × 4.5 ms ≈ 108 ms
- structured: 24 × 0.065 ms ≈ **1.6 ms**
- 再加 gate fusion（×0.7）≈ **1.1 ms**
- 门库权重：45 GB → KB 级
