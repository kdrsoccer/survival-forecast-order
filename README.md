# Two Information Orders for Survival in a Random Environment

**Kyle D. Rothwell** · December 2026 · Research preprint

[Read the paper (PDF)](paper/rothwell_survival_forecast_orders.pdf) · [LaTeX source](paper/rothwell_survival_forecast_orders.tex) · [Computational results](results/) · [Proof of the numerical bounds](code/ceiling.md)

A planner uses advance warnings to protect a random walk against failure. How much credit is needed for a positive probability of surviving forever? The paper derives a sharp threshold with two costs. One comes from residual uncertainty inside the warning window. The other comes from the unobserved environment beyond it.

The paper then compares forecasts under two objectives. Across environments, survival feasibility recovers the less-noisy order. For binary states, a family of four-level problems recovers the Blackwell order from optimal probabilities of reaching a finite target.

![Left panel shows how critical credit falls with warning length for three channels. Right panel shows where the expected payoffs of two forecasts change order as a posterior cutoff varies.](paper/comparisons.png)

*Figure 1.* The dashed horizontal line marks a budget coefficient of 1.4. In the right panel, positive differences favor W and negative differences favor V.

## Reproduce the results

Run these commands from the repository root. No datasets or network access are needed.

```sh
# Exact finite comparisons and information checks using the Python standard library
python3 reproduce.py --quick

# Also build the C++ programs and rerun both ceiling calculations and the simulation
python3 reproduce.py
```

Use Python 3.10 or later with assertions enabled. The full run also needs a C++17 compiler with unsigned 128-bit integers. The default is `g++`. Set `CXX=clang++` to select Clang. The runner builds in a temporary directory and compares fresh outputs to the files in [results](results/). A mismatch returns a nonzero exit status. Floating-point output and the simulation's random integer mapping may vary between platforms.

To check the plot as well, use Python 3.11 or later and install the optional plotting dependencies in a virtual environment.

```sh
python3 -m pip install -r requirements-figure.txt
python3 reproduce.py --quick --figure
```

The figure comparison checks RGB pixels. Font and rendering library differences can change pixels even when the numerical values agree.

## Guide to the computations

| Paper | Programs | Recorded output |
|---|---|---|
| Sections 3–4 and 6.1. Capacities, threshold signs, 97 roster choices and crossover constants | [verify.py](code/verify.py) | [Checks](results/verified.txt) and [allocations](results/allocations.csv) |
| Section 4.2. Independent integer enclosures and fraction-based optimization | [certificate.py](code/certificate.py) and [switches.py](code/switches.py) | [Certificates](results/certificate.txt) and [values](results/switches.txt) |
| Section 7.1. Equal accuracy and mutual information | [information.py](code/information.py) | [Sign comparisons](results/information.txt) |
| Section 7.2. Two enclosures of the no-loss ceiling | [dual.cpp](code/dual.cpp), [ceiling.cpp](code/ceiling.cpp) and [crosscheck.py](code/crosscheck.py) | [Two-coordinate method](results/dual.txt) and [curvature method](results/original.txt) |
| Section 7.3. A feasible policy in 101 simulated environments | [scale.cpp](code/scale.cpp) | [Quartiles and funding cuts](results/scale.txt) |
| Figure 1. Forecast comparisons | [figure.py](code/figure.py) | [PNG](paper/comparisons.png) |

The two reversal examples use different probabilities of losing a specialist on a setback. Section 4.1 uses 0.99 and Section 4.2 uses 0.45. In the latter, the better channel switches from W to V to W at targets 4, 5 and 6. The additional target 7 is a computational check. Each row of `switches.txt` gives the target, the values for W and V, and their difference W minus V.

The level-1,000 ceiling lies in **[0.299031674283, 0.299031676276]**. Even with specialist loss disabled, reaching level zero ends the walk. The simulation in Section 7.3 uses a separate alarm channel and reports the performance of one feasible rule. The infinite-horizon conclusions rely on the proofs in the paper.

## Build the manuscript

With a standard TeX Live distribution including natbib and the AMS packages, run

```sh
cd paper
pdflatex -halt-on-error -jobname=rebuilt rothwell_survival_forecast_orders.tex
pdflatex -halt-on-error -jobname=rebuilt rothwell_survival_forecast_orders.tex
```

The bibliography is embedded. The commands write `rebuilt.pdf` so the supplied preprint stays unchanged.

## License

The code in this repository is released under the [MIT License](LICENSE).
