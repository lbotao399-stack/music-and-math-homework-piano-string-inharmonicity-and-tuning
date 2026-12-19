# Same-input sensory-dissonance octave comparator

[Giordano (2015), §§IV and VI.C](https://doi.org/10.1121/1.4931439) uses the Sethares fit to two-tone dissonance and sums over cross-note pairs. For frequencies (f,g) in Hz, define (u=0.24|f-g|/(0.021min(f,g)+19)). The unit-amplitude kernel is (exp(-3.5u)-exp(-5.75u)). The contribution of a pair is half this kernel multiplied by the product of its amplitudes, matching equations (3)–(6); we do not reproduce the paper's alternative minimum-loudness rule. Following §VI.C, we normalize equal total note powers and adjust upper-note partial (n) by (n) times its fundamental shift, leaving amplitudes fixed. That additive shift is the published octave approximation, not the multiplicative frozen-spectrum convention used in the independent 316-edge metric.

We use the same synthetic line frequencies and the same retained line power families (n^{-1},n^{-2},n^{-3}) as the entropy comparator, before A-weighting (Giordano's amplitude-product model uses amplitudes rather than an A-weighted spectrum). For each of 76 octave pairs, the optimizer scans ±40 cents of fundamental detuning in steps of 1/8 cent. No selected octaves hit the scan bounds; repeating on the nested 1/4-cent mesh moves each local optimum by at most 1/8 cent in this case. This is a finite-grid result, not a general continuous global certificate. The paper uses only A, C, E, G chains anchored near A4. To expose all 316 edges on the repository's common benchmark, we extend that anchoring to all 12 note classes (equal temperament in C4–B4) and accumulate octave increments. Out-of-box results are reported without clipping or reoptimization.

| Line-power exponent | Out of ±10c | A0 / C8 (cents) | Physical weighted RMS (cent) | Physical max beat (Hz) |
| ---: | ---: | ---: | ---: | ---: |
| 1 | 17 | −29.875 / +8.875 | 5.218666 | 25.864789 |
| 2 | 0 | −9.375 / +3.625 | 1.456076 | 16.531126 |
| 3 | 0 | −2.500 / +3.625 | 1.353752 | 15.994030 |

The bass endpoint is especially sensitive to chosen synthetic powers; the Giordano objective is not the full-graph beat objective. These results neither replicate Giordano's real Steinway curve nor establish human tuning preference. They isolate the behavior of a published octave procedure on the same evaluation geometry used by the repository.

```sh
python scripts/giordano_baseline.py --output data/giordano-baseline.json
python -m unittest discover -s tests -p test_giordano_baseline.py
```
