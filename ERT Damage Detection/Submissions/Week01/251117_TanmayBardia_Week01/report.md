# Week 1 Report — Least Squares on a Two-Layer Composite Bar

**ID:** `251117_TanmayBardia`  
**Data file:** `Assignments/Week01/data/251117_TanmayBardia.npz`  
**Parameters in data:** $n = 25$ probes, $d = 0.053\text{ m}$, $L = 0.1\text{ m}$, $A = 10^{-4}\text{ m}^2$, $I = 10^{-3}\text{ A}$ ($J = I/A = 10.0\text{ A/m}^2$), `noise_std` $= 0.005\text{ V}$ ($5.00\text{ mV}$).

---

## Part A: Physics

### A1. Why is the current density $J$ the same in both layers?
In steady state, charge does not accumulate anywhere inside the bar, so the continuity equation gives $\nabla \cdot \mathbf{J} = 0$. Because the lateral sides of the bar are insulated, current flows purely along the $x$-direction ($\mathbf{J} = J(x)\,\hat{\mathbf{x}}$), which simplifies $\nabla \cdot \mathbf{J} = 0$ to $\frac{dJ}{dx} = 0$. Hence $J$ is constant throughout both layers (and equals $I/A$).

### A2. Continuity and jump conditions at $x = d$
- **Continuous:** the electric potential $\varphi$ (a jump in $\varphi$ would require an infinite electric field $E = -d\varphi/dx$) and the normal current density $J$ (since charge cannot build up at the interface, $J_1 = J_2$).
- **Jumps:** the electric field $E$. From local Ohm's law $J = \sigma E$ and $J_1 = J_2$, we get $\sigma_1 E_1 = \sigma_2 E_2$, so:
  $$\frac{E_2}{E_1} = \frac{\sigma_1}{\sigma_2}.$$

---

## Part C: Fit and Explain

### C1. Two-parameter fit (`offset=False`)
Fitting `251117_TanmayBardia.npz` with `fit_bar(..., offset=False)` gives:
- $\sigma_1 = 1.067311\text{ S/m}$
- $\sigma_2 = 0.097838\text{ S/m}$

![2-parameter residuals](figures/residuals_2param.png)

For comparison, both fitted voltage curves are plotted against the measured probe voltages below:

![Voltage fits](figures/voltage_fit.png)

### C2. Reading the 2-parameter residual plot
The residuals in `figures/residuals_2param.png` are **not** random noise — they show a clear, systematic kinked pattern across the bar:
- In layer 1 ($x < d = 0.053\text{ m}$), the residuals drift steadily downward from $+8.45\text{ mV}$ at $x = 0.00675\text{ m}$ to $-15.13\text{ mV}$ at $x = 0.04243\text{ m}$, reaching a minimum of $-24.87\text{ mV}$ right around the interface at $x = 0.05303\text{ m}$.
- In layer 2 ($x > d$), the residuals climb steeply and monotonically from $-15.09\text{ mV}$ at $x = 0.05333\text{ m}$ up to $+39.70\text{ mV}$–$+44.15\text{ mV}$ near $x \approx 0.079\text{ m}$, peaking at $+68.72\text{ mV}$ at $x = 0.09385\text{ m}$ (closest to the grounded end $x = L = 0.1\text{ m}$).
- **Comparison with `noise_std`:** The 2-parameter residual RMS is **$26.16\text{ mV}$** ($0.026157\text{ V}$), which is more than **$5.2\times$** larger than `noise_std` ($5.00\text{ mV}$), and the largest residual ($+68.72\text{ mV}$) is nearly **$13.7\times$** `noise_std`. This proves the model is missing a physical term (a nonzero voltage offset at $x = L$).

### C3. Three-parameter fit (`offset=True`)
Adding the constant offset $v_0$ via `fit_bar(..., offset=True)` gives:
- $\sigma_1 = 1.026291\text{ S/m}$
- $\sigma_2 = 0.099789\text{ S/m}$
- $v_0 = 0.080719\text{ V}$ ($80.72\text{ mV}$)
- Residual RMS $= 0.004304\text{ V}$ ($4.30\text{ mV}$)
- Electric fields: $E_1 = J / \sigma_1 = 9.743823\text{ V/m}$, $E_2 = J / \sigma_2 = 100.211195\text{ V/m}$ (checking $E_2 / E_1 = 10.2846 = \sigma_1 / \sigma_2$).

![3-parameter residuals](figures/residuals_3param.png)

- **Comparison with `noise_std`:** The 3-parameter residual RMS ($4.30\text{ mV}$) closely matches `noise_std` ($5.00\text{ mV}$) — slightly below $5.00\text{ mV}$, as expected when fitting 3 parameters to 25 points ($\sqrt{22/25} \times 5.00\text{ mV} \approx 4.69\text{ mV}$). In `figures/residuals_3param.png`, the residuals scatter randomly between $-11.70\text{ mV}$ and $+6.78\text{ mV}$ around $0\text{ mV}$ with no trend across $x = d$.
- **Which model do I trust, and why?** I trust the **3-parameter offset model (`offset=True`)**. Its residuals look like zero-mean white noise whose RMS ($4.30\text{ mV}$) matches the known probe noise (`noise_std` $= 5.00\text{ mV}$), whereas the 2-parameter model forces $v(L) = 0$ despite a real $\sim 80.7\text{ mV}$ baseline offset, distorting the fitted conductivities (especially $\sigma_1$) and leaving structured errors up to $+68.7\text{ mV}$.

### C4. Comparison with `sklearn.linear_model.LinearRegression()`
Running `LinearRegression().fit(A2, v)` with default settings on `A2 = design_matrix(x, d, L, J, offset=False)` produces:
- $\sigma_{1,\text{sklearn}} = 1.026291\text{ S/m}$
- $\sigma_{2,\text{sklearn}} = 0.099789\text{ S/m}$
- `reg.intercept_` $= 0.080719\text{ V}$

This agrees to machine precision ($\sim 10^{-14}$–$10^{-17}$) with the **3-parameter (`offset=True`)** fit, *not* the 2-parameter fit.  
**Why:** In scikit-learn, `LinearRegression()` has `fit_intercept=True` by default, so it automatically fits an additive constant intercept (`v0`) even when the input matrix `A2` does not contain a column of ones. Passing `LinearRegression(fit_intercept=False)` would be required to reproduce the 2-parameter `offset=False` fit.

---

## Part D: Predict, Then Check

- **Prediction (committed in `predictions.md` before writing simulation code):** If the probe noise doubled, the spread (standard deviation) of $\hat{\sigma}_1$ would **double** (grow by a factor of **2**), because $\hat{\theta}$ in linear least squares scales linearly with the measurement noise and for small noise $\delta\sigma_1 \approx -\delta\rho_1/\rho_1^2$.
- **Simulation check (500 synthetic datasets per noise level, using the 3-parameter offset fit as the truth, `np.random.default_rng(0)`):**
  - At $1\times$ `noise_std` ($5.00\text{ mV}$): $\operatorname{Std}(\hat{\sigma}_1) = 0.006789\text{ S/m}$
  - At $2\times$ `noise_std` ($10.00\text{ mV}$): $\operatorname{Std}(\hat{\sigma}_1) = 0.014657\text{ S/m}$
  - Measured ratio: $0.014657 / 0.006789 = \mathbf{2.16}$

![Part D simulation spread](figures/partd_sigma1_spread.png)

- **Comparison & what I learned:** The simulation confirms the prediction closely — doubling the probe noise approximately doubled the spread of $\hat{\sigma}_1$ ($2.16\times$ vs. the predicted $2.00\times$). The small excess above $2.00$ comes primarily from Monte Carlo sampling variability across $500$ finite trials (each sample standard deviation has a relative uncertainty of $\sim 1/\sqrt{2 \times 500} \approx 3.2\%$, so the ratio of two independent runs can easily vary by $\sim 5$–$10\%$), since at $2\times$ noise the relative spread in $\hat{\sigma}_1$ is still only $\sim 1.4\%$ and nonlinear $1/\hat{\rho}_1$ distortion is tiny.

---

## Part E: AI Use and Hygiene

- **How AI was used:** Used an AI coding assistant to review the steady-state 1D physics derivations (Part A), implement the four least-squares functions in `week01.py`, write the reproducible analysis and plotting script `run_analysis.py`, generate `answers.json`, and structure `report.md`.
- **What went wrong / had to be fixed:** Running the initial environment check hit `ModuleNotFoundError: No module named 'sklearn'` in the default system `python3` environment even though `numpy` and `matplotlib` were present, so `scikit-learn` had to be installed via `pip` before running Part C4. In addition, the git workflow had to be structured explicitly so `predictions.md` was committed on `week1/tanmay-least-squares` *before* writing or running `run_analysis.py` for Part D.
