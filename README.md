# Graphene AI Capstone — starter kit

Four Fridays: 2026-11-20, 11-27, 12-04, 12-11.

The original starter archive ships without pseudopotentials. This prepared Lab 0 workspace includes the QE-SSP graphene inputs and carbon pseudopotential under `runs/graphene/`. See `docs/pseudopotential-sha256.txt` for the verified hash. The convergence manifest records eight prepared inputs with status `NOT_RUN`.
Real outputs must come from an actual installation of Quantum ESPRESSO.

## Install / prepare

1. Install Miniforge and run `conda create -n graphene-qe -c conda-forge qe python=3.11 numpy matplotlib -y`, then `conda activate graphene-qe`.
2. Check `command -v pw.x bands.x dos.x`; check `pw.x -h` if available.
3. From the root of the scaffold: `git clone https://github.com/nguyen-group/QE-SSP.git references/QE-SSP`.
4. Copy just the graphene example directories into **runs/graphene** with:

```bash
mkdir -p runs/graphene
cp -R references/QE-SSP/gr/pseudo runs/graphene/
cp -R references/QE-SSP/gr/bands runs/graphene/
cp -R references/QE-SSP/gr/edos runs/graphene/
mkdir -p runs/graphene/tmp
```

5. Have the instructor approve **structure, pseudopotential, ecutwfc, ecutrho, k-points, smearing, prefix/outdir** before executing.
6. After approval, manually run `bash scripts/run_baseline.sh`. This script is intentionally NOT invoked by the OpenClaw skill.
7. Plot using `python scripts/plot_graphene.py --root runs/graphene`.
8. Open `wiki/` in Obsidian or copy approved wiki markdown into the existing SecondBrain vault.

The book's baseline uses 40 Ry, 12x12x1 SCF mesh, 48x48x1 DOS NSCF mesh, and 91 high-symmetry-path k points. Cutoff and mesh are illustrative starting points, **not** a substitute for convergence studies.

## Sprints
- Nov 20: Literature, structure and SCF approval
- Nov 27: Cutoff, density cutoff, k-mesh convergence
- Dec 4: Band structure and DOS runs and plots
- Dec 11: Reproducibility, wiki audit, final defense

**Never** run unreviewed agent-generated shell scripts. Keep raw outputs read-only after completion. Version-control inputs and summaries; do not sync QE scratch directories via iCloud.

References:
- N. T. Hung et al., *Quantum ESPRESSO Course for Solid-State Physics* (2023), Figures 3.14 and 3.15.
- https://github.com/nguyen-group/QE-SSP
- https://github.com/jinzhezenggroup/computational-chemistry-agent-skills
- https://doi.org/10.1021/acs.jctc.6c00622

## Input-only convergence automation

After copying the official example, run:

```bash
python scripts/prepare_convergence.py --root runs/graphene --output experiments/convergence
cat experiments/convergence/manifest.json
```

The generator prepares eight independent SCF inputs and records SHA-256 hashes; it never runs QE. **The researcher must inspect and approve** them. Then run one approved task manually from its directory, for example:

```bash
cd experiments/convergence/ecut_ecut30_k12
pw.x -in scf.in > scf.out
rg 'JOB DONE|!    total energy' scf.out
```

Choose production values only after numerical comparisons and independent scientific review.
