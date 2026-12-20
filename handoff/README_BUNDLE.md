# QPU-v4 bundle — 交接包 / Mac scaling

## 这是什么
“量子计算机 in transformer 权重”这条线的全部产物：引擎、验证、算法、nanoGPT 集成、论文 outline。

## 主要文件
- qpu_v4_engine.py — 主引擎 v0.2（numba）：statevector、universal gates、measure/reset/shots、noise、JSON ISA
- qpu_v4_circuit_driver.py — circuit-level numba driver（24 门一次调用，~40×）
- qpu_v4_split32.py — n=31 的 split float32 kernel（Re/Im 各 8.6GB）
- mps_sim.py — MPS（n=100，L=4）
- clifford_stab.py — vectorized Clifford tableau（n=5000）
- sparse_sim.py — sparse statevector（n=40）
- bench_mac_scale.py — Mac scaling bench 脚本
- smoke_test.py — 快速自检
- nanogpt_qpu_gates.npz / nanogpt_qpu_ref.npy — nanoGPT in-weights 的 6q 门矩阵 + 参考态
- 文档：qpu_v4_AB_complete.md, qpu_v4_ten_milestones.md, qpu_v4_isa_spec.md,
  qpu_v4_kernel_update_speedup.md, qpu_representation_speedups.md,
  qpu_representations_beyond30.md, qpu_round_faster_bigger_complete.md,
  nanogpt_qpu_integration.md, nanogpt_qpu_scaling.md, comparison_with_qwenqpu.md,
  paper_draft_outline.md, ...
- 其他：qpu_v3.py, qpu_v2_prototype.py, 各种 note/md

## Mac Quickstart
```
unzip qpu_v4_bundle.zip && cd qpu_v4_bundle
pip install numpy numba          # torch 只在做 nanoGPT 时用
python smoke_test.py             # 几秒
python bench_mac_scale.py        # n=16..30
python bench_mac_scale.py 32     # 想试到 n=32（34.4GB）
python qpu_v4_split32.py         # n=31 的 split float32 版（2 x 8.6GB）
```

## Mac 64GB scaling 预期
| n | state | time/gate |
|---:|---:|---:|
| 30 | 8.6 GB | 0.25 s |
| 31 | 17.2 GB | ~0.5 s (split32 ok) |
| 32 | 34.4 GB | ~1 s |
| 33 | 68.7 GB | 不够 |

- 实测吞吐 ~69 GB/s（带宽顶）
- MPS: n=100 (L=4) 7 ms; Clifford n=5000 0.2 s; sparse n=40 8 ms

## Key numbers (vs QwenQPU)
- 6q 24-gate: 3.8 µs (circuit driver) vs 662 s → 1.7×10^8×
- n=20 96 门: 18 ms (fused)
- in-weights: nanoGPT d=128/512/1024 → 6/8/9 qubit, diff ~1e-9

## 注意
- 纯 CPU, numpy + numba
- n≥31 用 qpu_v4_split32（或 64GB RAM）
