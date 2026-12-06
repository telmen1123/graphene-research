"""Export carbon-projected LiC6 bands from QE's atomic_proj.xml."""
import csv
import re
import xml.etree.ElementTree as ET

import numpy as np

from plot_lic6 import NUMBER, RESULTS, RUNS, SYSTEMS, load_bands, plt, require_output

RY_TO_EV = 13.605693122994


def load_projection(folder, fermi):
    output = require_output(folder, "proj")
    indices = re.findall(r"state\s*#\s*(\d+):\s*atom\s+\d+\s*\(\s*C\s*\)"
                         r"[^\n]*\bwfc\s+\d+", output)
    if not indices:
        raise ValueError(f"Carbon orbitals missing in {folder / 'proj.out'}")
    root = ET.parse(folder / "lic6.proj.xml").getroot()
    eigenstates = root.find("EIGENSTATES")
    kpoints = np.array([np.fromstring(tag.text, sep=" ") for tag in eigenstates.findall("K-POINT")])
    energies = np.array([np.fromstring(tag.text, sep=" ") for tag in eigenstates.findall("E")])
    energies = energies * RY_TO_EV - fermi
    weights = []
    for group in eigenstates.findall("PROJS"):
        orbitals = {tag.attrib["index"]: tag for tag in group.findall("ATOMIC_WFC")}
        pairs = [np.array(re.findall(NUMBER, orbitals[i].text), dtype=float).reshape(-1, 2)
                 for i in indices]
        weights.append(sum(np.sum(orbital**2, axis=1) for orbital in pairs))
    weights = np.array(weights)
    if energies.shape != weights.shape or len(kpoints) != len(energies):
        raise ValueError(f"Incompatible projection shapes in {folder}")
    return kpoints, energies, weights


def main():
    fig, axes = plt.subplots(1, 2, figsize=(10, 4.5), sharey=True, layout="constrained")
    RESULTS.mkdir(parents=True, exist_ok=True)
    for name, ax in zip(SYSTEMS, axes):
        folder = RUNS / name
        scf = require_output(folder, "scf")
        require_output(folder, "bands_pp")
        fermi = float(re.findall(rf"the Fermi energy is\s+({NUMBER})", scf)[-1])
        bands = load_bands(folder)
        coordinates, energies, weights = load_projection(folder, fermi)
        distance = np.r_[0, np.cumsum(np.linalg.norm(np.diff(coordinates, axis=0), axis=1))]
        energy_reference = np.column_stack([band[:, 1] for band in bands]) - fermi
        if not np.allclose(np.sort(energies, axis=1), np.sort(energy_reference, axis=1), atol=0.002):
            raise ValueError(f"Projection and band energies differ in {folder}")
        for band in energies.T:
            ax.plot(distance, band, color="#7c8991", lw=0.7)
        ax.scatter(np.broadcast_to(distance[:, None], energies.shape), energies,
                   s=85 * np.clip(1 - weights, 0, 1), color="#ab4329", alpha=0.65, linewidths=0)
        ax.axhline(0, color="0.3", ls="--", lw=0.8)
        ax.set(title=name, xticks=distance[[0, 24, 48, 72]],
               xticklabels=("Γ", "M", "K", "Γ"), xlim=(0, distance[-1]), ylim=(-3, 4))
        with (RESULTS / f"{name}-carbon-projection.csv").open("w", newline="", encoding="utf-8") as stream:
            writer = csv.writer(stream)
            writer.writerow(("k_index", "distance_2pi_over_alat", "band_index", "energy_minus_ef_eV",
                             "carbon_projection_weight"))
            for k, (row, projections) in enumerate(zip(energies, weights)):
                for band, (energy, weight) in enumerate(zip(row, projections), 1):
                    writer.writerow((k + 1, f"{distance[k]:.8f}", band, f"{energy:.8f}", f"{weight:.8f}"))
        gamma = np.argsort(weights[0])[:3]
        print(name, "Gamma lowest carbon projection:",
              [(int(i + 1), round(float(energies[0, i]), 4), round(float(weights[0, i]), 4))
               for i in gamma])
    axes[0].set_ylabel(r"$E-E_F$ (eV)")
    fig.suptitle("LiC6 bands (marker area ∝ weight outside the carbon basis)")
    fig.savefig(RESULTS / "lic6-carbon-projections.png", dpi=180)


if __name__ == "__main__":
    main()
