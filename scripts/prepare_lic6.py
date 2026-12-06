"""Prepare fixed-cell LiC6 inputs and record the pseudopotential checksums."""
from hashlib import sha256
from math import sqrt
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
RUNS = ROOT / "runs" / "superconductivity"
CARBON = [(1, 0), (1, 1), (0, 1), (2, 0), (2, 2), (0, 2)]
SYSTEMS = {
    "bulk-lic6": (4.29, 3.66, (12, 12, 10), (24, 24, 20)),
    "mono-lic6": (4.26, 20.0, (14, 14, 1), (28, 28, 1)),
}
BAND_PATH = """K_POINTS crystal_b
4
0.0 0.0 0.0 24
0.5 0.0 0.0 24
0.333333333333 0.333333333333 0.0 24
0.0 0.0 0.0 1
"""


def uniform_grid(mesh):
    return "K_POINTS automatic\n" + " ".join(map(str, mesh)) + " 0 0 0\n"


def pw_input(calculation, a, c, k_points, diago_threshold=None):
    positions = "\n".join(f"C {x / 3:.12f} {y / 3:.12f} 0.500000000000"
                          for x, y in CARBON)
    lithium_z = (0.5 + 1.83 / c) % 1
    bands = "" if calculation == "scf" else " nbnd = 24,\n"
    threshold = "" if diago_threshold is None else f" diago_thr_init = {diago_threshold},\n"
    return f"""&CONTROL
 calculation = '{calculation}',
 prefix = 'lic6', pseudo_dir = '../pseudo', outdir = './tmp',
 disk_io = 'low', verbosity = 'high',
/
&SYSTEM
 ibrav = 0, nat = 7, ntyp = 2,
 ecutwfc = 65, ecutrho = 260,
 occupations = 'smearing', smearing = 'mv', degauss = 0.02,
{bands}/
&ELECTRONS
 conv_thr = 1.0d-9, mixing_beta = 0.3,
{threshold}/
ATOMIC_SPECIES
C 12.011 C.pz-hgh.UPF
Li 6.94 Li.pz-hgh.UPF
CELL_PARAMETERS angstrom
{a:.12f} 0.0 0.0
{-a / 2:.12f} {a * sqrt(3) / 2:.12f} 0.0
0.0 0.0 {c:.12f}
ATOMIC_POSITIONS crystal
{positions}
Li 0.0 0.0 {lithium_z:.12f}
{k_points}"""


def main():
    records = []
    for name in ("C.pz-hgh.UPF", "Li.pz-hgh.UPF"):
        path = RUNS / "pseudo" / name
        contents = path.read_bytes()
        if b"<UPF" not in contents or b"SLA-PZ-NOGX-NOGC" not in contents:
            raise ValueError(f"Unexpected pseudopotential format or functional: {path}")
        records.append(f"{sha256(contents).hexdigest()}  {path.relative_to(ROOT).as_posix()}")
    for name, (a, c, scf, dos) in SYSTEMS.items():
        folder = RUNS / name
        (folder / "tmp").mkdir(parents=True, exist_ok=True)
        inputs = {
            "scf.in": pw_input("scf", a, c, uniform_grid(scf)),
            "bands.in": pw_input("bands", a, c, BAND_PATH),
            "nscf.in": pw_input("nscf", a, c, uniform_grid(dos),
                                diago_threshold="1.0d-7" if name == "mono-lic6" else None),
            "bands_pp.in": "&BANDS prefix='lic6', outdir='./tmp', filband='lic6.bands.dat', lsym=.false. /\n",
            "proj.in": "&PROJWFC prefix='lic6', outdir='./tmp', lsym=.false., filproj='lic6.proj' /\n",
            "dos.in": "&DOS prefix='lic6', outdir='./tmp', fildos='lic6.dos', DeltaE=0.02 /\n",
        }
        for filename, contents in inputs.items():
            (folder / filename).write_text(contents, encoding="ascii", newline="\n")
        print(f"Prepared {name}: {len(inputs)} inputs")
    phonon = RUNS / "mono-phonon"
    (phonon / "tmp").mkdir(parents=True, exist_ok=True)
    (phonon / "scf.in").write_bytes((RUNS / "mono-lic6" / "scf.in").read_bytes())
    (phonon / "ph.in").write_text(
        "LiC6 monolayer Gamma phonons\n"
        "&INPUTPH prefix='lic6', outdir='./tmp', tr2_ph=1.0d-14,\n"
        " ldisp=.false., fildyn='lic6.gamma.dyn' /\n0.0 0.0 0.0\n",
        encoding="ascii", newline="\n",
    )
    (ROOT / "docs" / "superconductivity" / "pseudopotential-sha256.txt").write_text(
        "\n".join(records) + "\n", encoding="ascii", newline="\n"
    )


if __name__ == "__main__":
    main()
