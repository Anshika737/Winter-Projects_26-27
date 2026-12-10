# Week 01 — Least Squares on a Two-Layer Composite Bar

## A. Physics

### A1. Current density continuity

Under steady-state conditions, charge conservation gives:

`∇ · J = 0`

For one-dimensional current flow along the bar:

`dJ/dx = 0`

Therefore, current density is constant along the bar. Since the cross-sectional area is constant, the same current passes through both conducting layers.

`J1 = J2 = J = I/A`

For my dataset, the current density is:

`J = 20.0 A/m²`

### A2. Continuity and Jump at x = d

- **Continuous across x = d:** Voltage φ(x) and current density J are continuous at the interface between the two layers.

  The voltage formula is:

  `φ(x) = Jρ1 max(d − x, 0) + Jρ2 [L − max(x, d)]`

  - **For x < d:**

    `lim(x→d−) φ(x) = Jρ1(d − d) + Jρ2(L − d)`

    `= Jρ2(L − d)`

  - **For x > d:**

    `lim(x→d+) φ(x) = Jρ1(0) + Jρ2(L − d)`

    `= Jρ2(L − d)`

  - **At x = d:**

    `φ(d) = Jρ2(L − d)`

    Both left-hand and right-hand limits are equal to φ(d). Hence, the voltage φ(x) is continuous at x = d.

- **Jump across x = d:** The electric field E(x) jumps at the interface because conductivity changes from σ1 to σ2, while current density J stays constant.

- **Ratio E2/E1:** Using `E = J/σ` (from `J = σE`),

  `E2/E1 = (J/σ2)/(J/σ1) = σ1/σ2`

## B. Implementation

I implemented the four required functions in `week01.py`.

### B1. design_matrix

This function constructs the design matrix for the two-layer composite bar. The first column represents the contribution from the first layer, and the second column represents the contribution from the second layer. When `offset=True`, a third column containing ones is added to fit a constant voltage offset.

### B2. solve_normal

This function calculates the least-squares solution using the normal equations:

`theta = (A.T @ A)^(-1) @ A.T @ b`

I used `numpy.linalg.solve` to solve the resulting system.

### B3. solve_lstsq

This function calculates the least-squares solution using `numpy.linalg.lstsq` with `rcond=None`. This method is generally more numerically stable than explicitly solving the normal equations.

### B4. fit_bar

This function calculates current density from current and area, constructs the design matrix, and obtains the fitted parameters.

The fitted resistivities are converted into conductivities using:

`sigma1 = 1/rho1`

`sigma2 = 1/rho2`

It also returns the fitted voltage offset when the offset is included.

## C. Fit and explain

The current density and measurement noise standard deviation from my dataset are:

`J = 20.0 A/m²`

`Noise standard deviation = 0.005 V`

### C1. Two-parameter fit

First, I fitted the model without a constant voltage offset.

The fitted conductivities were:

| Parameter | Result |
|---|---:|
| sigma1 | 1.5668939146 S/m |
| sigma2 | 0.0711765974 S/m |
| v0 | 0 V |

The residual RMS was:

`RMS = 0.0493102840 V`

This is approximately 49.31 mV, which is much larger than the stated measurement noise of 5 mV.

This indicates that the two-parameter model does not explain the measurements as well as expected from the measurement noise. A constant voltage offset may be present, but the two-parameter model does not account for it.

The residual plot is saved as `figures/residuals_2param.png`.

### C2. Three-parameter fit

Next, I included a constant voltage offset in the model.

The fitted parameters were:

| Parameter | Result |
|---|---:|
| sigma1 | 1.7141359040 S/m |
| sigma2 | 0.0702294700 S/m |
| v0 | -0.1324104754 V |

The residual RMS was:

`RMS = 0.0039839227 V`

This is approximately 3.984 mV, which is close to the measurement noise standard deviation of 5 mV.

Including the voltage offset greatly reduced the residual RMS. This suggests that the three-parameter model describes the measurements much better than the two-parameter model.

The residual plot is saved as `figures/residuals_3param.png`.

### C3. Comparison with scikit-learn

I also used scikit-learn's `LinearRegression` with its default setting, `fit_intercept=True`.

The results were:

| Parameter | My three-parameter fit | scikit-learn |
|---|---:|---:|
| sigma1 (S/m) | 1.7141359040 | 1.7141359040 |
| sigma2 (S/m) | 0.0702294700 | 0.0702294700 |
| Intercept (V) | -0.1324104754 | -0.1324104754 |

The two methods give practically identical results.

This agreement occurs because scikit-learn's default `fit_intercept=True` fits a constant intercept automatically. This is equivalent to including a column of ones in the design matrix.

### C4. Electric field calculations

Using the three-parameter fit, the electric field in each layer is calculated using:

`E = J/sigma`

For the first layer:

`E1 = 20.0/1.7141359040 = 11.6676862977 V/m`

For the second layer:

`E2 = 20.0/0.0702294700 = 284.7807337777 V/m`

The electric field is much larger in the second layer because its conductivity is lower.

## D. Predict, then check

I predicted that doubling the measurement noise would approximately double the spread in the estimated conductivity sigma1.

I tested this using 500 simulated datasets at each noise level, using the three-parameter fit. The fitted three-parameter model was used as the underlying model, and independent Gaussian noise was added to generate the simulated datasets.

The results were:

| Probe noise standard deviation | Estimated sigma1 spread (S/m) |
|---|---:|
| 0.005 V | 0.012992 |
| 0.010 V | 0.025862 |

The ratio of the two spreads is approximately:

`0.025862/0.012992 = 1.99`

Therefore, the spread approximately doubled when the measurement noise doubled. This agrees with my prediction and shows that greater measurement noise produces greater uncertainty in the estimated conductivity.

The ratio is close to, but not exactly, two because the simulation uses a finite number of random datasets and conductivity is calculated as the reciprocal of resistivity.

## E. AI use and hygiene

I used ChatGPT to help understand the assignment, clarify the physics and least-squares method, debug my Python implementation, and interpret the numerical results.

I reviewed the suggested code, ran the scripts myself, and checked the numerical outputs against my own dataset. I used AI assistance as a learning aid while completing and checking the work.

## Reproduction

The analysis was performed using Python with NumPy, Matplotlib, and scikit-learn.

The script `analysis.py` loads my assigned dataset, performs the two-parameter and three-parameter fits, generates the residual plots, compares the results with scikit-learn, calculates the electric fields, and runs the Monte Carlo simulation.

The implementation of the required functions is provided in `week01.py`.
