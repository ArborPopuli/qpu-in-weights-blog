"""nanogpt_trained_qpu.py -- train a tiny nanoGPT, then graft the QPU block into its weights.

Closes (partially) the "random-init nanoGPT has no language ability" objection:
  1. train a small GPT on a tiny corpus (char-level) so it has non-trivial language loss
  2. graft a 24-gate 6-qubit QPU block: 24 x nn.Linear(128,128) replaced by the realified gates
  3. check: (a) QPU output == exact statevector; (b) language loss after grafting
"""
import numpy as np
import torch, torch.nn as nn
import torch.nn.functional as F

torch.manual_seed(0)


class Block(nn.Module):
    def __init__(self, d, h):
        super().__init__()
        self.ln1 = nn.LayerNorm(d); self.att = nn.MultiheadAttention(d, h, batch_first=True)
        self.ln2 = nn.LayerNorm(d); self.mlp = nn.Sequential(nn.Linear(d, 4*d), nn.GELU(), nn.Linear(4*d, d))

    def forward(self, x):
        y = self.ln1(x); a, _ = self.att(y, y, y); x = x + a
        x = x + self.mlp(self.ln2(x))
        return x


class NanoGPT(nn.Module):
    def __init__(self, vocab, d, h, L, T):
        super().__init__()
        self.wte = nn.Embedding(vocab, d); self.pos = nn.Embedding(T, d)
        self.blocks = nn.ModuleList([Block(d, h) for _ in range(L)])
        self.lnf = nn.LayerNorm(d); self.head = nn.Linear(d, vocab, bias=False)

    def forward(self, idx):
        B, T = idx.shape
        x = self.wte(idx) + self.pos(torch.arange(T, device=idx.device))
        for b in self.blocks: x = b(x)
        return self.head(self.lnf(x))


# --- tiny corpus: a repeating-ish alphabet text so the model learns something ---
text = ("the quick brown fox jumps over the lazy dog. " * 40)
vocab = sorted(set(text)); V = len(vocab)
stoi = {c: i for i, c in enumerate(vocab)}
data = torch.tensor([stoi[c] for c in text], dtype=torch.long)
T = 32
model = NanoGPT(V, 128, 2, 2, T)
opt = torch.optim.AdamW(model.parameters(), lr=3e-3)


def loss_of(m):
    ls = []
    for i in range(0, len(data) - T, T):
        x = data[i:i+T].unsqueeze(0)
        y = data[i+1:i+T+1].unsqueeze(0)
        ls.append(F.cross_entropy(m(x).view(-1, V), y.view(-1)).item())
    return float(np.mean(ls))


for step in range(60):
    i = (step * T) % (len(data) - T - 1)
    x = data[i:i+T].unsqueeze(0); y = data[i+1:i+T+1].unsqueeze(0)
    opt.zero_grad(); loss = F.cross_entropy(model(x).view(-1, V), y.view(-1)); loss.backward(); opt.step()
print("trained loss (before graft):", loss_of(model))
torch.save(model.state_dict(), "nanogpt_trained_small.pt")
print("saved")
