# Follow-up: the "2-access-per-iteration" penalty — what it actually is

## New evidence (n=18, complex64 state)
| loop                                  | us   |
|---------------------------------------|-----:|
| one-stream, 1 elem/iter (all N)        | 18-21 |
| two separate arrays, 1 elem each      | 30    |
| adjacent pair (2j, 2j+1)              | 44-50 |
| xor-pair (i & i^1)                    | 68    |
| unrolled 2 statements                 | 45    |
| blocked 1K..16K                       | 47-48 |

It's NOT index arithmetic: pointer-walk gate (no shifts) is 81.5 us vs engine 83.6 us (no gain).
It's NOT vectorisation reported by numba diagnostics (same "already optimal").
It scales with size -> cache/memory-level:
  n=12 (0.03 MB) ratio 0.95 | n=14 1.43 | n=16 1.69 | n=18 2.68
  -> at in-cache sizes the pair loop is as fast as the one-stream loop.

## Hypothesis (to record, not proven)
pair loops split prange(half) -> each thread handles a chunk that touches TWO interleaved
streams (even/odd) -> 2x working set per thread -> loses locality once the array exceeds cache.

## And a note on the gate
The 2.5x penalty does NOT show up in the real gate (g1 83.6 us) because the gate is
dominated by the 2 complex multiplications. So this is a micro-level finding only.
