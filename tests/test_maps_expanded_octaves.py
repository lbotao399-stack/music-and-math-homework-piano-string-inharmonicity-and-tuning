"""Offline controls for the paired-view MAPS octave uncertainty protocol."""
import csv
import io
from itertools import product
from math import log2
import unittest
from unittest.mock import patch

import numpy as np

from scripts import maps_expanded_octaves as octaves


def replay(factor=1.0):
    probe = {}
    n = octaves.ORDERS

    def evaluate(key_midi):
        key,j = key_midi
        result = []
        for dynamic in "FMP":
            active = dynamic == "F" and j in (72,84)
            b = .0004 if j == 72 else .0008
            f = 100*n*np.sqrt(1+b*n*n)
            v = np.tile(f,(4,1))*np.arange(1,5)[:,None]
            if active and j == 72:
                v[:,7] *= factor * np.array([1.,1.00001,.99998,1.00003])
            if active and j == 84:
                v[:,3] *= np.array([1.,1.00003,.99997,1.00002])
            grid = np.stack((v,np.ones_like(v)),axis=-1)
            if active:
                probe[j] = v
            f = np.exp(np.log(v).mean(axis=0))
            result.append((key,j,dynamic,0,grid,f,np.full(len(n),active),
                           object() if active else None,"example",str(j)))
        return result
    out = io.StringIO()
    with patch.object(octaves,"evaluate",evaluate):
        octaves.run_octaves(out,workers=1)
    data = list(csv.DictReader(io.StringIO(out.getvalue())))
    return data,probe


class OctaveRangeReplay(unittest.TestCase):
    def test_irregular_correlated_view_extrema_and_no_even_selection(self):
        a,raw=replay()
        b,_=replay(1.005)
        self.assertEqual(len(a),12)
        success=[s for s in a if s["status"]=="evaluable"]
        self.assertEqual(len(success),1)
        x, = success
        y, = [s for s in b if s["status"]=="evaluable"]
        self.assertEqual((x["lower"],x["upper"],x["dynamic"]),("C5","C6","F"))
        self.assertEqual(x["odd_only_predicted_cent"],y["odd_only_predicted_cent"])
        self.assertAlmostEqual(float(y["measured_cent"])-float(x["measured_cent"]),1200*log2(1.005),8)
        d=[1200*log2((l[7]*h[1])/(l[3]*h[3])) for l,h in product(raw[72],raw[84])]
        self.assertAlmostEqual(float(x["view_lower_cent"]),min(d),8)
        self.assertAlmostEqual(float(x["view_upper_cent"]),max(d),8)
        self.assertAlmostEqual(float(x["measured_cent"]),sum(d)/16,8)


if __name__ == "__main__":
    unittest.main()
