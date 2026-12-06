"""Plot planar averages of selected Γ-point pseudo-wavefunction densities."""
import csv
import re

import numpy as np

from plot_lic6 import RESULTS, RUNS, SYSTEMS, plt, require_output

BOHR_TO_ANGSTROM = 0.529177210903


def load_cube(folder):
    require_output(folder, "pp-gamma")
    with (folder / "tmp" / "il-gamma.cube").open() as stream:
        next(stream)
        header = next(stream)
        band = int(re.search(r"k_point\s+1,\s+band\s+(\d+)", header)[1])
        atoms, *origin = next(stream).split()
        rows = [next(stream).split() for _ in range(3)]
        shape = tuple(int(row[0]) for row in rows)
        axes = np.array([row[1:] for row in rows], dtype=float)
        positions = [next(stream).split() for _ in range(int(atoms))]
        density = np.fromstring(stream.read(), sep=" ").reshape(shape)
    if np.any(density < -1e-8) or not np.allclose(axes[:2, 2], 0, atol=1e-6):
        raise ValueError(f"Expected a nonnegative cube with planar x-y grid: {folder}")
    dz = axes[2, 2] * BOHR_TO_ANGSTROM
    c = dz * shape[2]
    carbon_z = float(next(row[4] for row in positions if int(row[0]) == 6)) * BOHR_TO_ANGSTROM
    z = float(origin[2]) * BOHR_TO_ANGSTROM + dz * np.arange(shape[2]) - carbon_z
    z = (z + c / 2) % c - c / 2
    order = np.argsort(z)
    planar = density.mean(axis=(0, 1))
    raw_norm = density.sum() * abs(np.linalg.det(axes))
    if not 0.9 <= raw_norm <= 1.1:
        raise ValueError(f"Unexpected cube integral ({raw_norm:.6f}): {folder}")
    return band, z[order], planar[order] / (planar.sum() * dz)


def main():
    fig, axes = plt.subplots(1, 2, figsize=(9, 3.6), sharey=True, layout="constrained")
    for name, ax in zip(SYSTEMS, axes):
        band, z, planar = load_cube(RUNS / name)
        with (RESULTS / f"{name}-gamma-density.csv").open("w", encoding="utf-8", newline="") as stream:
            writer = csv.writer(stream)
            writer.writerow(("z_from_graphene_angstrom", "normalized_planar_density_per_angstrom"))
            writer.writerows(zip(z, planar))
        ax.plot(z, planar, color="#246b81")
        ax.axvline(0, color="0.25", ls=":", label="Graphene")
        if name == "bulk-lic6":
            ax.axvline(-1.83, color="#a7562a", ls="--")
        ax.axvline(1.83, color="#a7562a", ls="--", label="Li plane")
        ax.set(title=f"{name} · Γ band {band}", xlabel="z relative to graphene (Å)",
               xlim=(-2, 2) if name == "bulk-lic6" else (-8, 8))
        print(f"{name}: Gamma band {band}, sampled density maximum at z = {z[planar.argmax()]:.3f} angstrom")
    axes[0].set_ylabel("Normalized planar density (Å⁻¹)")
    axes[1].legend(frameon=False)
    fig.savefig(RESULTS / "lic6-gamma-planar-density.png", dpi=180)


if __name__ == "__main__":
    main()
