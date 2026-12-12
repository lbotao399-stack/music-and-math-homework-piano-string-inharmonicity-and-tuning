"""Independent first-variation check: Richardson difference of the flow map."""
import numpy as np

from scripts.bow_finite_stability import integrate, one


def main():
    probes = ((0,5.3,.006),(0,5.3,.012),(1,5.0,.0048),(1,5.3,.0048))
    for j,beta,A in probes:
        x,T,eps,ref = one(j,beta,A,5e-14,96,orbit=True)

        def difference(h):
            return np.column_stack([
                (integrate(x+h*u,T,beta,eps,5e-14,slices=96) -
                 integrate(x-h*u,T,beta,eps,5e-14,slices=96))/(2*h)
                for u in np.eye(4)])

        J = (4*difference(A*5e-4)-difference(A*1e-3))/3
        rates = lambda M: np.sort(np.log(np.abs(np.linalg.eigvals(M)))/T)
        err = np.max(np.abs(rates(ref)-rates(J)))
        assert err < 1e-8, (j,beta,A,err)
        print(f"branch={j+1}, beta={beta}, A={A}, exponent error={err:.3g}")


if __name__ == "__main__":
    main()
