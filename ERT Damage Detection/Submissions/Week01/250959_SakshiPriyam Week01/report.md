A1 Answer-
In steady state charges does not accumulate in the bar. Acc to conserbation of charge , the divergence of current density is 0.
since the sides are insulated current can flow only in x dirn . SO, current density does not change eith position and is equal in both the layers.

A2 Answer-
At the interface between the two materials, voltage and current density remain continuous, whereas the electric field can change suddenly.
This happens because the two materials have different electrical conductivities.
as J is same in both and J=sigma E , sigma is the electrical conductivity.
so E2/E1 = sigma1/sigma2

 Part C: Fit and Explain

C1. Fit without offset
 I fitted the data without adding any constant offset. The values of conductivity obtained were:
sigma1 = 1.78855 S/m
sigma2 = 0.29272 S/m
The residual plot is saved in figures file

 C2. Residual analysis
From the residual plot, the points do not look completely random around zero. Many points before the interface are on the positive side. The residuals also seem larger than the measurement noise of 5 mV. This indicates that the model without an offset is not fitting the data very well.

C3. Fit with offset
Next, I included a constant offset in the model and fitted the data again. The results are:
sigma1 = 1.84628 S/m
sigma2 = 0.28175 S/m
v0 = -0.08234 V
Residual RMS = 0.005036 V
The new residual plot is also saved in figures file

After adding the offset, the residuals are much closer to zero. The residual RMS is about 5.036 mV, which is very close to the noise standard deviation of 5 mV. So, I think the model with offset is more suitable for this data.

C4. Scikit-learn comparison

I also fitted the data using scikit-learn's LinearRegression() with its default settings. Its result matched the fit with offset=True.
This is because LinearRegression() has fit_intercept=True by default. It automatically adds a constant intercept to the model. If we set fit_intercept=False, this automatic intercept would not be added.
