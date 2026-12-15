# Asset Price Stability and the Dynamics of Financial Bubbles

**Time Series Analysis and Forecasting**
Trend following in a second-order difference equation

Mohammad Hossein Dargahi · Industrial Engineering

> Can two markets respond equally to a shock in aggregate yet recover at very
> different speeds? Holding the fundamental value fixed, this project studies
> a linear model in which price deviations depend on their previous level
> and their most recent change. Characteristic roots, simulated prices and
> unit impulse responses are compared across four parameter settings.

The compiled report is available at [`docs/report.pdf`](docs/report.pdf).

## Model

A perpetual dividend of `d = 2` discounted at `r = 0.05` gives the
fundamental price `p* = d / r = 40`. Let `y_t = p_t - p*` be the signed
price deviation. Its law of motion is

```
y_t = β1·y_{t-1} + β2·(y_{t-1} − y_{t-2}) + ε_t
```

The first coefficient measures persistence; the second measures the
response to the latest price change (trend following).

Four markets are compared:

| Case | (β₁, β₂) | Characteristic roots | Spectral radius ρ | y₅₀ | Stability |
|------|----------|----------------------|-------------------|-----|-----------|
| A | (0.5, 0.2) | 0.35 ± 0.27839i | 0.44721 | 6.48×10⁻¹⁸ | Stable (fast) |
| B | (0.5, 0.8) | 0.65 ± 0.61441i | 0.89443 | 0.00428 | Stable (slow) |
| C | (0.9, 1.2) | 1.05 ± 0.31225i | 1.09545 | 13.97 | Unstable (oscillating) |
| D | (1.1, 0.5) | 1.17417, 0.42583 | 1.17417 | 3171.10 | Unstable (saddle) |

Key findings:

- In the two stable markets (A, B), raising the trend coefficient from
  0.2 to 0.8 doubles the spectral radius while leaving the long-run
  cumulative response at `1/(1−β₁) = 2` — trend following changes the
  **timing** of adjustment, not its total.
- In market C, instability takes the form of oscillations of growing
  amplitude; in market D (saddle dynamics), the price first crosses
  twice its fundamental value (80) in **period 23**
  (`p₂₂ = 75.38`, `p₂₃ = 81.54`).
- Asymptotic stability holds exactly inside the triangle
  `−1 < β₂ < 1, −1 − 2β₂ < β₁ < 1`.

## Repository structure

```
.
├── README.md                  # this file
├── LICENSE                    # MIT
├── requirements.txt           # pinned Python dependencies
├── .github/workflows/build.yml
├── src/
│   └── simulate.py            # regenerates data/results.csv + Figures 1-6
├── data/
│   └── results.csv            # 514 rows: first-order, trajectory, multiplier series
├── paper/
│   ├── main.tex               # XeLaTeX report source
│   └── figures/               # figure-1.pdf ... figure-6.pdf (build inputs)
├── docs/
│   └── report.pdf             # compiled report
└── tests/
    └── test_simulate.py       # unittest checks (known values, crossing at t=23)
```

Figures: **1** first-order benchmark paths · **2** simulated deviations ·
**3** market prices vs. fundamental 40 · **4** unit impulse responses ·
**5** stability triangle · **6** state trajectories / saddle geometry.

## Reproducing the results

### Python simulation and figures

Requires Python ≥ 3.11 (developed and verified on Python 3.14.4).

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate   |   macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python src/simulate.py
python -m unittest discover -s tests -v
```

This regenerates `data/results.csv` and `paper/figures/figure-1.pdf` …
`figure-6.pdf`. The pinned versions are
`numpy==2.5.3`, `pandas==3.0.6`, `matplotlib==3.11.2` (verified locally).
The figures originally submitted were rendered with Matplotlib 3.10.8;
regenerated figures are content-identical (PDF byte streams differ only
via metadata/encoding).

### Compiling the report

The report uses `fontspec`, so it must be compiled with **XeLaTeX**
(pdfLaTeX will fail). Latin Modern Roman ships with TeX Live.

```bash
cd paper
xelatex main.tex
```

A single XeLaTeX pass is sufficient (no bibliography/cross-references).
Build order: run `src/simulate.py` first, then XeLaTeX. Copy the output
to `docs/report.pdf` to refresh the committed snapshot:

```bash
cp main.pdf ../docs/report.pdf
```

CI (`.github/workflows/build.yml`) runs the tests, regenerates the
figures, compiles the report with XeLaTeX, and uploads `report.pdf`
as a build artifact on every push / pull request.

## Data dictionary (`data/results.csv`)

Header: `section,scenario,time,y,price,beta1,beta2,multiplier` (514 rows,
tidy long format; empty cells are structural, not missing data).

| `section` | Rows | Meaning |
|-----------|------|---------|
| `first_order` | 186 (6 β × 31) | Benchmark `y_t = βᵗ`, t = 0–30; β encoded in `scenario` (`beta=0.95`, …) |
| `trajectory` | 204 (4 × 51) | Unforced deviations/prices for A–D, t = 0–50, `price = 40 + y` |
| `multiplier` | 124 (4 × 31) | Unit-shock impulse responses, horizons j = 0–30 |

## References

1. Enders, W. (2015). *Applied Econometric Time Series* (4th ed., Ch. 1). Wiley.
2. Hamilton, J. D. (1994). *Time Series Analysis* (Chs. 1, 13). Princeton University Press.

## License

MIT — see [`LICENSE`](LICENSE).

## Interpretation limits

The economic interpretation assumes a known fundamental value and
constant coefficients. Empirical identification of a speculative bubble
in an actual market would additionally require evidence on expectations,
trading behaviour, and the evolution of fundamentals.
