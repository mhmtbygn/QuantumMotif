# Code package: Hermitian pencil realizations and vanishing resolvent coefficients

Reproduces every computation reported in Section 8 of the manuscript, the computed values in Tables 2, 3, 4 and 7,
Figures 1–3, the Mathematical Supplement and the Supplementary Material. Tables 1, 5 and 6 (notation, verifier checks
and complexity) contain no computed values.

Authors: Turker Tuncer¹ (turkertuncer@firat.edu.tr; ORCID 0000-0002-5126-6445), Sengul Dogan¹,* (sdogan@firat.edu.tr;
ORCID 0000-0001-9677-5684) and Mehmet Baygin² (mehmet.baygin@erzurum.edu.tr; ORCID 0000-0001-6449-8950).

¹ Department of Digital Forensics Engineering, Technology Faculty, Firat University, Elazig, Turkiye.  
² Department of Computer Engineering, Faculty of Engineering and Architecture, Erzurum Technical University, 25050 Erzurum, Turkiye.  
* Corresponding author.

Repository: https://github.com/mhmtbygn/QuantumMotif (latest release v1.3.4).

## Run

    pip install -r requirements.txt          # pinned versions used for the reported results (Python 3.13)
    python run_all.py                         # single entry point, about 7 to 15 minutes depending on the machine

The run writes

- `results/verification_report.json` and `results/verification_report.md` (every check, its category and outcome),
- `results/certificates/certificate_NN.json` (rational data) and `algebraic_certificate_NN.json` with the matching
  `algebraic_instance_NN.json` (totally real number fields),
- `results/verifier_robustness.json` (forged certificates, mutation and property-based tests, malformed-input tests, line coverage and the list of unreached lines),
- `results/benchmarks.csv` (two to nine blocks: scaling parameters, exact thresholds, bit sizes, condition
  numbers, certificate sizes, run time and peak memory),
- `figures/Figure1_Pell_pencil`, `Figure2_decidability_map`, `Figure3_symmetriser_threshold` (png and pdf),
- `results/SHA256SUMS.txt` (SHA-256 of source, metadata and output files).

The summary line printed at the end is also stored in the JSON report. Exit code 0 means that every check passed.

Regression, unit and boundary regression tests (deterministic seeds; 26 pytest items from version 1.3.2, 25 before):

    pip install -r requirements-dev.txt
    python -m pytest tests

Independent certificate verification (standard library only, shares no code with the generator):

    python -I certified_verification/verify_certificate.py results/certificates/certificate_01.json
    python -I certified_verification/verify_certificate.py results/certificates/algebraic_certificate_01.json \
           results/certificates/algebraic_instance_01.json

## Layout

- `exact_arithmetic/` exact rational and Gaussian-rational linear algebra, coefficient generation, the encoding
  of Lemma 4.5, and the realisations of Theorems 4.1 and 4.2.
- `definite_regime/` Theorem 3.1, Proposition 3.2, Theorem 3.3, Proposition 3.4, Example 3.5.
- `indefinite_regime/` Theorems 4.1, 4.2, Example 4.4, Lemma 4.5, Theorems 4.6–4.8, Corollary 4.9, Proposition 7.1.
- `diophantine_encoding/` the upward-closure reduction of Theorem 4.6(c).
- `accretive_symmetrizer/` Theorems 5.5 and 5.8 (`construct.py`, `checks.py`, `checks_sharp.py`); Theorem 5.11, the
  exact threshold by the polynomial tau, Sturm isolation and exact bisection (`threshold_exact.py`); Theorems
  5.12–5.14, counterexamples, dual certificates, the space L and conditioning (`theory.py`, `checks_theory.py`).
- `complex_regime/` Theorems 5.1, 5.2, 5.6, 5.7 (60-digit arithmetic); Lemma 5.9 and Theorem 5.10 (exact,
  `rational.py`); Proposition 5.15 and Example 5.16, rational diagonal H0 (`diagonal.py`, `checks_diagonal.py`).
- `sign_balanced/` Proposition 6.1.
- `realisation/` Theorem 7.2 and Corollary 7.3: phase-chain realisations, tensor-train factorisations,
  phase-triangular symmetrisers, fixed pencils.
- `certified_verification/` certificate generator (`certificate.py`), algebraic data (`algebraic.py`,
  Proposition 8.1), independent verifier (`verify_certificate.py`), certificate tests (`checks.py`) and the
  adversarial, mutation, property-based and coverage tests (`adversarial.py`, Proposition 8.2).
- `benchmarks/` the benchmark table of Section 8.4, the exact rational end points of the threshold intervals
  (`exact_intervals.py`), repeated timings (`repeat_timing.py`), the variable-ordering study of phase chains
  (`ordering_study.py`) and the tight-binding examples (`tight_binding_examples.py`).
- `figures/`, `results/`, `tests/`.

## Categories

A exact (integer, rational, Gaussian rational); B certified (exact Sturm isolation, exact rational interval
arithmetic, rational logarithm bounds; certificates accepted by the independent verifier, forged certificates
rejected); C numerical (mpmath, 40 to 60 digits). Condition numbers and the bounds of Theorem 5.14 are certified (category B) by exact LDL^T factorisations and rational Rayleigh quotients. Numerical checks are never reported as exact. No floating-point
number is used in categories A and B.

## Implementation domain and limitations

Certificates are produced for rational or Gaussian-rational data in the definite regime or with a semidefinite
coupling, and for totally real number-field data whose conjugate pencils are all definite (Proposition 8.1).
Algebraic data outside that class are refused, although Theorem 3.1 still asserts decidability. The
complex-energy constructions with diagonal H0 and algebraic data (Theorems 5.2, 5.6, 5.7) are evaluated
numerically; their Gaussian-rational counterparts (Theorems 5.10, 7.2, Example 5.16) are exact. Finite-range checks
do not prove statements for all orders, whereas certificates decide the zero problem for all orders of the
instances they cover. Run times and memory in `benchmarks.csv` depend on the machine. Random instances use fixed
seeds.

## Licence and citation

`LICENSE` (MIT) and `CITATION.cff`. The public repository is https://github.com/mhmtbygn/QuantumMotif; tag `v1.3.0` is the package submitted with the manuscript; tags `v1.3.1`, `v1.3.2`, `v1.3.3` and `v1.3.4` are the revisions described below. No DOI has been assigned; one should be added only after deposit.


## Revision 1.3.0: verification provenance and domain

The original full run executed 168 checks (100 A, 61 B, 7 C), all successful. In the revised package the 29 original verifier-robustness checks are replaced by 40 freshly executed checks, all successful. The consolidated catalogue contains 179 checks (100 A, 72 B, 7 C): 139 retained results and 40 fresh results. This is not a claim of a completed full rerun of version 1.3.0.

The revised independent verifier rejected 34 of 34 forged certificates in 25 classes and accepted 18 of 18 genuine certificates. Of 720 mutants, 642 were rejected and 78 accepted with equivalent claims; no false acceptance was observed. Forty property-based instances and eight new boundary checks passed. Of 27 structural cases, 25 were rejected and two returned RESOURCE_LIMIT; none was accepted. Three additional genuine edge certificates were accepted. Line coverage was 98.7% (553 executable lines, seven unreached). These tests are evidence, not a proof of correctness.

The verifier checks exact Hermitian symmetry, dimensions and nonsingular unperturbed resolvent before selecting a regime. For number-field data it also checks monicity, irreducibility over the rationals, total reality and the definiteness conditions for all embeddings. A zero-degree component must be identically zero, as verified from the instance. The implementation distinguishes VALID, REJECTED and RESOURCE_LIMIT; the last status is inconclusive, not a negative mathematical answer. The finite work budget can be disabled; physical memory and runtime remain finite.

Original run files are archived in `results/baseline_1_2_0/`. The consolidated catalogue is `results/revision_verification_report.json` and `.md`; fresh verifier-only results are `results/adversarial_reaudit.json` and `results/verifier_robustness.json`. Run `python run_all.py` and `python -m pytest tests` to regenerate the full suite. Then `python -c "from run_all import write_manifest; write_manifest()"` regenerates hashes after any log changes. `requirements-tested.txt` records the active interpreter packages used for the fresh audit, not a newly installed clean environment. Original pinned requirements are retained.


## Completed clean-environment regression audit

The preceding partial-run provenance is historical. All 179 checks (100 A, 72 B, 7 C) were freshly executed and passed; all 25 collected pytest items passed, with no skipped or failed checks. All three figures were regenerated, and all 18 saved certificates were separately validated using Python -I -S. See `results/clean_test_1_3_0/verification_report.md` for exact method, environment, logs and limitations. The regression suite ran in shards, not as a second sequential `run_all.py` invocation. No package Python source file was changed.


## Revision 1.3.1: author metadata and single-command rerun

Version 1.3.1 changes no computational source file. The author metadata in `README.md`, `CITATION.cff` and `zenodo_metadata.json` list the three authors. `figures/make_figures.py` writes the PNG figures at 600 dpi instead of 400 dpi; the figures in `figures/` were regenerated with it.

The single command `python run_all.py` was executed once more from an unmodified copy of version 1.3.0 (Python 3.11.16, SymPy 1.14.0, mpmath 1.4.1, NumPy 2.4.6, Matplotlib 3.11.2, Windows). All 179 checks (100 A, 72 B, 7 C) passed in 848.6 s, and `python -m pytest tests` passed all 25 items. The outputs of that run are stored in `results/rerun_single_command_2026-12/`. The exact columns of its `benchmarks.csv` coincide with `results/benchmarks.csv`; only run times differ (exact threshold 0.008 s to 41.5 s per family in the rerun, 0.015 s to 47.0 s in the reported run; peak memory below 2 MB in both). The files in `results/` outside that folder are the reported outputs of version 1.3.0 and were not overwritten. `results/SHA256SUMS.txt` was regenerated with `write_manifest()` after these changes; the manifest of version 1.3.0 is available at tag `v1.3.0`.


## Revision 1.3.2: phase factor at negative imaginary energy and exact interval end points

`tests/test_negative_imaginary_energy.py` checks Theorem 7.2(b) at both signs of the imaginary part of the energy. For the Pell phase chain at z = 1/3 + i the Gaussian-rational pencil gives F(n) = (-i)^|n| Q(n); complex conjugation of all data gives a pencil at z = 1/3 - i with Hermitian, positive semidefinite couplings and F(n) = i^|n| Q(n), exactly on 8 x 6 orders, and the test confirms that the factor (-i)^|n| does not hold there. Both arrays have the zero set of Q.

`benchmarks/exact_intervals.py` writes `results/threshold_intervals_exact.csv` with the exact rational end points of the isolating intervals of the thresholds of Table 2 and decimal end points rounded outward to twelve places (lower end down, upper end up). The reports print these end points rounded to twelve places, so the two printed ends can coincide.

In all published versions, an environment-variable setting of the earlier test platform is omitted from `results/clean_test_1_3_0/run_parallel.py` and from the wording of four historical report files, and the author metadata use ASCII spelling; the SHA-256 manifests stored by the earlier runs (for example in `results/rerun_single_command_2026-12/`) do not cover these edits. No computational source file of version 1.3.0 was changed. `results/SHA256SUMS.txt` was regenerated.


## Revision 1.3.3: extended verification, ordering study, timings and examples

No computational source file of version 1.3.0 was changed; the new scripts only call existing functions. The figure script changes two labels of Figure 2: unrefereed preprints claim undecidability for four to eight couplings.

- `python -m certified_verification.extended_campaign` writes `results/verifier_extended_campaign.json`: 18 genuine certificates accepted; 1080 mutants (60 per certificate, seed 2027), 976 rejected and 104 accepted with unchanged zero set and instance; 120 property-based instances (seed 34), all accepted and consistent with direct evaluation; 34 forged certificates, 27 structural cases and 6 targeted inputs, none accepted; 24 edge, boundary and unit-level cases with the expected outcome; line coverage of `verify_certificate.py` 553 of 553 executable lines. Coverage is evidence, not a proof.
- `python benchmarks/ordering_study.py` writes `results/ordering_study.csv`: the phase-chain dimension over all variable orderings for 20 polynomials. The minimum over orderings is an upper bound for the minimal realisation dimension, not a proof of minimality.
- `python benchmarks/repeat_timing.py` writes `results/benchmarks_repeated.csv`: median, interquartile range and maximum of the threshold time over five repetitions after a warm-up call; the exact end points agreed in every repetition.
- `python benchmarks/tight_binding_examples.py` writes `results/tight_binding_examples.json`: certified zero sets for SSH, Aharonov-Bohm and Anderson tight-binding examples and the closed-form zero set of the two-coupling SSH array.


## Revision 1.3.4: branch coverage and complete rerun

The verifier and all computational modules are unchanged. `requirements-dev.txt` now pins `coverage==7.18.0`.

- `python -m certified_verification.branch_coverage` writes `results/verifier_branch_coverage.json`. It runs the workload of `extended_campaign.py` (same seeds), two unit calls and six calls of the command-line entry point under coverage.py in branch mode. Result: 272 of 272 branches and 570 of 572 statements of `verify_certificate.py`; the two unreached statements are the RESOURCE_LIMIT exception handler of the command-line entry point. Coverage is evidence about the tests, not a proof of correctness.
- `results/clean_rerun_v1.3.4/` records a complete rerun of this version from a copy without `.git` in a fresh virtual environment (Python 3.13.18, SymPy 1.14.0, mpmath 1.3.0, NumPy 2.5.3, Matplotlib 3.11.2, pytest 9.1.1, coverage 7.18.0): `run_all.py` (179 of 179 checks: 100 exact, 72 certified, 7 numerical), 26 of 26 pytest items, the repeated timings, the ordering study, the tight-binding examples, the extended campaign, the branch coverage and the manifest. All 21 certificate files, the exact columns of `benchmarks.csv`, `ordering_study.csv`, `tight_binding_examples.json`, `verifier_robustness.json`, the counts of `verifier_extended_campaign.json` and the three figures were identical to the committed files; only run times differ. pytest ran concurrently in a second copy, so the rerun times are indicative only.

### Verification campaigns by version

| Version | Campaign | Result |
|---|---|---|
| 1.3.0 | check catalogue | 179 checks (100 A, 72 B, 7 C) passed; 25 pytest items |
| 1.3.0 | verifier robustness (historical) | 18 genuine accepted; 34 forged in 25 classes rejected; 720 mutants: 642 rejected, 78 accepted with equivalent claims; 40 property-based instances; 27 structural cases: 25 rejected, 2 RESOURCE_LIMIT; line coverage 546 of 553 (98.7%) |
| 1.3.1 | single-command rerun of 1.3.0 | 179 of 179 checks, 25 pytest items |
| 1.3.2 | regression test | 26 pytest items |
| 1.3.3 | extended campaign | the same 18 genuine, 34 forged and 27 structural inputs rerun, plus 6 new targeted inputs (67 adversarial inputs in total, 6 of them new); 1080 new mutants: 976 rejected, 104 equivalent; 120 property-based instances; line coverage 553 of 553 |
| 1.3.4 | branch coverage and complete rerun | 272 of 272 branches; all exact outputs identical |

Counts of different campaigns are not added. RESOURCE_LIMIT is a software outcome and not a decision about an instance.
