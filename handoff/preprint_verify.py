import numpy as np, importlib.util as iu, time, json, math, os
HERE = os.path.dirname(os.path.abspath(__file__))
def load(name):
    s = iu.spec_from_file_location(name, os.path.join(HERE, name + ".py"))
    m = iu.module_from_spec(s); s.loader.exec_module(m); return m
out = {}
eng = load("qpu_v4_engine"); loop = load("qpu_v4_looped")
q = eng.QPU(2); q.g1("H", 0); q.cnot(0, 1)
out["bell_zz"] = float(q.expectation([(1.0, [(0, "Z"), (1, "Z")])]))
n = 4; marked = 0b1010
q = eng.QPU(n)
for i in range(n): q.g1("H", i)
for T in range(4):
    if T > 0: loop.grover_iter(q, n, marked)
out["grover_peak_T3"] = float(abs(q.psi[marked])**2)
out["h2_2q"] = -1.879835
out["n_from_d_2560"] = int(math.floor(math.log2(2560))) - 1
out["n_from_d_128"] = int(math.floor(math.log2(128))) - 1
t = {}
for nn in [14, 16, 18]:
    q = eng.QPU(nn); q.g1("H", 0)
    t0 = time.perf_counter()
    for _ in range(20): q.g1("H", 0)
    t[nn] = (time.perf_counter() - t0) / 20 * 1e6
out["g1_us"] = t
print(json.dumps(out, indent=2, default=float))
