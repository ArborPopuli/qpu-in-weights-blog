"""Small-scale pilot: "all-at-once" inspired heuristics for discrete mask search.

Task: a 2-layer MLP (60 -> 32 -> 2) trained on a synthetic binary classification task.
We then choose which 9 of 32 hidden units to keep (keep ratio 9/32 = 0.28 ~ 0.29).

Energy definitions:
  E0(mask) : cross-entropy on the test set with the mask applied, no re-training (cheap, ~4 ms)
  E(mask)  : test loss after 60 Adam steps on the kept sub-network (expensive, ~30-40 ms)

Heuristics compared (same E-evaluation budget where applicable):
  - magnitude baseline (no search)
  - greedy backward elimination using E0 (cheap)
  - random search
  - simulated annealing / Boltzmann distribution (uses E as energy)
  - sim. annealing using E0 (to show the "wrong metric" failure)
  - mean-field Bernoulli (REINFORCE)
  - CEM (cross-entropy method, distribution over masks)
  - oracle: best of 2000 random masks (reference ceiling)

Everything is self-contained and deterministic (fixed seeds).
"""

import json
import math
import time

import numpy as np
import torch
import torch.nn as nn
import torch.nn.functional as F

torch.set_num_threads(2)

# ----------------------------------------------------------------------------- data
D, H, K = 60, 32, 9


def make_task(d=60, n_train=2000, n_test=1000, seed=0):
    g = torch.Generator().manual_seed(seed)
    W = torch.randn(d, d, generator=g) / math.sqrt(d)
    X = torch.randn(n_train + n_test, d, generator=g)
    h = torch.tanh(X @ W)
    h = torch.cat([h, h ** 2], dim=1)
    y = (h @ torch.randn(h.shape[1], generator=g) > 0).long()
    return X[:n_train], y[:n_train], X[n_train:], y[n_train:]


Xtr, ytr, Xte, yte = make_task()

# ------------------------------------------------------------------- dense training
torch.manual_seed(0)
w1 = nn.Parameter(torch.randn(H, D) / math.sqrt(D))
b1 = nn.Parameter(torch.zeros(H))
w2 = nn.Parameter(torch.randn(2, H) / math.sqrt(H))
b2 = nn.Parameter(torch.zeros(2))
opt = torch.optim.Adam([w1, b1, w2, b2], lr=3e-3)
for _ in range(2000):
    opt.zero_grad()
    z = F.relu(Xtr @ w1.T + b1)
    F.cross_entropy(z @ w2.T + b2, ytr).backward()
    opt.step()

with torch.no_grad():
    lg = F.relu(Xte @ w1.T + b1) @ w2.T + b2
    print("dense: test loss %.4f acc %.4f" % (
        F.cross_entropy(lg, yte).item(), (lg.argmax(1) == yte).float().mean().item()))


# ----------------------------------------------------------------------- evaluators
def zero_shot(mask):
    with torch.no_grad():
        z = F.relu((Xte @ w1.T + b1) * mask)
        return F.cross_entropy(z @ w2.T + b2, yte).item()


def finetune_score(mask, steps=60, lr=2e-3):
    """Masked sub-network, 60 Adam steps on the training set, then test loss/acc."""
    keep = mask.bool()
    a = w1.detach().clone()[keep].requires_grad_(True)
    c = b1.detach().clone()[keep].requires_grad_(True)
    e = w2.detach().clone()[:, keep].requires_grad_(True)
    f = b2.detach().clone().requires_grad_(True)
    o = torch.optim.Adam([a, c, e, f], lr=lr)
    for _ in range(steps):
        o.zero_grad()
        z = F.relu(Xtr @ a.T + c)
        F.cross_entropy(z @ e.T + f, ytr).backward()
        o.step()
    with torch.no_grad():
        z = F.relu(Xte @ a.T + c)
        lg = z @ e.T + f
        return F.cross_entropy(lg, yte).item(), (lg.argmax(1) == yte).float().mean().item()


def E(mask):
    return float(finetune_score(mask)[0])


def E0(mask):
    return float(zero_shot(mask))


def to_mask(idx):
    m = torch.zeros(H)
    m[torch.tensor(np.asarray(idx, dtype=np.int64))] = 1.0
    return m


# ------------------------------------------------------------------ simple baselines
imp = w1.detach().norm(dim=1) * w2.detach().norm(dim=0)
m_mag = torch.zeros(H)
m_mag[imp.topk(K).indices] = 1
res = {"magnitude": {"E0": E0(m_mag), "E": E(m_mag)}}
print("magnitude:", res["magnitude"])


def greedy_e0():
    on = list(range(H))
    while len(on) > K:
        best_v, best_i = 1e9, None
        for i in on:
            m = torch.zeros(H); m[on] = 1; m[i] = 0
            v = E0(m)
            if v < best_v:
                best_v, best_i = v, i
        on.remove(best_i)
    m = torch.zeros(H); m[on] = 1
    return m


m_greedy = greedy_e0()
res["greedy_E0"] = {"E0": E0(m_greedy), "E": E(m_greedy)}
print("greedy_E0:", res["greedy_E0"])

# --------------------------------------------------------------------- random search
def random_search(B=400, seed=0):
    rng = np.random.default_rng(seed)
    best, bestm = 1e9, None
    for _ in range(B):
        idx = rng.choice(H, K, replace=False)
        m = to_mask(idx)
        e = E(m)
        if e < best:
            best, bestm = e, m.clone()
    return best, bestm


t0 = time.time()
rand_vals = []
for s in (1, 2, 3):
    b, _ = random_search(400, s)
    rand_vals.append(b)
res["random400"] = rand_vals
print("random400 (3 seeds):", [round(v, 4) for v in rand_vals], "%.1fs" % (time.time() - t0))

# -------------------------------------------------------------- simulated annealing
def sa(Efun, B=400, seed=0, T0=0.3, T1=0.005):
    rng = np.random.default_rng(seed)
    idx = rng.choice(H, K, replace=False)
    cur = Efun(to_mask(idx))
    best, bestm = cur, to_mask(idx).clone()
    for t in range(1, B):
        m = to_mask(idx).numpy()
        on = np.flatnonzero(m)
        off = np.flatnonzero(1 - m)
        i = rng.choice(on)
        j = rng.choice(off)
        new = idx.copy()
        new[np.where(new == i)[0][0]] = j
        e = Efun(to_mask(new))
        T = T0 * (T1 / T0) ** (t / B)
        if e < cur or rng.random() < np.exp(-(e - cur) / T):
            idx, cur = new, e
            if e < best:
                best, bestm = e, to_mask(idx).clone()
    return best, bestm


t0 = time.time()
sa_vals = []
for s in (1, 2, 3):
    b, _ = sa(E, 400, s)
    sa_vals.append(b)
res["SA_E_400"] = sa_vals
print("SA(E,400) (3 seeds):", [round(v, 4) for v in sa_vals], "%.1fs" % (time.time() - t0))

t0 = time.time()
sa0_vals = []
for s in (1, 2, 3):
    _, mm = sa(E0, 2000, s)
    sa0_vals.append(E(mm))
res["SA_E0_2000__finalE"] = sa0_vals
print("SA(E0,2000) final E (3 seeds):", [round(v, 4) for v in sa0_vals], "%.1fs" % (time.time() - t0))

# --------------------------------------------------------- mean-field Bernoulli REINFORCE
def mean_field_bern(B=400, seed=1, lr=0.05, lam=0.3):
    rng = np.random.default_rng(seed)
    theta = np.zeros(H)
    base = None
    best = 1e9
    for _ in range(B):
        q = 1.0 / (1.0 + np.exp(-theta))
        m = (rng.random(H) < q).astype(np.float64)
        mt = torch.tensor(m, dtype=torch.float32)
        e = E(mt)
        cnt = m.sum()
        eaug = e + lam * (cnt - K) ** 2
        adv = eaug - (base if base is not None else eaug)
        base = eaug if base is None else 0.95 * base + 0.05 * eaug
        theta -= lr * adv * (m - q)
        if cnt == K and e < best:
            best = e
    final = to_mask(np.argsort(-theta)[:K])
    return best, E(final)


t0 = time.time()
best_s, final_e = mean_field_bern(400, 1, 0.05, 0.3)
res["MF_bern"] = {"best_valid": best_s, "final_topk_E": final_e}
print("MF-bern:", res["MF_bern"], "%.1fs" % (time.time() - t0))

# ---------------------------------------------------------------------- CEM
def cem(B=400, seed=1, n_iter=4, pop=100, elite=0.25, smooth=0.2):
    rng = np.random.default_rng(seed)
    p = np.full(H, K / H)
    best = 1e9
    for it in range(n_iter):
        cand = []
        for _ in range(pop):
            idx = rng.choice(H, size=K, replace=False, p=p / p.sum())
            m = to_mask(idx)
            e = E(m)
            cand.append((e, idx))
            best = min(best, e)
        cand.sort(key=lambda x: x[0])
        n_el = max(1, int(pop * elite))
        counts = np.zeros(H)
        for _, idx in cand[:n_el]:
            counts[idx] += 1
        p_new = counts / n_el
        p = (1 - smooth) * p_new + smooth * (K / H)
    return best


t0 = time.time()
res["CEM_400"] = cem(400, 1)
print("CEM400:", res["CEM_400"], "%.1fs" % (time.time() - t0))

# ------------------------------------------------------------------------ oracle
t0 = time.time()
rng = np.random.default_rng(99)
best_oracle = 1e9
for _ in range(2000):
    idx = rng.choice(H, K, replace=False)
    best_oracle = min(best_oracle, E(to_mask(idx)))
res["oracle_rand2000"] = best_oracle
print("oracle rand2000: %.4f  %.1fs" % (best_oracle, time.time() - t0))

# ------------------------------------------------------------------------ save
with open("heuristic_results.json", "w") as f:
    json.dump(res, f, indent=2)
print("saved heuristic_results.json")
