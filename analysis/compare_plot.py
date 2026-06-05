"""
compare_plot.py
Plots S(t) from RK4 (C++) vs CUDA-Q side by side.
Also plots P(00/01/10/11) from CUDA-Q.

Output: results/comparison.png
"""
import argparse
import math
import pathlib
import csv

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

RESULTS_DIR = pathlib.Path(__file__).parent.parent / "results"


def load_csv(path: pathlib.Path) -> dict[str, list[float]]:
    with open(path) as f:
        reader = csv.DictReader(f)
        data: dict[str, list[float]] = {k: [] for k in reader.fieldnames}
        for row in reader:
            for k in reader.fieldnames:
                data[k].append(float(row[k]))
    return data


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--J",  type=float, default=1.0)
    parser.add_argument("--dpi", type=int,  default=300)
    args = parser.parse_args()

    rk4_path   = RESULTS_DIR / "entropy_rk4.csv"
    cudaq_path = RESULTS_DIR / "entropy_cudaq.csv"

    if not rk4_path.exists():
        print(f"Missing {rk4_path}. Run: ./build/quantum_sim first.")
        return
    if not cudaq_path.exists():
        print(f"Missing {cudaq_path}. Run: python cudaq_sim/entanglement_sim.py first.")
        return

    rk4   = load_csv(rk4_path)
    cudaq = load_csv(cudaq_path)

    t_bell = math.pi / (4 * args.J)   # time of maximum entanglement

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(9, 7),
                                    facecolor="#0e1117", constrained_layout=True)

    for ax in (ax1, ax2):
        ax.set_facecolor("#13161f")
        ax.tick_params(colors="white")
        ax.xaxis.label.set_color("white")
        ax.yaxis.label.set_color("white")
        ax.title.set_color("white")
        for spine in ax.spines.values():
            spine.set_edgecolor("#333")
        ax.grid(True, color="#2a2d40", linewidth=0.6)

    # ── Top: entropy comparison ───────────────────────────────────────────────
    ax1.plot(rk4["t"],   rk4["S"],   color="#5b9cf6", linewidth=2.0,
             label=r"RK4 (C++, exact)")
    ax1.plot(cudaq["t"], cudaq["S"], color="#f06060", linewidth=1.5,
             linestyle="--", label=r"CUDA-Q / numpy")
    ax1.axhline(math.log(2), color="#ffd700", linewidth=0.9,
                linestyle=":", label=r"$\ln 2 \approx 0.693$")
    ax1.axvline(t_bell, color="#aaffaa", linewidth=0.9,
                linestyle=":", label=rf"$t = \pi/(4J) = {t_bell:.3f}$")
    ax1.set_xlabel(r"$t \cdot J / \pi$" + "  [units: $1/J$]", fontsize=11)
    ax1.set_ylabel(r"$S(t)$  [Von Neumann entropy]", fontsize=11)
    ax1.set_title(r"Entanglement Entropy: RK4 vs CUDA-Q  ($H = J\,\sigma_x\!\otimes\!\sigma_x$)",
                  fontsize=12)
    ax1.legend(facecolor="#1a1d2e", edgecolor="#333",
               labelcolor="white", fontsize=9)

    # ── Bottom: populations from CUDA-Q ──────────────────────────────────────
    colors_pop = {"P00": "#5b9cf6", "P01": "#f06060",
                  "P10": "#5ec464", "P11": "#ffd700"}
    labels_pop = {"P00": r"$P(|00\rangle)$", "P01": r"$P(|01\rangle)$",
                  "P10": r"$P(|10\rangle)$", "P11": r"$P(|11\rangle)$"}
    for key, col in colors_pop.items():
        ax2.plot(cudaq["t"], cudaq[key], color=col, linewidth=1.5,
                 label=labels_pop[key])
    ax2.axvline(t_bell, color="#aaffaa", linewidth=0.9, linestyle=":")
    ax2.set_xlabel(r"$t$  [units: $1/J$]", fontsize=11)
    ax2.set_ylabel("Population", fontsize=11)
    ax2.set_title("Qubit Populations (CUDA-Q)", fontsize=12)
    ax2.legend(facecolor="#1a1d2e", edgecolor="#333",
               labelcolor="white", fontsize=9, ncol=2)

    outpath = RESULTS_DIR / "comparison.png"
    fig.savefig(outpath, dpi=args.dpi, facecolor=fig.get_facecolor())
    print(f"Saved: {outpath}")


if __name__ == "__main__":
    main()
