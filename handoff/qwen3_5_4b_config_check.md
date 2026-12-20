# Qwen3.5-4B config 验证 (HF config.json, 2026-12-20)

source: https://huggingface.co/Qwen/Qwen3.5-4B/raw/main/config.json

- model_type: qwen3_5 / qwen3_5_text
- **hidden_size: 2560**
- **num_hidden_layers: 32**
- num_attention_heads: 16, head_dim: 256
- layer_types: 3× linear_attention + 1× full_attention (Gated DeltaNet)
- linear_num_key_heads 16 / key_head_dim 128
- linear_num_value_heads 32 / value_head_dim 128
- vocab_size 248320, max_position 262144, dtype bfloat16, tie_word_embeddings true

## Capacity consequences (我们的 capacity law 2^(n+1) <= d)
- activation-space (hidden 2560): **n <= 10**  (QwenQPU 用了 6 -> 还有 4 qubit 余量)
- Gated DeltaNet state = 32 × 128 × 128 = 524,288 floats
  -> 若拿它当 statevector: 2^(n+1) <= 524288 -> **n <= 18**
  (QwenQPU 只用了 6)
- 其他 Qwen3.5: 0.8B hidden 1024 -> n<=9; 2B 2048 -> n<=10; 9B 4096 -> n<=11
