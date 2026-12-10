# Week 1 Predictions (Part D)

**Question:** If the probe noise doubled, how would the spread of your estimate of $\sigma_1$ change?

**Prediction:** The spread (standard deviation) of $\hat{\sigma}_1$ would **double** (grow by a factor of **2**).

**Reasoning:**
- In linear least squares $\hat{\theta} = (A^\top A)^{-1} A^\top v$, the parameter estimate $\hat{\theta} = [\hat{\rho}_1, \hat{\rho}_2, \hat{v}_0]^\top$ is a linear function of the measurements $v$. When the probe noise standard deviation doubles, the standard deviation of $\hat{\rho}_1$ doubles because $\operatorname{Cov}(\hat{\theta}) = \sigma_{\text{noise}}^2 (A^\top A)^{-1}$.
- Since $\hat{\sigma}_1 = 1 / \hat{\rho}_1$, by first-order error propagation ($\delta \sigma_1 \approx -\delta \rho_1 / \rho_1^2$), as long as the noise is small relative to $\rho_1$, the spread of $\hat{\sigma}_1$ also scales linearly with the probe noise and therefore grows by a factor of 2.
