import unittest

import numpy as np

from scripts.damping_probes import design,fixture,monic,poles,recover


class TestDampingProbes(unittest.TestCase):
    def invoke(self, M,C,K,angles,eta):
        return [poles(M,C+eta*np.outer(b,b),K)
                for b in np.column_stack((np.cos(angles),np.sin(angles)))]

    def test_four_poles_recover_without_pair_matching(self):
        M,C,K=fixture()
        for angles in [np.array([0,.5,1.5]), np.pi*np.arange(3)/3]:
            ps=self.invoke(M,C,K,angles,.17)
            found,res=recover(poles(M,C,K)[::-1],[p[[2,0,3,1]] for p in ps],angles,.17)
            np.testing.assert_allclose(found,[M,C,K],rtol=1e-11,atol=1e-11)
            self.assertLess(max(res.values()),1e-10)

    def test_repeated_and_crossing_poles_not_a_singularity_of_map(self):
        M=np.eye(2)
        C=np.zeros((2,2))
        K=4*np.eye(2)
        angles=np.pi*np.arange(3)/3
        # Exact repeated poles in the reference system.
        found,_=recover([2j,-2j,2j,-2j],self.invoke(M,C,K,angles,1.),angles,1.)
        np.testing.assert_allclose(found,[M,C,K],rtol=1e-12,atol=1e-12)

    def test_any_two_known_directions_congruence_counterexample(self):
        M,C,K=fixture()
        angles=np.array([.41,1.11])
        B=np.array([np.cos(angles),np.sin(angles)])
        S=(B@np.diag([1.,-1.])@np.linalg.inv(B)).T
        U,V,W=[S.T@X@S for X in (M,C,K)]
        self.assertGreater(np.max(np.abs(U-M)),.1)
        np.testing.assert_allclose(monic(poles(M,C,K)),monic(poles(U,V,W)),rtol=1e-12)
        ts=np.r_[angles,2.2]
        ps=self.invoke(M,C,K,ts,.17)
        qs=self.invoke(U,V,W,ts,.17)
        for p,q in zip(ps[:2],qs[:2]):
            np.testing.assert_allclose(monic(p),monic(q),rtol=1e-12)
        self.assertGreater(np.max(np.abs(monic(ps[2])-monic(qs[2]))),.005)
        with self.assertRaises(ValueError):
            recover(poles(M,C,K),ps[:2],angles,.17)

    def test_equal_angle_minimax_conditioning(self):
        A=design(np.pi*np.arange(3)/3)
        np.testing.assert_allclose(A.T@A,np.diag([3.,1.5,1.5]),atol=1e-15)
        rng=np.random.default_rng(90313)
        for X in rng.uniform(0,np.pi,(100,3)):
            self.assertLessEqual(np.linalg.svd(design(X),compute_uv=False)[-1]**2,1.5+1e-14)

    def test_stiffness_change_shows_as_nonzero_constant(self):
        M,C,K=fixture()
        a=np.pi*np.arange(3)/3
        ps=self.invoke(M,C,K,a,.17)
        b=np.array([np.cos(a[-1]),np.sin(a[-1])])
        ps[-1]=poles(M,C+.17*np.outer(b,b),K+np.eye(2)*.005)
        _,r=recover(poles(M,C,K),ps,a,.17)
        self.assertGreater(r["static_residual"],.02)

    def test_strong_rank_one_damping_keeps_only_one_oscillatory_pair(self):
        M,C,K=fixture()
        for theta in [0,np.pi/6,np.pi/3,np.pi/2]:
            b=np.array([np.cos(theta),np.sin(theta)])
            v=np.array([-b[1],b[0]])
            fast=-b@np.linalg.solve(M,b)
            slow=-np.linalg.det(K)/(v@K@v)
            constrained=max(np.roots([v@M@v,v@C@v,v@K@v]),key=lambda z:z.imag)
            base=poles(M,C+.17*np.outer(b,b),K)
            self.assertEqual(np.count_nonzero(abs(base.imag)>1e-9),4)
            errors=[]
            for eta in [1000.,2000.,4000.]:
                z=poles(M,C+eta*np.outer(b,b),K)
                re=np.sort(z[np.abs(z.imag)<1e-9].real)
                self.assertEqual(len(re),2)
                self.assertLess(re[1],0)
                root=max(z,key=lambda q:q.imag)
                errors.append(np.array([abs(re[0]/eta-fast),abs(eta*re[1]-slow),
                                        abs(root-constrained)]))
            for p,q in zip(errors,errors[1:]):
                self.assertTrue(np.all(q<.55*p))
            np.testing.assert_array_less(errors[-1],[1e-4,3e-3,1e-4])
