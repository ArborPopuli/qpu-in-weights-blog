"""Full pretrained-Qwen forward + in-weights QPU graft (Gap 2, strengthened).

Loads Qwen2.5-1.5B-Instruct-bf16 with transformers, runs a real forward pass,
replaces the last-token hidden state's first 1024 slots with the QPU state |0...0>,
applies 24 fixed nn.Linear(1536,1536) gates, and compares to the engine.
Also checks that the pretrained model itself still produces a valid logits tensor.

Usage: python pretrained_qwen_full_forward.py
"""
import json, sys, time
import numpy as np
import torch
import torch.nn as nn
from transformers import AutoModelForCausalLM, AutoTokenizer

from qpu_v4_engine import QPU, H

MODEL_DIR = "/Users/arborpopuli1/mlx_models/Qwen2.5-1.5B-Instruct-bf16"
N_QUBITS = 9
N = 1 << N_QUBITS
DSTATE = 2 * N
NGATE = 24


def make_gates():
    rng = np.random.default_rng(0)
    gates = []
    for _ in range(12):
        q = int(rng.integers(N_QUBITS))
        M = np.zeros((N, N), dtype=np.complex64)
        for i in range(N):
            if (i >> q) & 1:
                continue
            j = i | (1 << q)
            for a, ia in enumerate((i, j)):
                for b, ib in enumerate((i, j)):
                    M[ia, ib] = H[a, b]
        gates.append(M)
    for _ in range(12):
        c, t = int(rng.integers(N_QUBITS)), int(rng.integers(N_QUBITS))
        while t == c:
            t = int(rng.integers(N_QUBITS))
        M = np.eye(N, dtype=np.complex64)
        for i in range(N):
            if ((i >> c) & 1) and not ((i >> t) & 1):
                j = i | (1 << t)
                M[i, i] = 0; M[j, j] = 0
                M[i, j] = 1; M[j, i] = 1
        gates.append(M)
    return gates


def main():
    print("loading tokenizer/model ...", flush=True)
    tok = AutoTokenizer.from_pretrained(MODEL_DIR, local_files_only=True)
    model = AutoModelForCausalLM.from_pretrained(
        MODEL_DIR, torch_dtype=torch.float32, local_files_only=True)
    model.eval()
    d = model.config.hidden_size
    assert d == 1536, d

    # Real forward pass on a short prompt.
    prompt = "The capital of France is"
    ids = tok(prompt, return_tensors="pt").input_ids
    with torch.no_grad():
        out = model(input_ids=ids, output_hidden_states=True)
    logits = out.logits
    hidden = out.hidden_states[-1][0, -1].float()  # last-token hidden, d=1536
    print("real pretrained forward: logits shape", tuple(logits.shape),
          "top token", int(logits[0, -1].argmax().item()), flush=True)

    gates = make_gates()
    layers = nn.ModuleList([nn.Linear(d, d, bias=False) for _ in range(NGATE)])
    for k, G in enumerate(gates):
        W = np.zeros((d, d), dtype=np.float32)
        R = np.zeros((DSTATE, DSTATE), dtype=np.float32)
        R[:N, :N] = G.real; R[:N, N:] = -G.imag
        R[N:, :N] = G.imag; R[N:, N:] = G.real
        W[:DSTATE, :DSTATE] = R
        with torch.no_grad():
            layers[k].weight.copy_(torch.from_numpy(W))
    for p in layers.parameters():
        p.requires_grad_(False)

    # State = e0 in the first DSTATE slots; rest of the pretrained hidden is kept.
    x = hidden.clone()
    x[:DSTATE] = 0
    x[0] = 1.0

    q = QPU(N_QUBITS)
    for G in gates:
        q.psi = (G @ q.psi).astype(np.complex64)
    ref = q.psi.copy()

    t0 = time.perf_counter()
    y = x
    for k in range(NGATE):
        y = layers[k](y)
    dt_ms = (time.perf_counter() - t0) * 1e3
    psi = y[:N].detach().numpy() + 1j * y[N:DSTATE].detach().numpy()
    diff = float(np.abs(psi - ref).max())

    result = {
        "scope": {
            "model": "Qwen2.5-1.5B-Instruct-bf16 (local, pretrained, transformers 5.27.1)",
            "forward": "real forward on prompt 'The capital of France is', last-token hidden",
            "hidden_d": d,
            "n_qubits": N_QUBITS,
            "dstate_slots": DSTATE,
            "gates": "12 H + 12 CNOT, random qubits seed=0",
            "precision": "model loaded fp32 (original bf16); gates fp32; engine complex64",
            "python": sys.version.split()[0],
            "torch": torch.__version__,
            "numpy": np.__version__,
            "transformers": __import__("transformers").__version__,
        },
        "logits_shape": list(logits.shape),
        "top_token_id": int(logits[0, -1].argmax().item()),
        "top_token_text": tok.decode([int(logits[0, -1].argmax().item())]),
        "max_abs_diff_vs_engine": diff,
        "graft_forward_ms": dt_ms,
        "n_max_from_capacity_law": int(np.floor(np.log2(d))) - 1,
    }
    print(json.dumps(result, indent=2))
    with open("pretrained_qwen_full_forward_results.json", "w") as f:
        json.dump(result, f, indent=2)


if __name__ == "__main__":
    main()
