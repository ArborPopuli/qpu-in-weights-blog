# Read digest -- primary sources (2026-12-20)

## 1. Kimi Linear / KDA (arXiv 2510.26692)
- KDA = Kimi Delta Attention = Gated DeltaNet + finer-grained gating
- hybrid with MLA; 75% less KV cache; 6x decode at 1M ctx
- diagonal-plus-low-rank (DPLR) transition matrices, chunkwise algorithm
- -> linear-attention recurrent state; the state is a fixed-size matrix.

## 2. DeepSeek MLA (arXiv 2405.04434) + DSA (2512.02556)
- MLA: low-rank joint KV compression to latent d_c=512 + 64-dim decoupled RoPE
- KV cache -93.3%, throughput 5.76x (DeepSeek-V2)
- DSA: lightning indexer (tiny scorer) -> top-k (k=2048) token selection; O(L^2)->O(Lk)

## 3. MiniMax Lighting Attention (arXiv 2506.13585)
- hybrid: lightning attention (linear) + full attention layers; 1M ctx
- M2 back to full attention + per-layer QK-Norm; M3 sparse

## 4. Looped transformers (arXiv 2611.35712, 2608.09444)
- repeat shared block T times; per-token adaptive depth (exit early on easy tokens)
- depth-adaptive inference needs "continuous depth batching" (batches form between loop steps)
- gain: deeper compute without more params; flexible inference depth

## 5. Others
- Qwen3.5: 3x Gated DeltaNet + 1x full per 4 layers (config already checked)
- MoE (DeepSeekMoE, 384 experts top-k), MoBA (Kimi, block-sparse), Mooncake KV cache serving
- Asymmetric encoder-decoder: cross-attention (rectangular)

## What each could mean for a quantum simulator
- MLA low-rank latent   -> reduced state (rank r < 2^n)
- KDA / Gated DeltaNet   -> recurrent state = MPS / tensor net ; n >> 30
- DSA / MoBA / lightning -> sparse amplitude support
- loop transformer         -> depth as a runtime choice (T loops)
- MoE routing             -> conditional gate execution
- asymmetric enc-dec      -> two-register state + cross-attention
