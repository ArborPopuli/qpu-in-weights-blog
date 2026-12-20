"""QPU-v4 dense statevector scaling bench for Mac (M5 Max 64GB).

Usage:
  python bench_mac_scale.py           # n = 16..30
  python bench_mac_scale.py 31        # up to n=31 (17.2 GB, 0.5 s/gate)
  python bench_mac_scale.py 32        # up to n=32 (34.4 GB, try if RAM allows)
"""
import sys, time
import numpy as np
import qpu_v4_engine as qe
from qpu_v4_engine import Rx, Ph


def rand_ops(n, G=16, seed=0):
    rng = np.random.default_rng(seed); ops = []
    for _ in range(G):
        r = float(rng.random())
        if r < .25: ops.append(("H", int(rng.integers(n))))
        elif r < .5: ops.append(("Rx", int(rng.integers(n)), float(rng.random()*6.28)))
        elif r < .65: ops.append(("P", int(rng.integers(n)), float(rng.random()*6.28)))
        elif r < .85:
            c = int(rng.integers(n)); t = int(rng.integers(n))
            while t == c: t = int(rng.integers(n))
            ops.append(("CNOT", c, t))
        else:
            c = int(rng.integers(n)); t = int(rng.integers(n))
            while t == c: t = int(rng.integers(n))
            ops.append(("CP", c, t, float(rng.random()*6.28)))
    return ops


def bench(n, G=16):
    st = (1 << n) * 8 / 1e9
    t0 = time.perf_counter(); q = qe.QPU(n, seed=0); t_alloc = time.perf_counter() - t0
    ops = rand_ops(n, G)
    q.g1("H", 0)  # warm (compile)
    t0 = time.perf_counter()
    for op in ops:
        if op[0] == "CNOT": q.cnot(op[1], op[2])
        elif op[0] == "CP": q.cp(op[1], op[2], op[3])
        else: q.g1(op[0], op[1], op[2] if len(op) > 2 else None)
    dt = (time.perf_counter() - t0) / G
    bw = (2 * (1 << n) * 8) / dt / 1e9
    print("n=%2d  state=%6.2f GB  alloc=%5.2fs  %.4g s/gate  ~%.0f GB/s" % (n, st, t_alloc, dt, bw))
    return q


if __name__ == "__main__":
    hi = int(sys.argv[1]) if len(sys.argv) > 1 else 30
    for n in range(16, hi + 1, 1):
        try:
            bench(n)
        except MemoryError as e:
            print("n=%d MemoryError: %s" % (n, str(e)[:120])); break
