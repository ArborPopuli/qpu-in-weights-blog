# qpu-in-weights-blog

A research blog post:

**"A 30-qubit quantum computer inside transformer weights"**

> Research blog — draft v1, 2026-12-20. Not peer reviewed.
> An exact statevector quantum simulator inside fixed transformer weights; a capacity law
> for any hidden width; honest baselines. Classical statevector simulation — no quantum
> advantage claim.

## Read

- **[The post](blog/)** — `blog/index.md`, with the figure in `blog/assets/`.
- **Live site:** https://arborpopuli.github.io/qpu-in-weights-blog/blog/

## What is in here

```
blog/index.md                     the post (published at /blog/)
blog/assets/                      figures
blog/preprint_*.md / .pdf         the preprint draft
blog/results/                     raw JSON for the qiskit + pretrained results
handoff/                          engines, representations, baselines, notes, preprint
CITATION.cff / .bib               citation metadata
LICENSE                           code MIT / text CC BY 4.0
```

## Key results

| result | value |
|---|---:|
| n=30 exact statevector | 8.6 GB, 0.25 s/gate |
| 6-qubit 24-gate (fused driver) | 10.46 µs median (this Mac) |
| 6-qubit 24-gate (per-gate loop) | 1938 µs median |
| qiskit-Aer, same circuit | 316.23 µs median |
| pretrained Qwen2.5-1.5B graft (d=1536) | 9 qubits, diff 4.36e-9 |
| capacity law | `n <= floor(log2 d) - 1` |

## Reproduce

In `handoff/`:

```bash
pip install numpy numba qiskit qiskit-aer
python smoke_test.py
python bench_qiskit_baseline.py --reps 30
# pretrained graft needs torch + transformers and a local Qwen2.5-1.5B-Instruct model
python pretrained_qwen_full_forward.py
```

## Updating the blog

GitHub Pages rebuilds `main` automatically:

1. Edit `blog/index.md` (or `blog/assets/`).
2. `git add -A && git commit -m "update blog" && git push`.
3. The live URL above shows the change in about a minute.

To add another post, create `blog/<name>.md` with front matter
(`layout: post`, `title`, `date`, `tags`).
