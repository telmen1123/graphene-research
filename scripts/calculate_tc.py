"""Recalculate Table 1 critical temperatures using rounded paper parameters."""
import argparse
import csv
from math import exp, isfinite
from pathlib import Path

CM_TO_K = 1.4387769
MATERIALS = (
    ("Bulk CaC6", 0.68, 284.3, 11.5),
    ("Monolayer CaC6", 0.40, 309.9, 1.4),
    ("Bulk LiC6", 0.33, 715.7, 0.9),
    ("Monolayer LiC6", 0.61, 277.8, 8.1),
)
DEFAULT_OUTPUT = Path(__file__).resolve().parents[1] / "results/superconductivity"


def calculate_tc(coupling, omega_cm, mu_star=0.115):
    if not all(map(isfinite, (coupling, omega_cm, mu_star))):
        raise ValueError("All inputs must be finite")
    if coupling <= 0 or omega_cm <= 0 or mu_star < 0:
        raise ValueError("Require positive coupling and frequency and nonnegative mu*")
    denominator = coupling - mu_star * (1 + 0.62 * coupling)
    if denominator <= 0:
        raise ValueError("Allen-Dynes denominator must be positive")
    return omega_cm * CM_TO_K / 1.2 * exp(-1.04 * (1 + coupling) / denominator)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--output", type=Path, default=DEFAULT_OUTPUT)
    output = parser.parse_args().output
    output.mkdir(parents=True, exist_ok=True)
    rows = [(*material, calculate_tc(material[1], material[2])) for material in MATERIALS]
    with (output / "tc-comparison.csv").open("w", newline="", encoding="utf-8") as stream:
        writer = csv.writer(stream)
        writer.writerow(("material", "paper_lambda", "paper_omega_log_cm-1", "paper_tc_K",
                         "recalculated_tc_K"))
        writer.writerows((*row[:-1], f"{row[-1]:.6f}") for row in rows)
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(8, 4.4), layout="constrained")
    x = range(len(rows))
    ax.bar([i - 0.18 for i in x], [r[3] for r in rows], 0.36, label="Paper", color="#266b81")
    ax.bar([i + 0.18 for i in x], [r[4] for r in rows], 0.36,
           label="From paper inputs", color="#dc8737")
    ax.set(xticks=x, xticklabels=[r[0] for r in rows], ylabel="Critical temperature (K)",
           title="Allen–Dynes recalculation using published parameters")
    ax.legend(frameon=False)
    ax.grid(axis="y", alpha=0.2)
    ax.set_axisbelow(True)
    fig.savefig(output / "tc-comparison.png", dpi=180)
    for material, _, _, paper, value in rows:
        print(f"{material}: paper {paper:.2f} K, recalculated {value:.4f} K")


if __name__ == "__main__":
    main()
