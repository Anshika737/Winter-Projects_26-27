from pathlib import Path
import sys

import matplotlib.pyplot as plt
import numpy as np
from sklearn.linear_model import LinearRegression

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FIG_DIR = HERE / "figures"
FIG_DIR.mkdir(exist_ok=True)

sys.path.insert(0, str(HERE))
from week01 import design_matrix, fit_bar

data = np.load(ROOT / "Assignments" / "Week01" / "data" / "251117_TanmayBardia.npz")
x = data["x"]
v = data["v"]
d = float(data["d"])
L = float(data["L"])
current = float(data["current"])
area = float(data["area"])
noise_std = float(data["noise_std"])
J = current / area


def voltage_from_pred(x, d, L, J, fit_result):
    A3 = design_matrix(x, d, L, J, offset=True)
    theta = np.array([1.0 / fit_result["sigma1"], 1.0 / fit_result["sigma2"], fit_result["v0"]])
    return A3 @ theta


def save_residual_plot(x, resid, d, noise_std, title, out_path):
    resid_mv = resid * 1e3
    noise_mv = noise_std * 1e3

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.scatter(x, resid_mv, zorder=3, label="Residuals $v_i - \\hat{v}_i$")
    ax.axhline(0.0, color="black", linestyle="--", linewidth=1.0)
    ax.axvline(d, color="red", linestyle="--", linewidth=1.2, label=f"Interface $x = d = {d:.3f}$ m")
    ax.axhspan(-noise_mv, noise_mv, color="gray", alpha=0.15, label=f"$\\pm$ noise_std ($\\pm${noise_mv:.2f} mV)")
    ax.set_xlabel("Probe position $x$ [m]")
    ax.set_ylabel("Residual $v_i - \\hat{v}_i$ [mV]")
    ax.set_title(title)
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


def save_voltage_plot(x, v, d, L, J, res2, res3, out_path):
    x_grid = np.linspace(0.0, L, 200)
    v_fit2 = voltage_from_pred(x_grid, d, L, J, res2)
    v_fit3 = voltage_from_pred(x_grid, d, L, J, res3)

    fig, ax = plt.subplots(figsize=(7, 4))
    ax.scatter(x, v, color="black", zorder=3, label="Measured $v_i$")
    ax.plot(x_grid, v_fit2, linestyle="--", label="2-param fit (offset=False)")
    ax.plot(x_grid, v_fit3, label="3-param fit (offset=True)")
    ax.axvline(d, color="red", linestyle=":", linewidth=1.2, label=f"Interface $x = d = {d:.3f}$ m")
    ax.set_xlabel("Probe position $x$ [m]")
    ax.set_ylabel("Voltage $v$ [V]")
    ax.set_title("Measured Voltages vs. Fitted Two-Layer Models")
    ax.grid(True, alpha=0.3)
    ax.legend()
    fig.tight_layout()
    fig.savefig(out_path, dpi=150)
    plt.close(fig)


res2 = fit_bar(x, v, d, L, current, area, offset=False)
v_hat2 = voltage_from_pred(x, d, L, J, res2)
resid2 = v - v_hat2
rms2 = float(np.sqrt(np.mean(resid2 ** 2)))
save_residual_plot(
    x, resid2, d, noise_std,
    "2-Parameter Fit Residuals (offset=False)",
    FIG_DIR / "residuals_2param.png",
)

res3 = fit_bar(x, v, d, L, current, area, offset=True)
v_hat3 = voltage_from_pred(x, d, L, J, res3)
resid3 = v - v_hat3
rms3 = float(np.sqrt(np.mean(resid3 ** 2)))
save_residual_plot(
    x, resid3, d, noise_std,
    "3-Parameter Fit Residuals (offset=True)",
    FIG_DIR / "residuals_3param.png",
)

save_voltage_plot(x, v, d, L, J, res2, res3, FIG_DIR / "voltage_fit.png")

A2 = design_matrix(x, d, L, J, offset=False)
reg = LinearRegression().fit(A2, v)
sigma1_sk = float(1.0 / reg.coef_[0])
sigma2_sk = float(1.0 / reg.coef_[1])
v0_sk = float(reg.intercept_)

E1 = J / res3["sigma1"]
E2 = J / res3["sigma2"]

print(f"2-param: sigma1={res2['sigma1']:.6f} S/m, sigma2={res2['sigma2']:.6f} S/m, rms={rms2 * 1e3:.2f} mV")
print(f"3-param: sigma1={res3['sigma1']:.6f} S/m, sigma2={res3['sigma2']:.6f} S/m, v0={res3['v0']:.6f} V, rms={rms3 * 1e3:.2f} mV")
print(f"noise_std = {noise_std * 1e3:.2f} mV")
print(f"sklearn: sigma1={sigma1_sk:.6f} S/m, sigma2={sigma2_sk:.6f} S/m, v0={v0_sk:.6f} V")
print(f"E1={E1:.6f} V/m, E2={E2:.6f} V/m")

order = np.argsort(x)
print("Sorted 2-param residuals (x [m], resid [mV]):")
for xi, ri in zip(x[order], resid2[order] * 1e3):
    print(f"  x={xi:.5f}, resid={ri:+.2f} mV")
