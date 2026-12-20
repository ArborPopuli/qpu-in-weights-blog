# Microarchitecture deep-dive: what the oddities are caused by

## 1. "We are at the bandwidth wall (112 GB/s vs memcpy 87 GB/s)" — WRONG by ~7x.
- The 87 GB/s memcpy was numpy `copyto`, which is SINGLE-THREADED.
- Numba 8-thread `scale_all` achieves 339 GB/s (n=20, variable c so not optimised out);
  par_copy (8-thread memcpy) 226 GB/s at n=20, 77 GB/s at n=22 (large arrays -> real DRAM).
- Gate kernels run at ~49 GB/s (g1) / 45 GB/s (cnot) = 13-14% of attainable -> there IS headroom.
- Caveat: "no-arithmetic" g1 = 5.9 us was a dead-store-elimination artifact; with a
  non-removable multiply, g1-shape costs 55.5 us. The gate is COMPUTE-dominated, not
  bandwidth-dominated: 1 mult/elem = 55 us; 4-mult 2x2 = 85 us.

## 2. g1 ~2x slower than CNOT at every n — cause: branchy masked loop kills SIMD.
- branchy phase (if i&mask: *) = 86.9 us ; branchless (sel = (i>>shift)&1; *= 1+sel*(i-1)) = 37.2 us
  -> 2.3x faster, bit-identical.
- So it is branch-pred / vectorisation, not FLOPs.
- H-specialised kernel: 59.3 us vs 84.9 generic -> 1.43x (real coefficients: (a+c)*s,(a-c)*s).
- float32-view variant: 57.5 us — no better than H-specialised.
- blocked-loop variant (contiguous inner loop): 94 us — NOT faster. Index arithmetic isn't the cause.

## 3. `parallel=True` costs ~3.4 us per prange region (thread-team sync).
- 64-element loop: serial 0.16 us vs parallel 4.90 us (31x)
- 10 prange regions in ONE njit function: 3.68 us each -> it's per-REGION, not per Python call.
- Scales with thread count: 1t 1.18 / 2t 1.94 / 4t 3.15 / 8t 3.32 us.
- Consequence: clean crossover at n~13.5 (state ~64 KB): serial driver (or fused) wins below,
  parallel engine above.  (serial 8.9 us/gate at n=13 vs parallel 9.7; at n=14: 17.6 vs 12.3)
- 2nd consequence: the "40x fused driver" is removal of per-CALL Python overhead (~5 us/call),
  not a kernel improvement.

## 4. Shape dependence of Heisenberg e0 (a reminder, not a bug)
- 2x2 -1.0 | 2x4 -0.8668 | 3x4 -0.614 | 4x4 -0.7018 | 2x8 -0.8595.
- odd-size torus is frustrated; never compare across shapes. (thermo e0 = -0.66944)

## 5. A one-off "cnot = 7 ms at n=14" was first-call JIT compile, not a kernel cost.


## 6. Thread-scaling is not monotonic (new)
One-stream 1-mult loop, us:
 n=18: 1t 32.3 | 2t 19.5 | 4t 19.1 | 8t 17.4   -> stalls after 2 threads (array too small)
 n=20: 1t 142.9| 2t 64.8 | 4t 37.4 | 8t 43.4   -> 4t BEST, 8t WORSE (~16% loss)
 n=22: 1t 732.7| 2t 518  | 4t 263  | 8t 143.7  -> 8t best (467 GB/s)
=> optimal thread count depends on n; "always 8 threads" is not optimal.

## 7. The "2-access-per-iteration" penalty is real; NOT layout/arithmetic/unroll
 n=18, 4-8 threads:
   one-stream 1-mult (all N):        19.7 us  (339 GB/s)
   two-stream (half split) 1-mult:   48.6 us
   adjacent-pair (stride 1) 1-mult:  47.4 us
   adjacent-pair, unrolled x8:       47.6 us
   blocked (1K..16K):                47-48 us
   full-range loop with condition:   77.4 us
   numba g1 (any layout):            ~82 us
   numpy (1 thread) vectorized:      217.7 us
 => any loop touching 2 elements per iteration costs ~2.5x vs a plain 1-stream loop,
    even if adjacent + unrolled. Suspect: LLVM parfor vectorisation on the 2-access form.


## 8. Branchless CP gate: 95.6 -> 37.2 us (2.6x), bit-identical
- branchy:  if (i&cm)!=0 and (i&tm)!=0: psi[i]*=ph
- branchless: sel=((i>>sc)&1)*((i>>st)&1); psi[i]*=1.0+sel*(ph-1.0)
- same trick that gave 2.3x on the phase gate.
=> direct engine win for CP (same form also used for the masked-phase gate).

## 9. Correction: the thread-count "finding" does NOT carry over to real circuits
Real 96-gate circuit, best-of-3 (us):
 n=18: 1t 25549 | 2t 13179 | 4t 13269 | 8t  7380   -> 8t best
 n=20: 1t 99701 | 2t 50966 | 4t 26243 | 8t 26018   -> 4t ~ 8t (no gain from 8)
=> the 1-mult microbench's "4t beats 8t at n=20" was an artifact of that loop shape.
   KEEP 8 threads default. Do not ship a thread heuristic on this evidence.
