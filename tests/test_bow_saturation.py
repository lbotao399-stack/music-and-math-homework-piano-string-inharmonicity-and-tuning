import unittest
from collections import defaultdict

import numpy as np

from scripts.bow_saturation import K0,D0,P,modes_and_transfer,coefficients,margins
from scripts.bow_onset import coincident_onset


class TestBowSaturation(unittest.TestCase):
    def test_input_output_resolvent_and_residues(self):
        _,g,_=coincident_onset()
        p=np.sqrt(P)
        A=np.block([[np.zeros((2,2)),np.eye(2)],
                    [-np.diag(K0),-np.diag(D0)+float(g)*np.outer(p,p)]])
        B=np.r_[0,0,p]
        C=B.copy()
        O,r,H=modes_and_transfer()
        e,V=np.linalg.eig(A)
        projected=(C@V)*(np.linalg.solve(V,B))
        for j,o in enumerate(O):
            ix=np.argmin(np.abs(e-1j*o))
            self.assertLess(abs(e[ix]-1j*o),3e-14)
            self.assertLess(abs(projected[ix]-r[j]),3e-14)
            for f in (0.,2*o,o+O[1-j],o-O[1-j]):
                np.testing.assert_allclose(H(1j*f),C@np.linalg.solve(1j*f*np.eye(4)-A,B),
                                           rtol=1e-11,atol=1e-13)

    def test_quadratic_elimination_by_formal_convolution(self):
        O,r,H=modes_and_transfer()
        freq=np.array([O[0],-O[0],O[1],-O[1]])
        v={tuple(row):1 for row in np.eye(4,dtype=int)}
        def multiply(x,y):
            out=defaultdict(complex)
            for a,c in x.items():
                for b,d in y.items():out[tuple(u+w for u,w in zip(a,b))]+=c*d
            return out
        beta,kappa=1.25,1.9
        v2=multiply(v,v)
        for a in v2:v2[a]*=beta*H(1j*np.dot(a,freq))
        a=multiply(v,v2)
        b=multiply(multiply(v,v),v)
        _,_,C=coefficients(beta,kappa)
        for j,targets in enumerate([[(2,1,0,0),(1,0,1,1)],[(1,1,1,0),(0,0,2,1)]]):
            for k,z in enumerate(targets):
                self.assertAlmostEqual(C[j,k],r[j]*(2*beta*a[z]-kappa*b[z]),places=12)

    def test_odd_law_has_two_attracting_amplitudes(self):
        r,S,_=coefficients(0,1)
        self.assertTrue(np.all(r.real>0))
        np.testing.assert_allclose(S,[[3,6],[6,3]])
        self.assertTrue(np.all(margins(0,1)<0))
        self.assertLess(np.linalg.det(S),0)

    def test_quadratic_term_reverses_one_transverse_sign(self):
        _,S,_=coefficients(5.3,1)
        self.assertTrue(np.all(S.diagonal()>0))
        a,b=margins(5.3,1)
        self.assertLess(a,-1)
        self.assertGreater(b,.04)
        _,M0,_=coefficients(0,1)
        _,M1,_=coefficients(1,1)
        d=M1-M0
        x=(M0[0,1]-M0[1,1])/(d[1,1]-d[0,1])
        self.assertTrue(5<np.sqrt(x)<5.3)
        self.assertGreater(np.sqrt(-M0[0,0]/d[0,0]),5.3)
