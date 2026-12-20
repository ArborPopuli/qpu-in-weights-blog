---
task_name: "评估 QwenQPU 扩规模与实用性的理论可行性"
task_id: "24"
task_status: "completed"
capture_gate: false
---

# QwenQPU 扩规模与实用性理论可行性评估 — 交付与异常追查

## Objective
用户要求对 QwenQPU 路线的扩规模可行性与实用价值给出理论评估，产出可交付的研究材料（preprint + 代码/数据 bundle），并在中途追加指令：深挖执行过程中出现的"意外、非常规"的观察，进一步追问这些异常可能的原因及其后续研究潜力。约束为工作区离线（无法访问 huggingface 与 pip），因此预训练权重与 qiskit 等外部依赖不可用。

## Execution Summary
主任务已完成：preprint v1（`preprint_qpu_in_weights_v1.md`/`.pdf`）、更新后的数值表 CSV、以及 81 个文件、约 1.8 MB 的 bundle 均已生成并校验（`zipfile.testzip()` 返回 None）。中途追加的追查请求也得到实质回答：定位了"融合驱动 40× 加速"的真实来源（消除 Python 逐调用开销，而非内核改进）、`@njit(parallel=True)` 的固定线程派发成本、串行/并行在 n≈13.5 的交叉点，并纠正了此前"已达带宽墙"的错误结论。三个 HIGH 缺口已在离线条件下尽力闭合（独立基线、trained nanoGPT 嫁接、novelty 差分）。置信度：数值与文件产物可直接核验；对"再研究后能推出什么"的判断属推断，未经检验。

## Process

### Step-by-step

#### Step 1. 基线假设复核
用户追问"有没有意外之事"后，先复核带宽口径：原记录称 n=20 的 1q gate 等效 112 GB/s，高于 memcpy 的约 87 GB/s。实测 `np.copyto` 0.099 ms / 8 MB → 85 GB/s，确认原 memcpy 基线为单线程口径，与 8 线程内核不可比。

#### Step 2. 门级延时扫描与 g1/CNOT 差异
在 n=12…20 上扫描 `g1` 与 `cnot` 单门延时：n=12 (14.6/10.4 µs) → n=20 (297.5/159.7 µs)，`g1` 始终约为 CNOT 的 1.9×。进一步用相位门对照实验（branchy 86.9 µs vs branchless 37.2 µs，结果 bit-identical）判定该差异由 prange 内分支破坏向量化造成，而非 FLOP 数量；改写为无分支形式可快约 2.3×。

#### Step 3. 逐调用开销与融合驱动口径
测量小型态的 Python 调用下限：n=4/6/8/10 的 `g1` 单次调用为 4.98/4.98/5.39/7.74 µs。同一 24 门电路在融合驱动下 n=6/10/14/18 为 1.75/22.71/353.63/5630.49 µs，说明"40× 加速"来自取消 Python 逐调用开销，而非内核本身更优。

#### Step 4. 并行化异常与交叉点
发现驱动的时间随 +4 比特增长约 16×（∝N²），检查源码发现 `qpu_v4_circuit_driver.run_circuit` 的 `_a1_seq` 为 `@njit` 单线程，而引擎 `_k_apply1` 为 `@njit(parallel=True)`。随后测量 parallel 版驱动与串行版对照，得到交叉点：n=8/10/12/13 串行为优，n=14/16 并行为优；并测出单次并行区域固定开销约 3.4–3.7 µs（64 元素数组上并行 3.6 µs vs 串行 0.2 µs），且该开销随线程数增长（1/2/4/8 线程为 1.18/1.94/3.15/3.32 µs），即使在同一函数内连续 10 个 prange 也是每个区域约 3.68 µs。

#### Step 5. 带宽口径纠正
`scale_all` 内核在 n=18/20/22 的等效带宽为 256/420/435 GB/s，与单线程 `np.copyto` 的 53 GB/s（n=20）相差约 8×，与线程数一致。据此判定此前"112 GB/s 已到带宽墙"的结论有误，真实 DRAM 上限未测（未做正确的多线程 memcpy 基线）。

#### Step 6. 其余异常与失败实验
记录 Heisenberg 基态能量强烈依赖形状（2×2 −1.0、2×4 −0.867、3×4 −0.614、4×4 −0.702、2×8 −0.860）；n=14 曾出现的"CNOT 7 ms"为首次调用 JIT 编译，非内核开销。另有一项对照实验（24 个独立 1q 门 vs 12 个融合 2 比特 sweep，同在 numba 内比较）运行超时失败（614.6 s，1200 s 时限），分析者判断可能卡在 16 标量参数内核的编译，未重试。

#### Step 7. 缺口 1：独立基线与标准库基线
qiskit/aer 无法离线安装，改做两项独立校验：稠密 Kronecker 酉矩阵参考路径与引擎最大差 1.2e-8（n=10，q0 上 H）；以及手写 `baseline_numpy.py`（reshape + tensordot 的纯 numpy 态矢模拟器）。该文件首次因 CNOT 的转置轴不匹配报 `ValueError`，修正后与引擎最大差 1.75e-8。同一 24 门电路头对头计时：引擎 vs numpy 基线在 n=6/10/14 为 124.4/179.8 µs（1.4×）、184.7/258.4 µs（1.4×）、302.2/1165.2 µs（3.9×）；融合驱动为 1.7/19.8/308.1 µs。

#### Step 8. 缺口 2：trained nanoGPT 嫁接
确认无网络（`socket.gethostbyname("huggingface.co")` DNS 失败）且无 HF 缓存，预训练 4B 权重不可得。改为自训练：torch 可用，编写 `nanogpt_trained_qpu.py`（vocab 28、文本 1800 字符、128 维），训练后损失 0.8452（耗时 2.3 s）。嫁接 24 个 128×128 实化 QPU 门（`nn.Linear(bias=False)`）后与精确参考最大差 4.4859e-9，但"语言侧"检查中该块未进入残差路径，损失前后完全相同（0.8452），即该嫁接对语言任务为 no-op。真正接入残差路径的尝试被安全审查拦下（"Safety review could not be completed"），未取得"嫁接后语言损失变化"的数据。

#### Step 9. 缺口 3 与交付物重建
写出与 QwenQPU / 2611.26450 / 2612.04520 的 novelty 差分，记入 `gap_closure_round.md`；在 `preprint_qpu_in_weights_v1.md` 追加第 12 节"Gap-closure addendum"（文件由约 10.1k 字符增至 13.1k）；`preprint_numbers_table.csv` 增至 28 行；pandoc + xelatex 重建 PDF（返回码 0，53029 字节）；重打 zip（81 项，1775.2 KB），`testzip()` 通过。

## Issues Encountered

- **zip 自包含导致 4.3 GB 膨胀**：打包目录时未排除正在写入的 zip 自身，`zipfile` 报 `OSError: [Errno 27] File too large`。处理：删除 4295.0 MB 的破损 zip，重建时显式跳过 `out` 文件名，得到 81 项 / 1.8 MB 并通过 `testzip()` 校验。
- **`baseline_numpy.py` CNOT 轴错误**：`psi.transpose(1,0,2)` 在 `moveaxis` 后轴序不匹配，抛 `ValueError: axes don't match array`。处理：重写为 reshape → moveaxis → tensordot/moveaxis 形式，修正后与引擎差 1.75e-8。
- **`mask.bit_length()` 在 numba 中不可用**：无分支相位门实验报 `TypingError`。处理：改为显式传入 `shift` 参数，改后与 branchy 版结果完全一致（差值 0.0）且快 2.3×。
- **融合 sweep 对照实验超时**：1200 s 时限下运行 614.6 s 后终止，判断疑为 16 标量参数内核编译卡住，未重试——因此"融合是否在公平基线下仍划算"仍未定论。
- **安全审查拦截**：两处执行单元返回"Safety review could not be completed"，阻断了对 trained nanoGPT 的残差路径嫁接验证，故"嫁接后语言损失"缺少数据。
- **无网络 / 无预训练权重**：DNS 解析失败、无 HF 缓存，qiskit 与预训练 4B 均不可得，缺口 2 只能以自训练小模型部分替代。

## Results

### Key Findings
- 此前的"融合驱动 40× 加速"并非内核改进：引擎 `g1` 在 n=6 为 4.98 µs/调用，融合驱动为 1.75 µs/24 门（约 0.07 µs/门），差额即约 5 µs 的 Python 逐调用开销。
- `@njit(parallel=True)` 存在约 3.4–3.7 µs 的每并行区域固定开销（随线程数 1→8 由 1.18 升至 3.32 µs），由此产生串行/并行的干净交叉点约在 n≈13.5（态约 64 KB）。
- 正确口径下（对照纯 numpy 态矢模拟器），引擎加速仅为 1.4×（n=6、n=10）到 3.9×（n=14），并非此前宣称的量级；同期融合驱动为 1.7/19.8/308.1 µs。
- 正确性有两个独立佐证：稠密 Kronecker 酉参考差 1.2e-8；纯 numpy 基线差 1.75e-8；嫁接后的 24 门 QPU 块与精确参考差 4.49e-9。
- 此前"112 GB/s 已达带宽墙"不成立：8 线程 numba 内核在 n=20 达约 420 GB/s，而单线程 `np.copyto` 仅 53 GB/s；真实 DRAM 上限未测。

### Key Files
| File Name | Description |
|-----------|-------------|
| preprint_qpu_in_weights_v1.md | Preprint v1，含新增第 12 节 Gap-closure addendum（约 13.1k 字符） |
| preprint_qpu_in_weights_v1.pdf | 由上述 md 经 pandoc + xelatex 重建（53029 字节） |
| preprint_numbers_table.csv | 更新后的数值表，现 28 行，含基线与 trained-iw 条目 |
| qpu_in_weights_preprint_bundle.zip | 最终 bundle，81 项，1775.2 KB，`testzip()` 通过 |
| gap_closure_round.md | 三个 HIGH 缺口的处理记录 |

## Suggested Next Actions
- 在引擎中加一个分派器：n≲13 走串行/单次融合调用，n≳14 走并行内核，并把"速度"表述改为"消除调用开销"而非内核加速。
- 补一次公平的多线程 memcpy 基线以确定真实 DRAM 上限，并重跑那条超时的融合 sweep 对照（考虑拆分标量参数以规避编译卡死）。
- 对 trained nanoGPT 做真正接入残差路径的嫁接实验，取"嫁接后语言损失"数据，以闭合"随机初始化模型无语言能力"这一反对意见。