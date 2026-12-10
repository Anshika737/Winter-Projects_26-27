"""Analysis script for Week 1 assignment (Parts C and D).

Runs all fits on 251117_TanmayBardia.npz, generates plots in figures/,
runs the Part D Monte Carlo noise-doubling check, and writes answers.json.
"""
import json
from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import LinearRegression

from week01 import design_matrix, fit_bar


def main():
    sub_dir = Path(__file__).resolve().parent
    fig_dir = sub_dir / "figures"
    fig_dir.mkdir(exist_ok=True)

    data_path = (
        sub_dir.parents[2]
        / "Assignments"
        / "Week01"
        / "data"
        / "251117_TanmayBardia.npz"
    )
    D = np.load(data_path)
    x = D["x"]
    v = D["v"]
    d = float(D["d"])
    L = float(D["L"])
    area = float(D["area"])
    current = float(D["current"])
    noise_std = float(D["noise_std"])
    J = current / area

    print(f"Loaded {data_path.name}: n={len(x)}, d={d} m, L={L} m, area={area} m^2, I={current} A, J={J} A/m^2, noise_std={noise_std} V ({noise_std*1e3:.2f} mV)")

    # --- Part C1 & C2: Fit without offset (2-parameter) ---
    fit2 = fit_bar(x, v, d, L, current, area, offset=False)
    A2 = design_matrix(x, d, L, J, offset=False)
    theta2 = np.array([1.0 / fit2["sigma1"], 1.0 / fit2["sigma2"]])
    v_hat2 = A2 @ theta2
    res2 = v - v_hat2
    rms2 = float(np.sqrt(np.mean(res2 ** 2)))

    print("\n--- Part C1/C2: 2-param fit (offset=False) ---")
    print(f"sigma1_2param = {fit2['sigma1']:.6f} S/m")
    print(f"sigma2_2param = {fit2['sigma2']:.6f} S/m")
    print(f"residual RMS  = {rms2:.6f} V ({rms2*1e3:.3f} mV), noise_std = {noise_std*1e3:.3f} mV")
    print(f"residuals [mV]: min={res2.min()*1e3:.3f}, max={res2.max()*1e3:.3f}, mean={res2.mean()*1e3:.3f}")
    order = np.argsort(x)
    for xi, vi, vh2i, r2i in zip(x[order], v[order], v_hat2[order], res2[order]):
        print(f"  x={xi:.5f} m: v={vi:.4f} V, v_hat2={vh2i:.4f} V, res={r2i*1e3:+.3f} mV")

    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    ax.axhline(0.0, color="gray", linestyle="--", linewidth=1)
    ax.axvline(d, color="tab:red", linestyle="--", linewidth=1.5, label=f"Interface x = d = {d:.3f} m")
    ax.axhspan(-noise_std * 1e3, noise_std * 1e3, color="gray", alpha=0.15, label=f"±noise_std (±{noise_std*1e3:.1f} mV)")
    ax.scatter(x, res2 * 1e3, color="tab:blue", zorder=3, label="Residuals ($v_i - \\hat{v}_i$)")
    ax.set_xlabel("Position $x$ [m]")
    ax.set_ylabel("Residual $v_i - \\hat{v}_i$ [mV]")
    ax.set_title(f"Part C1: 2-Parameter Fit Residuals (offset=False), RMS = {rms2*1e3:.2f} mV")
    ax.legend(loc="best", fontsize=9)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(fig_dir / "residuals_2param.png", dpi=180)
    plt.close(fig)

    # --- Part C3: Fit with offset (3-parameter) ---
    fit3 = fit_bar(x, v, d, L, current, area, offset=True)
    A3 = design_matrix(x, d, L, J, offset=True)
    theta3 = np.array([1.0 / fit3["sigma1"], 1.0 / fit3["sigma2"], fit3["v0"]])
    v_hat3 = A3 @ theta3
    res3 = v - v_hat3
    rms3 = float(np.sqrt(np.mean(res3 ** 2)))

    E1 = J / fit3["sigma1"]
    E2 = J / fit3["sigma2"]

    print("\n--- Part C3: 3-param fit (offset=True) ---")
    print(f"sigma1 = {fit3['sigma1']:.6f} S/m")
    print(f"sigma2 = {fit3['sigma2']:.6f} S/m")
    print(f"v0     = {fit3['v0']:.6f} V ({fit3['v0']*1e3:.3f} mV)")
    print(f"residual_rms_3param = {rms3:.6f} V ({rms3*1e3:.3f} mV), noise_std = {noise_std*1e3:.3f} mV")
    print(f"residuals [mV]: min={res3.min()*1e3:.3f}, max={res3.max()*1e3:.3f}, mean={res3.mean()*1e3:.3e}")
    print(f"E1 = {E1:.6f} V/m, E2 = {E2:.6f} V/m, E2/E1 = {E2/E1:.6f}, sigma1/sigma2 = {fit3['sigma1']/fit3['sigma2']:.6f}")

    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    ax.axhline(0.0, color="gray", linestyle="--", linewidth=1)
    ax.axvline(d, color="tab:red", linestyle="--", linewidth=1.5, label=f"Interface x = d = {d:.3f} m")
    ax.axhspan(-noise_std * 1e3, noise_std * 1e3, color="gray", alpha=0.15, label=f"±noise_std (±{noise_std*1e3:.1f} mV)")
    ax.scatter(x, res3 * 1e3, color="tab:green", zorder=3, label="Residuals ($v_i - \\hat{v}_i$)")
    ax.set_xlabel("Position $x$ [m]")
    ax.set_ylabel("Residual $v_i - \\hat{v}_i$ [mV]")
    ax.set_title(f"Part C3: 3-Parameter Fit Residuals (offset=True), RMS = {rms3*1e3:.2f} mV")
    ax.legend(loc="best", fontsize=9)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(fig_dir / "residuals_3param.png", dpi=180)
    plt.close(fig)

    # Plot voltage data and both fitted curves
    x_grid = np.linspace(0.0, L, 200)
    v_grid2 = design_matrix(x_grid, d, L, J, offset=False) @ theta2
    v_grid3 = design_matrix(x_grid, d, L, J, offset=True) @ theta3
    fig, ax = plt.subplots(figsize=(7.5, 4.4))
    ax.axvline(d, color="tab:red", linestyle="--", linewidth=1.3, label=f"Interface x = d = {d:.3f} m")
    ax.scatter(x, v, color="black", s=28, zorder=4, label="Measured voltages")
    ax.plot(x_grid, v_grid2, color="tab:blue", linestyle="--", linewidth=1.8, label="2-param fit (offset=False)")
    ax.plot(x_grid, v_grid3, color="tab:green", linewidth=2.0, label="3-param fit (offset=True)")
    ax.set_xlabel("Position $x$ [m]")
    ax.set_ylabel("Voltage $v$ [V]")
    ax.set_title("Measured Probe Voltages vs. 2-Parameter and 3-Parameter Fits")
    ax.legend(loc="best", fontsize=9)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(fig_dir / "voltage_fit.png", dpi=180)
    plt.close(fig)

    # --- Part C4: scikit-learn LinearRegression() with default settings ---
    reg = LinearRegression().fit(A2, v)
    sigma1_sklearn = float(1.0 / reg.coef_[0])
    sigma2_sklearn = float(1.0 / reg.coef_[1])
    v0_sklearn = float(reg.intercept_)
    print("\n--- Part C4: sklearn LinearRegression() default on A2 ---")
    print(f"fit_intercept default = {LinearRegression().fit_intercept}")
    print(f"sigma1_sklearn = {sigma1_sklearn:.6f} S/m (diff from 3-param: {abs(sigma1_sklearn - fit3['sigma1']):.2e})")
    print(f"sigma2_sklearn = {sigma2_sklearn:.6f} S/m (diff from 3-param: {abs(sigma2_sklearn - fit3['sigma2']):.2e})")
    print(f"intercept_     = {v0_sklearn:.6f} V (diff from v0: {abs(v0_sklearn - fit3['v0']):.2e})")

    # --- Save answers.json ---
    answers = {
        "sigma1_2param": float(fit2["sigma1"]),
        "sigma2_2param": float(fit2["sigma2"]),
        "sigma1": float(fit3["sigma1"]),
        "sigma2": float(fit3["sigma2"]),
        "v0": float(fit3["v0"]),
        "residual_rms_3param": float(rms3),
        "sigma1_sklearn": float(sigma1_sklearn),
        "sigma2_sklearn": float(sigma2_sklearn),
        "E1": float(E1),
        "E2": float(E2),
    }
    answers_path = sub_dir / "answers.json"
    answers_path.write_text(json.dumps(answers, indent=2) + "\n")
    print(f"\nSaved {answers_path}")

    # --- Part D: Monte Carlo simulation check ---
    rng = np.random.default_rng(0)
    n_trials = 500
    v_truth = v_hat3  # offset fit as the truth

    sigma1_1x = np.empty(n_trials)
    sigma1_2x = np.empty(n_trials)
    for i in range(n_trials):
        v_sim1 = v_truth + rng.normal(0.0, noise_std, size=len(x))
        sigma1_1x[i] = fit_bar(x, v_sim1, d, L, current, area, offset=True)["sigma1"]

        v_sim2 = v_truth + rng.normal(0.0, 2.0 * noise_std, size=len(x))
        sigma1_2x[i] = fit_bar(x, v_sim2, d, L, current, area, offset=True)["sigma1"]

    std_1x = float(np.std(sigma1_1x))
    std_2x = float(np.std(sigma1_2x))
    ratio = std_2x / std_1x
    print("\n--- Part D: Monte Carlo Simulation (500 trials) ---")
    print(f"1x noise_std ({noise_std*1e3:.2f} mV): std(sigma1_hat) = {std_1x:.6f} S/m, mean = {sigma1_1x.mean():.6f} S/m")
    print(f"2x noise_std ({2*noise_std*1e3:.2f} mV): std(sigma1_hat) = {std_2x:.6f} S/m, mean = {sigma1_2x.mean():.6f} S/m")
    print(f"Ratio std_2x / std_1x = {ratio:.4f}")

    fig, ax = plt.subplots(figsize=(7.5, 4.2))
    ax.hist(sigma1_1x, bins=25, alpha=0.7, color="tab:blue", label=f"1× noise ({noise_std*1e3:.1f} mV): std = {std_1x:.4f} S/m")
    ax.hist(sigma1_2x, bins=25, alpha=0.5, color="tab:orange", label=f"2× noise ({2*noise_std*1e3:.1f} mV): std = {std_2x:.4f} S/m")
    ax.axvline(fit3["sigma1"], color="black", linestyle="--", linewidth=1.5, label=f"Truth $\\sigma_1$ = {fit3['sigma1']:.4f} S/m")
    ax.set_xlabel("Estimated $\\hat{\\sigma}_1$ [S/m]")
    ax.set_ylabel("Count (out of 500 trials)")
    ax.set_title(f"Part D: Spread of $\\hat{{\\sigma}}_1$ at 1× vs 2× Probe Noise (Ratio = {ratio:.2f})")
    ax.legend(loc="best", fontsize=9)
    ax.grid(True, alpha=0.3)
    fig.tight_layout()
    fig.savefig(fig_dir / "partd_sigma1_spread.png", dpi=180)
    plt.close(fig)


if __name__ == "__main__":
    main()
