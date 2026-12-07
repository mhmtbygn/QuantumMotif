# Single-command rerun of version 1.3.0 (December 2026)

Command: `python run_all.py` from an unmodified copy of version 1.3.0, followed by `python -m pytest tests`.

Environment: Python 3.11.16, SymPy 1.14.0, mpmath 1.4.1 (60 digits), NumPy 2.4.6, Matplotlib 3.11.2; Windows, 32 logical CPUs.

Result: 179 of 179 checks passed (100 A, 72 B, 7 C) in 848.6 s; 25 of 25 pytest items passed; no failures or skips.

Files: `verification_report.json` and `.md`, `verifier_robustness.json`, `benchmarks.csv`, `certificates/` (15 rational and 3 algebraic certificates with instances), `SHA256SUMS.txt` (manifest written by that run), `rerun_console_log.txt` (module timings and summary line).

The exact columns of `benchmarks.csv` are identical to `../benchmarks.csv`; the columns `seconds_construct`, `seconds_threshold` and `peak_memory_MB` are machine-dependent. Exact threshold times were 0.008 s to 41.535 s per family (0.015 s to 46.98 s in the reported run).
