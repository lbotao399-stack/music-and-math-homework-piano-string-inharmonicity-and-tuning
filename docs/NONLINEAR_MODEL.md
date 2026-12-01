# Nonlinear stiff-string model: amplitude-dependent pitch

**Scope.** This is a controlled simulation of one isolated, uniform, single-polarization steel wire with pinned ends and fixed end-to-end distance. It is neither a fit nor a description of a specific piano or recording. The exact results below are for the model, while the discretization checks are numerical. Wires with nonuniform cross sections, wound bass strings, multiple unison strings, the bridge, the soundboard, dynamic longitudinal waves, and finite-time felt contact can behave differently.

## Model and assumptions

Let \(y(x,t)\) be transverse displacement (m), \(x\in[0,L]\), \(\mu=\rho A\) mass per unit length, \(T>0\) initial tension, \(E\) Young's modulus, and \(I\) the geometric second moment. For a round wire of radius \(r\), \(A=\pi r^2\), \(I=\pi r^4/4\). Small slopes give geometric elongation \(\Delta L=\frac12\int_0^L y_x^2\,dx\) to leading order. Eliminating the longitudinal strain *quasistatically* makes the tension increment spatially uniform, \(\Delta T=EA\Delta L/L\). The Galerkin code solves the resulting Kirchhoff–Woinowsky–Krieger model:

\[
 \mu y_{tt} + 2\gamma\mu y_t + EI y_{xxxx}
 - \left(T + \frac{EA}{2L}\int_0^L y_x^2\,dx\right)y_{xx}=0,
 \quad y=y_{xx}=0\ \text{at }x=0,L.
\]

Here \(\gamma\) in \(\mathrm{s}^{-1}\) is an optional, mode-independent damping control. It is not a calibrated piano damping law. The reduction neglects longitudinal inertia, nonlinear bending and higher slopes; its small-slope premise does not itself justify disregarding coupled longitudinal resonances.

Multiplication by \(y_t\) and integration by parts gives the mechanical energy and balance
\[
 {\cal H}=\frac12\int_0^L [\mu y_t^2+T y_x^2+EI y_{xx}^2]\,dx
 + \frac{EA}{8L}\left(\int_0^L y_x^2\,dx\right)^2,
 \qquad \dot{\cal H}=-2\gamma\mu\int_0^L y_t^2\,dx.
\]
The boundaries remove both bending boundary terms. In the nonsingular case \(T>0\), this positive energy also rules out finite-time blow-up of a fixed finite-mode ODE.

## Exactly solvable one-mode benchmark

Write \(y=\sum_{n=1}^N q_n\sin(k_n x)\), \(k_n=n\pi/L\). Orthogonality gives
\[
 \Delta T=\frac{EA}{4}\sum_n k_n^2q_n^2,\quad
 \ddot q_n+2\gamma\dot q_n+\left[\omega_n^2+\frac{k_n^2}{\mu}\Delta T\right]q_n=0,\quad
 \omega_n^2=(Tk_n^2+EI k_n^4)/\mu .
\]
Each unseeded mode stays zero by uniqueness. Different occupied modes are coupled through the time-dependent tension; spatial mode creation from exactly zero does **not** occur within this eliminated model. Time spectra can still contain harmonics and mixing sidebands.

For one undamped mode, maximum displacement \(a\) gives the hardening Duffing oscillator with \(\alpha_n=E k_n^4/(4\rho)\). By conservation of scalar energy, substituting \(q=a\sin\theta\) in the quarter-period integral yields the exact frequency
\[
 f_n(a)=\frac{\sqrt{\omega_n^2+\alpha_n a^2}}
 {4K\!\left(\alpha_n a^2/[2(\omega_n^2+\alpha_n a^2)]\right)},
 \qquad K(m)=\int_0^{\pi/2}(1-m\sin^2\theta)^{-1/2}d\theta .
\]
The parameter is \(m\), not the elliptic modulus \(\sqrt m\). Setting \(p=\alpha_n a^2/\omega_n^2\), expansion of the integrand and prefactor gives \(f_n(a)/f_n(0)=1+3p/8-21p^2/256+O(p^3)\); the leading shift is \((1200/\ln 2)(3p/8)\) cents. For \(a>0\), the same quarter-period integrand is proportional to \([1+\tfrac{p}{2}(1+\sin^2\theta)]^{-1/2}\), proving strict hardening directly. The amplitude correction is distinct from linear stiffness inharmonicity \(f_n(0)/(n f_1(0))=\sqrt{(1+Bn^2)/(1+B)}\), where \(B=EI\pi^2/(TL^2)\).

## Reproduction and findings

    python scripts/nonlinear_string.py
    python -m unittest discover -s tests -p 'test_nonlinear_string.py'

![Four-panel model experiment: exact backbone, time-dependent tension, convergence, and damped energy balance](../figures/nonlinear-string.svg)

| Quantity | Prescribed value |
| --- | ---: |
| \(L\) | 0.680 m |
| \(r\) | 0.500 mm |
| \(T\) | 650 N |
| \(E\) | 200 GPa |
| \(\rho\) | 7850 kg/m³ |
| Linear \(f_1\) | 238.785523 Hz |
| Linear \(B\) | 0.000322380 |

- **Hardening:** pure mode 1 reaches a one-cent shift at \(a\approx1.09345\) mm peak displacement. Across 0.1–4 mm, same-direction zero-crossing periods from DOP853 agree with the exact backbone within \(2.40\times10^{-8}\) cents. This range is a controlled amplitude sweep, not the measured displacement range of real hammers.
- **Multimode kick:** initial displacement is zero and initial velocity is the pinned heat-kernel regularization of a point kick at \(x_h=0.18L\), with width parameter \(\sigma=40\) mm. Its exact \(n\)-th coefficient is \(2J(\mu L)^{-1}\sin(k_n x_h)e^{-k_n^2\sigma^2/2}\) with point-impulse scale \(J=0.004\,\mathrm{N\,s}\). Since the kernel is not globally normalized near the ends, \(J\) is the scale before regularization, not a claim about integrated hammer force. This width is a modal low-pass control, not literal felt-contact width. The 24-mode run peaks at approximately \(2.60\) N added tension. The CSV's “instantaneous coefficient shift” refers only to the square root of the coefficient of \(q_1\); it is **not** a measured oscillation frequency, psychoacoustic pitch estimate, or STFT ridge.
- **Convergence:** over the sampled 24 ms, maximum \(q_1\) errors relative to the tight 24-mode run are about 3.98, 0.832, 0.0448, 0.000156 µm at \(N=4,8,12,16\) respectively. The tolerance sweep distinguishes mode truncation from time-integration error; the reference is numerical, not a certified continuum enclosure. With constant \(\gamma=15\,\mathrm{s}^{-1}\), mechanical energy plus accumulated dissipation closes to \(4.8\times10^{-12}\) relative. A small energy residual alone cannot guarantee modal accuracy.

The tables are [backbone](../data/nonlinear-backbone.csv), [convergence](../data/nonlinear-convergence.csv), and [kick](../data/nonlinear-kick.csv). For comparison with a real instrument, measure \(L,r,T\), hammer impulse and contact duration, and the displacement-dependent pitch under several controlled dynamics. Recordings without a displacement calibration cannot measure the amplitude threshold by themselves.

## Primary references and extensions

- [Bank and Sujbert, *Generation of longitudinal vibrations in piano strings: from physics to sound synthesis*, JASA 117, 2268–2278 (2005)](https://doi.org/10.1121/1.1868212): primary piano-string study with dynamic longitudinal motion and comparisons to measurements. The present single-field model cannot reproduce its longitudinal phantom-partial mechanism.
- [Bank and Sujbert, *Efficient Modeling Strategies for the Geometric Nonlinearities of Musical Instrument Strings*, Forum Acusticum (2005)](https://dsp.mit.bme.hu/userfiles/publikaciok/bank_fa05.pdf): distinguishes uniform tension/pitch glide from longitudinal excitation and discusses competing approximations.
- [Battisti, Berchio, Ferrero, and Gazzola, *Energy transfer between modes in a nonlinear beam equation*](https://arxiv.org/abs/1703.06502): mathematical study of modal transfer/stability in a nonlocal extensible-beam model.
