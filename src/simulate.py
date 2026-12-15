"""Asset price stability simulation (Time Series Analysis and Forecasting).

Model (price deviation from fundamental value ``y_t = p_t - p*``):

    y_t = beta1 * y_{t-1} + beta2 * (y_{t-1} - y_{t-2}) + eps_t

with fundamental price ``p* = d / r = 40`` (dividend ``d = 2``, rate ``r = 0.05``).

Running this script regenerates all numerical results and figures for the
report in ``paper/main.tex``:

- ``data/results.csv``      - tidy long-format series (514 rows)
- ``paper/figures/figure-1.pdf`` ... ``figure-6.pdf``

Usage:
    python src/simulate.py
"""

from pathlib import Path

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

ROOT = Path(__file__).resolve().parents[1]
FIGURES_DIR = ROOT / "paper" / "figures"
DATA_DIR = ROOT / "data"

FUNDAMENTAL_PRICE = 40.0
DOUBLE_FUNDAMENTAL = 80.0

COLORS = ["#2878B5", "#F28E2B", "#59A14F", "#E15759", "#B07AA1", "#76B7B2"]
SCENARIOS = {"A": (0.5, 0.2), "B": (0.5, 0.8), "C": (0.9, 1.2), "D": (1.1, 0.5)}
BETAS = [0.5, 0.95, 1.0, 1.05, -0.9, -1.1]

plt.rcParams.update(
    {
        "font.family": "DejaVu Sans",
        "font.size": 9,
        "axes.titlesize": 10,
        "axes.labelsize": 9,
        "legend.fontsize": 8,
        "figure.titlesize": 12,
        "pdf.fonttype": 42,
        "axes.spines.top": False,
        "axes.spines.right": False,
        "axes.grid": True,
        "grid.alpha": 0.24,
    }
)


def simulate(beta1, beta2, n=51, y0=1.0, y1=1.2):
    """Iterate the unforced second-order recurrence for ``n`` periods."""
    y = np.empty(n)
    y[0] = y0
    if n > 1:
        y[1] = y1
    for t in range(2, n):
        y[t] = (beta1 + beta2) * y[t - 1] - beta2 * y[t - 2]
    return y


def multipliers(beta1, beta2, n=31):
    """Unit-shock impulse responses (dynamic multipliers) for ``n`` horizons."""
    m = np.zeros(n)
    m[0] = 1.0
    if n > 1:
        m[1] = beta1 + beta2
    for j in range(2, n):
        m[j] = (beta1 + beta2) * m[j - 1] - beta2 * m[j - 2]
    return m


def roots(beta1, beta2):
    """Characteristic roots of ``lambda^2 - (beta1+beta2) lambda + beta2 = 0``."""
    return np.roots([1, -(beta1 + beta2), beta2])


def save(fig, name):
    """Save a figure as PDF into ``paper/figures/`` and close it."""
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)
    fig.tight_layout()
    fig.savefig(FIGURES_DIR / name, bbox_inches="tight")
    plt.close(fig)


def main():
    """Generate ``data/results.csv`` and Figures 1-6 of the report."""
    DATA_DIR.mkdir(parents=True, exist_ok=True)
    FIGURES_DIR.mkdir(parents=True, exist_ok=True)

    # --- Part I: first-order trajectories y_t = beta^t (Figure 1) ---
    t = np.arange(31)
    fig, axs = plt.subplots(2, 3, figsize=(8, 4.4), sharex=True)
    for ax, beta, color in zip(axs.flat, BETAS, COLORS):
        y = beta**t
        ax.plot(t, y, color=color, lw=1.8)
        ax.axhline(0, color="black", lw=0.6)
        ax.set_title(rf"$\beta={beta:g}$")
        ax.set_xlabel("Period, t")
        ax.set_ylabel(r"$y_t$ (price units)")
    save(fig, "figure-1.pdf")

    # --- All numerical series in tidy long format (data/results.csv) ---
    rows = []
    for beta in BETAS:
        for ti, yi in zip(t, beta**t):
            rows.append(
                dict(section="first_order", scenario=f"beta={beta:g}", time=ti, y=yi)
            )
    for name, (beta1, beta2) in SCENARIOS.items():
        y = simulate(beta1, beta2)
        price = FUNDAMENTAL_PRICE + y
        m = multipliers(beta1, beta2)
        for ti, yi, pi in zip(range(len(y)), y, price):
            rows.append(
                dict(
                    section="trajectory",
                    scenario=name,
                    time=ti,
                    y=yi,
                    price=pi,
                    beta1=beta1,
                    beta2=beta2,
                )
            )
        for j, mj in enumerate(m):
            rows.append(
                dict(
                    section="multiplier",
                    scenario=name,
                    time=j,
                    multiplier=mj,
                    beta1=beta1,
                    beta2=beta2,
                )
            )
    pd.DataFrame(rows).to_csv(
        DATA_DIR / "results.csv", index=False, lineterminator="\n"
    )

    # --- Figures 2-3: simulated deviations and market prices (A-D) ---
    for level, name in [(0, "figure-2"), (FUNDAMENTAL_PRICE, "figure-3")]:
        is_price = level != 0
        fig, axs = plt.subplots(2, 2, figsize=(8, 4.1))
        for ax, (scenario, params), color in zip(
            axs.flat, SCENARIOS.items(), COLORS
        ):
            y = simulate(*params)
            ax.plot(
                y + level,
                color=color,
                lw=1.8,
                label="Price" if is_price else "Deviation",
            )
            ax.axhline(
                level,
                color="#263952",
                ls="--",
                lw=1,
                label="Fundamental" if is_price else "Zero",
            )
            ax.set(
                title=f"{scenario}   |   "
                + ("Market price" if is_price else "Price deviation"),
                xlabel="Period, t",
                ylabel=("Price" if is_price else "Deviation") + " (units)",
            )
            ax.legend(
                loc="upper left" if scenario == "D" else "upper right", fontsize=7
            )
        save(fig, name + ".pdf")

    # --- Figure 4: unit impulse responses (dynamic multipliers) ---
    fig, axs = plt.subplots(1, 2, figsize=(8, 3.7))
    for ax, group in zip(axs, ["ABCD", "AB"]):
        for scenario, color in zip(group, COLORS):
            m = multipliers(*SCENARIOS[scenario])
            ax.plot(m, color=color, label=scenario, lw=1.8)
            print(scenario, roots(*SCENARIOS[scenario]), m[:5], m.sum())
        ax.axhline(0, color="black", lw=0.7)
        ax.set(
            title="All markets" if group == "ABCD" else "Stable markets (expanded scale)",
            xlabel="Horizon, j (periods)",
            ylabel="Response per unit shock",
        )
        ax.legend(ncol=2)
    save(fig, "figure-4.pdf")

    # --- Figure 5: asymptotic stability triangle ---
    fig, ax = plt.subplots(figsize=(8, 4.2))
    ax.fill(
        [-3, 1, 1],
        [1, 1, -1],
        fc="#c5e9df",
        ec="#136962",
        ls="--",
        label="Stable interior",
    )
    for (scenario, (beta1, beta2)), color in zip(SCENARIOS.items(), COLORS):
        ax.scatter(beta1, beta2, s=44, color=color, zorder=3)
        ax.annotate(
            scenario, (beta1, beta2), xytext=(6, 2), textcoords="offset points",
            weight="bold",
        )
    ax.set(
        xlim=(-3.25, 1.55),
        ylim=(-1.2, 1.45),
        title="Asymptotic stability",
        xlabel=r"Persistence, $\beta_1$",
        ylabel=r"Trend following, $\beta_2$",
    )
    ax.legend(loc="lower left")
    save(fig, "figure-5.pdf")

    # --- Figure 6: state \((y_t, y_{t-1})\) trajectories ---
    fig, axs = plt.subplots(2, 2, figsize=(8, 5.7))
    for ax, (scenario, params), color, k in zip(
        axs.flat, SCENARIOS.items(), COLORS, [1, 4, 45, 9]
    ):
        y = simulate(*params)
        current, previous = y[1:], y[:-1]
        ax.axhline(0, color="gray", lw=0.6)
        ax.axvline(0, color="gray", lw=0.6)
        if scenario == "D":
            for root, col, label in zip(
                sorted(roots(*params)),
                ["#175fa0", "#864592"],
                ["Stable", "Unstable"],
            ):
                u = np.array([-3, 9])
                ax.plot(u * root, u, ls="--", color=col, label=label, lw=1.3)
            ax.set(xlim=(-1, 7), ylim=(-1, 7))
            ax.legend(loc="upper left", fontsize=7)
        ax.plot(current, previous, color=color, lw=1.6, marker=".", ms=3)
        ax.scatter(0, 0, color="black", marker="x", zorder=5)
        ax.annotate(
            "",
            xy=(current[k + 1], previous[k + 1]),
            xytext=(current[k], previous[k]),
            arrowprops=dict(arrowstyle="->", color="#102337", lw=1.6),
        )
        ax.set(
            title=scenario
            + "  |  "
            + ("Saddle (local view)" if scenario == "D" else "State trajectory"),
            xlabel=r"$y_t$ (units)",
            ylabel=r"$y_{t-1}$ (units)",
        )
    save(fig, "figure-6.pdf")

    # --- Sanity check: market D first crosses twice the fundamental (80) ---
    price_d = FUNDAMENTAL_PRICE + simulate(*SCENARIOS["D"])
    crossings = np.flatnonzero(price_d > DOUBLE_FUNDAMENTAL)
    if crossings.size == 0:
        raise RuntimeError("Market D never crosses twice the fundamental price.")
    hit = int(crossings[0])
    print(hit, price_d[hit - 1 : hit + 1])
    assert hit == 23


if __name__ == "__main__":
    main()
