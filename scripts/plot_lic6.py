"""Plot LiC6 electronic structure from completed Quantum ESPRESSO output."""
import re
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs" / "superconductivity"
RESULTS = ROOT / "results" / "superconductivity"
SYSTEMS = ("bulk-lic6", "mono-lic6")
NUMBER = r"[-+]?(?:\d+(?:\.\d*)?|\.\d+)(?:[EeDd][-+]?\d+)?"


def require_output(folder, stage):
    path = folder / f"{stage}.out"
    output = path.read_text(encoding="utf-8", errors="replace")
    if "JOB DONE." not in output:
        raise ValueError(f"Incomplete QE stage: {path}")
    return output


def load_bands(folder):
    band_path = folder / "lic6.bands.dat.gnu"
    bands = [np.loadtxt(block.splitlines(), ndmin=2)
             for block in re.split(r"\n\s*\n", band_path.read_text().strip())]
    if len(bands[0]) != 73 or any(band.shape != bands[0].shape for band in bands):
        raise ValueError(f"Expected 73 points per band on Γ–M–K–Γ: {band_path}")
    return bands


def load_system(folder):
    for stage in ("scf", "bands", "bands_pp", "nscf"):
        require_output(folder, stage)
    output = require_output(folder, "dos")
    dos_path = folder / "lic6.dos"
    with dos_path.open() as stream:
        header = stream.readline()
    match = re.search(rf"EFermi\s*=\s*({NUMBER})", header, re.IGNORECASE)
    if not match:
        match = re.search(rf"Fermi\s+energy\s+is\s+({NUMBER})", output, re.IGNORECASE)
    if not match:
        raise ValueError(f"Fermi level missing in DOS results: {folder}")
    fermi = float(match.group(1).replace("D", "e").replace("d", "e"))
    dos = np.loadtxt(dos_path)
    return fermi, dos, load_bands(folder)


def main():
    loaded = [(name, *load_system(RUNS / name)) for name in SYSTEMS]
    fig, axes = plt.subplots(2, 2, figsize=(9, 7), sharey=True, layout="constrained",
                             gridspec_kw={"width_ratios": (3, 1)})
    RESULTS.mkdir(parents=True, exist_ok=True)
    summary = []
    dos_limit = 1.08 * max(dos[np.abs(dos[:, 0] - fermi) <= 3, 1].max()
                           for _, fermi, dos, _ in loaded)
    for row, (name, fermi, dos, bands) in enumerate(loaded):
        band_ax, dos_ax = axes[row]
        coordinates = bands[0][[0, 24, 48, 72], 0]
        for band in bands:
            band_ax.plot(band[:, 0], band[:, 1] - fermi, color="#246b81", lw=0.85)
        for coordinate in coordinates[1:-1]:
            band_ax.axvline(coordinate, color="0.8", lw=0.7)
        band_ax.set(title=name, ylabel=r"$E-E_F$ (eV)", xticks=coordinates,
                    xticklabels=("Γ", "M", "K", "Γ"), xlim=coordinates[[0, -1]],
                    ylim=(-3, 3))
        dos_ax.plot(dos[:, 1], dos[:, 0] - fermi, color="#a7562a")
        dos_ax.set(xlabel="States/eV/cell", xlim=(0, dos_limit))
        for ax in (band_ax, dos_ax):
            ax.axhline(0, color="0.3", ls="--", lw=0.8)
        shifted_dos = np.column_stack((dos[:, 0] - fermi, dos[:, 1:3]))
        np.savetxt(RESULTS / f"{name}-dos.csv", shifted_dos, delimiter=",", fmt="%.8g",
                   header="energy_minus_ef_eV,dos_states_per_eV_cell,integrated_dos_per_cell",
                   comments="")
        dos_at_fermi = np.interp(fermi, dos[:, 0], dos[:, 1])
        electrons_at_fermi = np.interp(fermi, dos[:, 0], dos[:, 2])
        summary.append((name, fermi, dos_at_fermi, electrons_at_fermi))
        print(f"{name}: DOS Fermi energy = {fermi:.4f} eV, DOS(EF) = {dos_at_fermi:.4f}")
    with (RESULTS / "electronic-summary.csv").open("w", encoding="utf-8") as stream:
        stream.write("system,dos_fermi_eV,dos_at_fermi_states_per_eV_cell,integrated_dos_at_fermi\n")
        for name, fermi, dos_at_fermi, electrons_at_fermi in summary:
            stream.write(f"{name},{fermi:.6f},{dos_at_fermi:.6f},{electrons_at_fermi:.6f}\n")
    fig.savefig(RESULTS / "lic6-bands-dos.png", dpi=180)


if __name__ == "__main__":
    main()
