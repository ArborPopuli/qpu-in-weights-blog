# QPU-in-weights — all-in-one package

Everything from the thread in one zip:

- `blog/`    — the GitHub blog kit: README.md (blog post), CITATION.cff, CITATION.bib,
               LICENSE (code MIT / text CC BY 4.0), REFERENCES.md, capacity_law_plot.png,
               preprint (md + pdf)
- `handoff/` — the full research handoff: all engines, representations, baselines,
               nanoGPT experiment, preprint, all notes, WSP notes, AGENT_PROMPT.md

## Start here
1. Read `blog/README.md` — the blog post (TL;DR, results, capacity law, how to cite).
2. Read `handoff/AGENT_PROMPT.md` — the handoff prompt for an agent continuing the work.
3. Reproduce: in `handoff/`: `pip install numpy numba` → `python smoke_test.py`
   → `python preprint_verify.py`.
4. New results (2026-12-20): `blog/README.md` §4 has the qiskit-Aer baseline and the
   pretrained-Qwen in-weights result; raw data in `blog/results/`, scripts in `handoff/`
   (`bench_qiskit_baseline.py`, `pretrained_qwen_full_forward.py`).

## Cite this work
ArborPopuli (2026). *A 30-qubit quantum computer inside transformer weights: an in-weights
statevector simulator at the capacity limit.* GitHub research blog, draft v1, 2026-12-20.
See `blog/README.md` §6, `blog/CITATION.cff`, `blog/CITATION.bib`.
