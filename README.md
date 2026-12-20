# qpu-in-weights-blog

Research blog: **an exact statevector quantum simulator inside fixed transformer weights**.

- **Live site:** https://arborpopuli.github.io/qpu-in-weights-blog/blog/
- **Blog source:** `blog/index.md` (Jekyll `minima` theme)
- **Preprint + data + code:** `blog/` and `handoff/`

## Updating the blog

Pages are built from the `main` branch automatically. To update:

1. Edit `blog/index.md` (or files in `blog/assets/`).
2. `git add ... && git commit -m "update blog" && git push`.
3. GitHub Pages rebuilds in ~1 minute; the live URL above then shows the change.

To add a new post, create `blog/<name>.md` with the same front matter
(`layout: post`, `title`, `date`, `tags`); minima will list it on the site.

## Reproduce the new results

In `handoff/`:
```bash
pip install numpy numba qiskit qiskit-aer
python smoke_test.py
python bench_qiskit_baseline.py --reps 30
# pretrained graft needs torch + transformers and a local Qwen2.5-1.5B-Instruct model
python pretrained_qwen_full_forward.py
```
