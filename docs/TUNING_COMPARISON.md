# Common-input comparison of piano tuning methods

Every row below is evaluated on **one synthetic** set of 88 stiff-string spectra, with A4 = 440 Hz and the same 316 physical beating edges. The first RMS column uses the repository's fixed edge weights and pitch residuals in cents. The second takes the unweighted RMS of absolute frequency differences in hertz; the third takes their maximum. All three are diagnostics on the same frozen spectra, not the objective of every method. “Inside” means all 88 first-partial offsets are within ±10 cents; it does not mean a method imposed the box. A range is the marginal min–max across three fixed seeds, not a confidence interval or one jointly achieved tuple.

| Calibration / method | Were inputs measured in this replay? | ±10c box | Weighted RMS (cents) | Beat RMS (Hz) | Worst beat (Hz) |
| --- | --- | --- | ---: | ---: | ---: |
| Equal temperament | No | Inside | 1.795006 | 4.613102 | 24.619281 |
| Repository weighted cents least squares | No | Inside | 1.166346 | 2.404590 | 10.418801 |
| Repository frozen-spectrum Hz minimax, free | No | Outside | 33.705711 | 4.353704 | 6.252987 |
| Repository frozen-spectrum Hz minimax, boxed | No | Inside by design | 2.169444 | 2.623921 | 6.252987 |
| Rigaud et al., typical initialization | No | Outside | 6.752365 | 3.115579 | 16.100718 |
| Rigaud et al., fixed first-partial octave control | No | Inside | 1.358048 | 3.253274 | 16.611772 |
| Rigaud mesh, best cents RMS (κ=0.55) | No | Inside by filtering | 1.246196 | 3.222505 | 16.541252 |
| Rigaud mesh, best max Hz (κ=1.075) | No | Inside by filtering | 1.445323 | 3.193645 | 16.469295 |
| Hinrichsen entropy, partial powers n⁻¹ | No | Inside by design | 2.173550–2.462579 | 4.945840–5.995994 | 32.432397–37.537975 |
| Hinrichsen entropy, partial powers n⁻² | No | Inside by design | 2.180185–2.264988 | 4.207193–5.226346 | 21.009442–31.039227 |
| Hinrichsen entropy, partial powers n⁻³ | No | Inside by design | 2.174087–2.259050 | 4.354616–5.614285 | 24.635181–37.141660 |
| Giordano octave dissonance, partial powers n⁻¹ | No | Outside; 17 keys | 5.218666 | 4.100886 | 25.864789 |
| Giordano octave dissonance, partial powers n⁻² | No | Inside | 1.456076 | 3.277682 | 16.531126 |
| Giordano octave dissonance, partial powers n⁻³ | No | Inside | 1.353752 | 3.283829 | 15.994030 |

Rigaud models note-dependent effective octave order and compares fitted curves with piano recordings; we replay its published tuning interpolation, not its fitting. Hinrichsen's published demonstration optimizes entropy of preprocessed recordings; ours follows an adapted whole-key entropy search on synthetic line spectra. Giordano combines a published perceptual fit with measured Steinway spectra; ours applies its amplitude-product octave rule to synthetic powers and extends the anchoring to 12 pitch classes. Empirical human-listening comparisons, where available in the cited papers, are a separate evidence stream and are not rows in this table.

The equal worst beat for the two minimax solutions is certified for this input; their widely different RMS residuals show that a minimax optimum need not resolve other objectives or determine a unique tuning. The boxed witness controls the chosen worst physical beat; optimizing the cents residual, a spectral entropy, or an octave dissonance does not by construction optimize it. Conversely the table gives no ranking of listening preference, no measured Railsback reconstruction, and no claim that our objective or optimizer is new. Our contribution is the explicit interval-sensitive beat comparison and accompanying lower/upper certificates for the stated model.

Sources: [minimax certificate](../data/beat-minimax.json), [Rigaud readback](../data/rigaud-baseline.json), [entropy runs](../data/hinrichsen-baseline.json), and [dissonance mesh](../data/giordano-baseline.json). Methods and replay commands: [Rigaud](TUNING_BASELINES.md), [Hinrichsen](HINRICHSEN_BASELINE.md), [Giordano](GIORDANO_BASELINE.md).
