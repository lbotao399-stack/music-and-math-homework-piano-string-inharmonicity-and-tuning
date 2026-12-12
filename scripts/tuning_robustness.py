"""Replay the fixed 13-edge witness under stiffness perturbation and bound an octave trade-off."""
import argparse
import json
from pathlib import Path

from scripts.tension_cycle import D, I, MIDI, P, box, lower_certificate, partial, upper_certificate


def uncertain_coefficients(epsilon):
    """B_i may independently vary by epsilon relative to its nominal value."""
    log2 = P(2).ln()
    coeff = {}
    for i in MIDI:
        f0 = P(440) * (log2 * P(i-69) / P(12)).exp()
        b = (P(".00007") + P(".00036")*(P(21-i)/P(13)).exp()
             + P(".0015")*(P(i-108)/P(14)).exp())
        left = b*P(D(1)-epsilon)
        right = b*P(D(1)+epsilon)
        # B/(1+B) is increasing; do not divide a whole interval by itself.
        low = left/(P(1)+left)*f0.powint(2)
        high = right/(P(1)+right)*f0.powint(2)
        coeff[i] = I(low.lo,high.hi)
    return coeff


def tradeoff(coeff, hi, t):
    """Minimum physical 2:1 beat required on the MIDI 96->108 pair at cap t."""
    i,j = 96,108
    k = P(192)*coeff[i]-P(12)*coeff[j]
    m = partial(hi[i].powint(2),coeff[i],2)
    u = partial(hi[i].powint(2),coeff[i],4)+partial(hi[j].powint(2),coeff[j],2)
    v = k-t*u
    assert v.lo > 0
    # Positive root of 4 tau^2 + 8 m tau - v = 0, written without cancellation.
    return (v/(P(4)*((m.powint(2)+v/P(4)).sqrt()+m))).lo


def check(source):
    old=json.loads(source)
    freq={int(i):v for i,v in old["candidate_fundamentals_hz"].items()}
    nominal,lo,hi=box()
    uncertain=uncertain_coefficients(D(".01"))
    assert all(uncertain[i].lo<=nominal[i].lo<=nominal[i].hi<=uncertain[i].hi for i in MIDI)
    low,high=P("5.5"),P("7.839")
    witness=lower_certificate(low,uncertain)
    max_fixed=upper_certificate(freq,uncertain,lo,hi,high)
    t=P(old["bracket_hz"][1])
    nominal_tradeoff=tradeoff(nominal,hi,t)
    assert nominal_tradeoff>D("4.7382257")
    return {
        "model":"changing-tension; all 88 independent stiffness perturbations",
        "relative_B_radius":"0.01",
        "uniform_interval_hz":[str(low.lo),str(high.hi)],
        "original_anchor_and_cycle_under_uncertainty":witness,
        "uniform_upper_Hz_from_original_fixed_candidate":str(max_fixed),
        "tradeoff":{
            "octave_midi":[96,108], "nominal_cap_hz":str(t.hi),
            "necessarily_at_least_2_to_1_beat_hz":str(nominal_tradeoff)
        },
    }


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--input",type=Path,default=Path("data/tension-cycle.json"))
    p.add_argument("--output",type=Path)
    a=p.parse_args()
    t=json.dumps(check(a.input.read_text()),indent=2)+"\n"
    if a.output:
        a.output.write_text(t,encoding="utf-8")
    else:
        print(t,end="")


if __name__=="__main__":
    main()
