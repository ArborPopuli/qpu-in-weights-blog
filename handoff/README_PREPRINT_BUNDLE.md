# QPU-in-weights preprint bundle

This zip contains the preprint and every artifact behind it: code, data, figures, and notes.

## Read first
- `preprint_qpu_in_weights_v1.md` — the preprint (Markdown, ~10k chars)
- `preprint_numbers_table.csv` — headline numbers, one row each
- `capacity_law_plot.png` — Figure 1 (capacity law: qubits vs width; statevector memory)
- `README_BUNDLE.md` — what the code files are

## Layout
- engines: qpu_v4_engine.py, qpu_v4_branchless.py, qpu_v4_fast2q.py, qpu_v4_fastexpect.py,
  qpu_v4_hamiltonian.py, qpu_v4_looped.py, qpu_v4_circuit_driver.py, qpu_v4_split32.py,
  qpu_v3.py, qpu_v2_prototype.py
- representations: mps_sim.py, clifford_stab.py, sparse_sim.py
- capacity: capacity_law_plot.png, capacity_law_plot_notes.md, capacity_law_cost_and_fixes.md,
  capacity_law_and_agent_sweep.md
- result notes (md): qpu_v4_AB_complete.md, qpu_v4_ten_milestones.md, qpu_v4_milestones_qft_qec.md,
  qpu_v4_kernel_update_speedup.md, qpu_round_faster_bigger_complete.md, qpu_round2_speed_scale_capability.md,
  qpu_round3_hexagon_wall.md, qpu_v3_validation_results.md, qpu_representations_beyond30.md,
  qpu_findings_microarch_deep_dive.md, qpu_findings_2access_penalty.md, side_quest_*.md
- data: nanogpt_qpu_gates.npz, nanogpt_qpu_ref.npy, preprint_numbers_table.csv
- scripts: preprint_verify.py, smoke_test.py, bench_mac_scale.py, trotter_tfim_check.py,
  heuristic_mask_search.py

## How to run
```
python qpu_v4_engine.py          # engine (pure python + numba)
python preprint_verify.py        # re-check headline numbers
python capacity_law_plot.png is a figure (see capacity_law_plot_notes.md)
```

## Caveats
- No qiskit-Aer baseline (offline).
- In-weights result is on a random-init nanoGPT.
- Numbers are from a shared CPU (8 cores, ~55 GB, no GPU).
