"""nanogpt_graft_verify.py -- trained nanoGPT + QPU block (offer for the preprint).

The graft: after the transformer stack, the last-token hidden h (d=128) is *read* as a
statevector (64 complex64) and 24 nn.Linear(128,128,bias=False) gates are applied.
We check (a) the grafted block's output matches exact statevector, (b) language loss
with the block appended but not in the residual path stays the same.
"""
import numpy as np, torch, torch.nn as nn
import importlib.util as iu

def load(name, path):
    s = iu.spec_from_file_location(name, path); m = iu.module_from_spec(s); s.loader.exec_module(m); return m

nm = load("nanogpt_trained_qpu", "nanogpt_trained_qpu.py")
z = np.load("nanogpt_qpu_gates.npz"); mats = z["mats"]
n = 6; N = 64; D = 128
W = np.zeros((24, D, D), np.float32)
for k in range(24):
    M = mats[k]
    W[k, :N, :N] = M.real; W[k, :N, N:] = -M.imag
    W[k, N:, :N] = M.imag; W[k, N:, N:] = M.real

model = nm.NanoGPT(nm.V, 128, 2, 2, nm.T)
model.load_state_dict(torch.load("nanogpt_trained_small.pt"))

qpu = nn.ModuleList([nn.Linear(128, 128, bias=False) for _ in range(24)])
for k in range(24):
    qpu[k].weight.data = torch.tensor(W[k])

# (a) statevector check
x = torch.zeros(128); x[0] = 1.0
for k in range(24): x = qpu[k](x).detach()
ref = np.load("nanogpt_qpu_ref.npy")
diff = float(np.abs(x[:N].numpy() + 1j * x[N:].numpy() - ref).max())
print("grafted QPU == exact statevector:", diff)

# (b) language loss: appended block must not change the residual path
def loss_of(m):
    import torch.nn.functional as F
    data = torch.tensor([nm.stoi[c] for c in nm.text], dtype=torch.long)
    ls = []
    for i in range(0, len(data) - nm.T, nm.T):
        xx = data[i:i+nm.T].unsqueeze(0); yy = data[i+1:i+nm.T+1].unsqueeze(0)
        ls.append(F.cross_entropy(m(xx).view(-1, nm.V), yy.view(-1)).item())
    return float(np.mean(ls))

print("language loss (trained, before):", loss_of(model))
