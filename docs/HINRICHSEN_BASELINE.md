# Same-input entropy tuning comparator

[Hinrichsen (2012), §6 and Appendix A](https://arxiv.org/abs/1203.5101) tunes all keys by shifting each preprocessed spectrum in one-cent steps and accepting only decreases in the Shannon entropy of their normalized sum. We replay that objective and descent on this repository's **synthetic** 88-key stiff-string model, using the same fundamental anchor and 316 physical beat edges as the Rigaud comparison. This is not a reproduction of the paper's recorded piano, FFT leakage, Figure 9, or a listening experiment.

We give each key 32 model partials before dropping lines above 10 kHz, then normalize its retained input line powers proportional to (n^{-a}), for (a=1,2,3). These three explicit alternatives test sensitivity to unknown timbre; none is a measured piano spectrum. Each line is multiplied by the squared A-weighting amplitude response at the nominal frequency and mapped to the nearest 1-cent log-frequency bin, starting at 10 Hz. We work in nonnegative A-weighted **linear power**, not by treating dB as probability mass. As in the preprocessed-array search, A-weighted spectra are held fixed and translated intact during tuning. At each seeded sweep, the program shuffles all allowed key/direction proposals, anchors A4 at 440 Hz and restricts each offset to ±10 cents. It stops only after a full sweep with no improvement at numerical tolerance, then checks every permissible ±1-cent move with a freshly assembled spectrum (not the incremental objective). This verifies only a discrete, single-coordinate local minimum, not a global optimum.

| Power exponent | Seeds | Final Shannon entropy (natural log) | Physical weighted RMS (cents) | Worst physical beat (Hz) |
| ---: | :--- | ---: | ---: | ---: |
| 1 | 0, 1, 2 | 6.231010–6.253794 | 2.1735–2.4626 | 32.4324–37.5380 |
| 2 | 0, 1, 2 | 5.173176–5.201917 | 2.1802–2.2650 | 21.0094–31.0392 |
| 3 | 0, 1, 2 | 4.438792–4.462006 | 2.1741–2.2590 | 24.6352–37.1417 |

Each solution reduces entropy relative to equal temperament on its own input. Entropy is not comparable across different power laws as an evaluation of tuning quality. In physical metrics, equal temperament gives 1.795006 cents and 24.619281 Hz; weighted cents least squares gives 1.166346 cents and 10.418801 Hz. Entropy ranks spectral coincidences beyond the fixed edge set, without a constraint to improve those physical metrics. For these synthetic line spectra it can therefore improve its own objective while worsening the maximum monitored beat. The values do not say what listeners prefer and do not rank the published algorithm on its recorded input.

From the repository root:

```sh
python scripts/hinrichsen_baseline.py --output data/hinrichsen-baseline.json
python -m unittest discover -s tests -p test_hinrichsen_baseline.py
```
