"""Reconstruct a symmetric two-coordinate pencil from finite damping pole shifts."""

import numpy as np


def monic(poles):
    p = np.asarray(poles, dtype=complex)
    if p.shape != (4,) or not np.all(np.isfinite(p)):
        raise ValueError("four finite poles, with multiplicities, are required")
    # Order-invariant except for normal floating roundoff.
    result = np.poly(p)
    scale = max(1., float(np.max(np.abs(result.real))))
    if np.max(np.abs(result.imag)) > 2e-10*scale:
        raise ValueError("poles are not conjugate-closed")
    return result.real


def design(angles):
    x = 2*np.asarray(angles, dtype=float)
    return np.column_stack((np.ones_like(x), np.cos(x), np.sin(x)))


def recover(baseline, intervened, angles, eta):
    """Return (M,C,K), relative coefficient consistency diagnostics."""
    A = design(angles)
    if len(A) != len(intervened) or np.linalg.matrix_rank(A) != 3:
        raise ValueError("provide at least three distinct probe lines")
    if not np.isfinite(eta) or eta <= 0:
        raise ValueError("eta must be a known positive damping amplitude")
    p0 = monic(baseline)
    diff = np.array([monic(p) - p0 for p in intervened])
    # Strip equal leading terms and the fitted coefficient of lambda^0.
    # The stripped constant is retained as a model adequacy diagnostic.
    Q = diff[:, 1:4]/eta
    u,v,w = np.linalg.lstsq(A,Q,rcond=None)[0]
    # q_b = u + v cos(2 theta) + w sin(2 theta);
    # for the direct pencil divided by det M, the adjugate swaps diagonal entries.
    H = np.array([[[a-b,-c],[-c,a+b]] for a,b,c in zip(u,v,w)])
    if min(np.linalg.eigvalsh(H[0])) <= 0:
        raise ValueError("inferred normalized mass is not positive definite")
    M,C,K = H/np.linalg.det(H[0])
    pred = np.polysub(np.polymul(H[:,0,0],H[:,1,1]),
                      np.polymul(H[:,0,1],H[:,1,0]))/np.linalg.det(H[0])
    return (M,C,K), {
        "static_residual":float(np.max(np.abs(diff[:,4]))),
        "probe_residual":float(np.max(np.abs(A@np.array([u,v,w])-Q))),
        "baseline_residual":float(np.max(np.abs(pred-p0))),
    }


def poles(M, C, K):
    """Independent first-order linearization, not a determinant evaluator."""
    Z=np.zeros((2,2))
    B=np.block([[Z,np.eye(2)],[-np.linalg.solve(M,K),-np.linalg.solve(M,C)]])
    return np.linalg.eigvals(B)


def fixture():
    M=np.array([[2.,.2],[.2,1.5]])
    C=np.array([[.6,.12],[.12,.5]])
    K=np.array([[10.,1.4],[1.4,13.]])
    return M,C,K


def demo():
    M,C,K=fixture()
    eta=.17
    angles=np.pi*np.arange(3)/3
    p0=poles(M,C,K)
    samples=[]
    for t in angles:
        b=np.array([np.cos(t),np.sin(t)])
        samples.append(poles(M,C+eta*np.outer(b,b),K))
    X,R=recover(p0,samples,angles,eta)
    print("max entry error",np.max(np.abs(np.array(X)-np.array((M,C,K)))))
    print("reconstruction residuals",R)
    print("probe singular values",np.linalg.svd(design(angles),compute_uv=False))


if __name__ == "__main__":
    demo()
