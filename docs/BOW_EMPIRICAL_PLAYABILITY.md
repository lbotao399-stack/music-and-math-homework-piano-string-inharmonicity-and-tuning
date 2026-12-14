# Real bowed-string attacks: held-out playability supplement

*Optional supplement; no score claimed.* This tests an empirical short-attack prediction, not the dynamical stability of a sustained periodic orbit.

[Measurement and timing overview](../figures/bow-playability-holdout.svg) · [offline numeric snapshot](../data/bow-playability-holdout.csv)

## Measurements and split

We used 3,960 measured attacks from four complete runs of one setup. The source is Alessio Lampis, [*Data for Experimental Assessment of Bowed-String Transient Playability Limits*](https://doi.org/10.5281/zenodo.10946413), [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). See Lampis, Mayer and Chatziioannou, [*Acta Acustica* 8, 44 (2024)](https://doi.org/10.1051/aacus/2024034). Each archived table gives measured bow acceleration (m/s²), force (N), and an author-derived pre-Helmholtz cycle count. We did not reclassify the raw waveforms. The author code also uses 30 as a sentinel for unresolved and S-motion attacks. Accordingly, the predictions concern membership in the author-labeled sets of attacks with counts at most 10 and 29, not measured onset at exactly 30 or binary identification of Helmholtz motion.

For each threshold we hold out an entire session. The joint model fits logistic regression to an intercept, the logarithms of measured acceleration and force in fixed SI units, and all quadratic terms. The force-only control uses only the quadratic in log force; both add a penalty of 0.0001 times the sum of squared non-intercept coefficients to mean logistic loss. The constant control is prevalence in the three training sessions. Each held-out Brier loss is the mean squared difference between predicted probability and binary label. No held-out session is used to choose model or threshold.

| Author-labeled threshold | Joint | Force only | Constant |
|---|---:|---:|---:|
| At most 10 cycles | 0.130950 | 0.176713 | 0.193102 |
| At most 29 cycles | 0.082578 | 0.189540 | 0.250379 |

The joint model beats both controls in all eight holdouts. This supports predictive value for measured acceleration beyond force alone **in this setup**. Repeated sessions are not independent instruments or calibrated confidence intervals. The result does not establish causality, identify all steady motion regimes, or estimate any Floquet multiplier.

## Reproduction

- `python -m scripts.bow_empirical_playability` validates and displays the checked-in score snapshot offline. The SVG is a checked-in summary of those eight rows, not a raw waveform plot.
- `python -m unittest discover -s tests -p test_bow_empirical_playability.py` tests the snapshot, member integrity and model control offline.
- `OPENBLAS_NUM_THREADS=1 python -m scripts.bow_empirical_playability --replay` optionally refits directly from Zenodo, downloading only bounded archive ranges. ZIP CRC and SHA-256 are checked for each of the four exact MAT members. Scores are compared to the snapshot within 5×10⁻⁷. Neither raw audio nor source MAT files are redistributed.
