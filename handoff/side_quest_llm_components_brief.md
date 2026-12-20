# Side quest brief: LLM architecture components as a quantum-simulator substrate

## Why (user's framing, 2026-12-20)
Model labs each made different *nuances* on top of the same transformer.
Big concepts (MoE, attention) are the section; inside, we diverge into the
alternatives each lab invented. Put them ALL in one paper section.
Question per component: what quantum-simulator capability does it unlock that a plain
dense statevector + matmul cannot? (efficiency OR whole-architecture)

## The big-concept / small-variant tree (checked, 2026-12)

### 1. Attention (the state-carrying component)
- DeepSeek: **MLA** (multi-head latent attention) + **DSA** (sparse, lightning indexer + top-k)
- Kimi: **Kimi Linear** = **KDA** (Kimi Delta Attention) = Gated DeltaNet + finer-grained gating,
        hybrid with MLA; 75% less KV cache, 6x decode at 1M ctx (arXiv 2510.26692)
- MiniMax: **Lightning Attention** (linear attention), hybrid w/ full attention (M1);
        M2 swung back to full attention + per-layer QK-Norm; M3 -> sparse
- Qwen3.5: 3x Gated DeltaNet + 1x full attention per 4 layers (uses our capacity law)
- Loop transformer: **weight-shared depth** (T loops) -> circuit depth is a runtime choice
- Asymmetric encoder-decoder: two different state spaces + **cross-attention** (rectangular)
### 2. Mixture / routing
- **MoE** (384 experts top-k in Kimi K2; MiniMax hybrid MoE)
- **MoBA** (Mixture-of-Block-Attention, Kimi)
- DSA lightning indexer (a learned *selector*)
### 3. Memory / cache
- KV cache, **Mooncake** KV-cache serving arch (Kimi), KV quantisation
## 4. Recurrence
- linear-attention recurrent state (DeltaNet/KDA/GLA) -> fixed-size state, not 2^n

## Candidate mapping to quantum-simulator capability
| Component | Quantum analogue | Hypothesis |
|---|---|---|
| MLA low-rank latent | truncated/compressed quantum state (rank-r density) | r < 2^n = truncation |
| KDA/DeltaNet recurrence | MPS/recurrent state; delta rule = contraction | only route to n >> 30 |
| DSA / MoBA / Lightning sparse | sparse amplitude support | we already have sparse n=64 |
| loop transformer | circuit depth = runtime choice (T loops) | "多算几步" axis |
| MoE routing | conditional gate execution | skip idle gates |
| asymmetric enc-dec | two-register state + cross-attn = entangle | |

## What to measure (must be a number or an honest no)
- for each: capability unlocked? cost model? measured µs/state?
