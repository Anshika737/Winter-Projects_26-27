# Week 01 — Least Squares on a Two-Layer Composite Bar

## A. Physics

**A1. Current density continuity**

Under steady-state conditions, charge conservation gives

\[
\nabla \cdot \mathbf{J}=0.
\]

For one-dimensional current flow along the bar, this becomes

\[
\frac{dJ}{dx}=0.
\]

Therefore, the current density is constant along the bar. Since the cross-sectional area is constant, the same current passes through both conducting layers:

\[
J_1=J_2=J=\frac{I}{A}.
\]

For my dataset, the current density is \(J=20.0\ \mathrm{A/m^2}\).

**A2. Interface conditions**

At the interface between the two materials, electric potential and normal current density are continuous, assuming an ideal interface with no additional contact resistance.

The electric field does not necessarily remain continuous because it depends on conductivity:

\[
J=\sigma E.
\]

Since the current density is the same in both layers, the electric field can change when the conductivity changes. In particular,

\[
\frac{E_2}{E_1}=\frac{\sigma_1}{\sigma_2}.
\]

## B. Implementation

I implemented the four required functions in `week01.py`.

**B1. `design_matrix`**

This function constructs the design matrix for the two-layer composite bar. The first column represents the contribution from the first layer, and the second column represents the contribution from the second layer. When `offset=True`, a third column containing ones is added to fit a constant voltage offset.

**B2. `solve_normal`**

This function calculates the least-squares solution using the normal equations:

\[
\theta=(A^TA)^{-1}A^Tb.
\]

I used `numpy.linalg.solve` to solve the resulting system.

**B3. `solve_lstsq`**

This function calculates the least-squares solution using `numpy.linalg.lstsq` with `rcond=None`. This is generally more numerically stable than explicitly solving the normal equations.

**B4. `fit_bar`**

This function calculates current density from current and area, constructs the design matrix, and obtains the fitted parameters. It converts resistivity into conductivity using

\[
\sigma_i=\frac{1}{\rho_i}.
\]

It also returns the fitted voltage offset when the offset is included.

## C. Fit and explain

The current density and measurement noise standard deviation from my dataset are:

\[
J=20.0\ \mathrm{A/m^2}
\]

\[
\sigma_{\mathrm{noise}}=0.005\ \mathrm{V}.
\]

**C1. Two-parameter fit**

First, I fitted the model without a constant voltage offset.

The fitted conductivities were:

| Parameter | Result |
|---|---:|
| \(\sigma_1\) | 1.5668939146 S/m |
| \(\sigma_2\) | 0.0711765974 S/m |
| \(v_0\) | 0 V |

The residual RMS was

\[
\mathrm{RMS}=0.0493102840\ \mathrm{V}.
\]

This is approximately 49.31 mV, which is much larger than the stated measurement noise of 5 mV.

This indicates that the two-parameter model does not explain the measurements as well as expected from the measurement noise. A constant voltage offset may be present, but the two-parameter model does not account for it.

The residual plot is saved as `figures/residuals_2param.png`.

**C2. Three-parameter fit**

Next, I included a constant voltage offset in the model.

The fitted parameters were:

| Parameter | Result |
|---|---:|
| \(\sigma_1\) | 1.7141359040 S/m |
| \(\sigma_2\) | 0.0702294700 S/m |
| \(v_0\) | -0.1324104754 V |

The residual RMS was

\[
\mathrm{RMS}=0.0039839227\ \mathrm{V}.
\]

This is approximately 3.984 mV, which is close to the measurement noise standard deviation of 5 mV.

Including the voltage offset greatly reduced the residual RMS. This suggests that the three-parameter model describes the measurements much better than the two-parameter model.

The residual plot is saved as `figures/residuals_3param.png`.

**C3. Comparison with scikit-learn**

I also used scikit-learn's `LinearRegression` with its default setting, `fit_intercept=True`.

The results were:

| Parameter | My three-parameter fit | scikit-learn |
|---|---:|---:|
| \(\sigma_1\) (S/m) | 1.7141359040 | 1.7141359040 |
| \(\sigma_2\) (S/m) | 0.0702294700 | 0.0702294700 |
| Intercept (V) | -0.1324104754 | -0.1324104754 |

The two methods give practically identical results.

This agreement occurs because scikit-learn's default `fit_intercept=True` fits a constant intercept automatically. This is equivalent to including a column of ones in the design matrix.

**C4. Electric field calculations**

Using the three-parameter fit, the electric field in each layer is calculated using

\[
E_i=\frac{J}{\sigma_i}.
\]

For the first layer:

\[
E_1=\frac{20.0}{1.7141359040}
=11.6676862977\ \mathrm{V/m}.
\]

For the second layer:

\[
E_2=\frac{20.0}{0.0702294700}
=284.7807337777\ \mathrm{V/m}.
\]

The electric field is much larger in the second layer because its conductivity is lower.

## D. Predict, then check

I predicted that doubling the measurement noise would approximately double the spread in the estimated conductivity \(\sigma_1\).

I tested this using 500 simulated datasets at each noise level, using the three-parameter fit. The fitted three-parameter model was used as the underlying model, and independent Gaussian noise was added to generate the simulated datasets.

The results were:

| Probe noise standard deviation | Estimated \(\sigma_1\) spread (S/m) |
|---|---:|
| 0.005 V | 0.012992 |
| 0.010 V | 0.025862 |

The ratio of the two spreads is approximately

\[
\frac{0.025862}{0.012992}\approx1.99.
\]

Therefore, the spread approximately doubled when the measurement noise doubled. This agrees with my prediction and shows that greater measurement noise produces greater uncertainty in the estimated conductivity.

The ratio is close to, but not exactly, two because the simulation uses a finite number of random datasets and conductivity is calculated as the reciprocal of resistivity.

## E. AI use and hygiene

I used ChatGPT to help understand the assignment, clarify the physics and least-squares method, debug my Python implementation, and interpret the numerical results.

I reviewed the suggested code, ran the scripts myself, and checked the numerical outputs against my own dataset. I used AI assistance as a learning aid while completing and checking the work.

## Reproduction

The analysis was performed using Python with NumPy, Matplotlib, and scikit-learn.

The script `analysis.py` loads my assigned dataset, performs the two-parameter and three-parameter fits, generates the residual plots, compares the results with scikit-learn, calculates the electric fields, and runs the Monte Carlo simulation.

The implementation of the required functions is provided in `week01.py`.
