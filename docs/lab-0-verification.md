# Lab 0 verification

| Deliverable | Evidence |
| --- | --- |
| Python and Conda | Conda 26.9.4 and Python 3.11.18 verified. NumPy, Matplotlib, pandas, pytest, and pymatgen imports passed in the workspace-local `graphene-qe` environment. |
| Quantum ESPRESSO | Windows build 7.5. The PWSCF, BANDS, and DOS programs each printed their version banner. Executables are in `../.lab0-tools/qe/bin/` as `pw.exe`, `bands.exe`, and `dos.exe`. |
| OpenClaw agent | `openclaw agents list --bindings` listed the dedicated `graphene` workspace. Its Telegram account binding is `telegram:graphene`. |
| Research skills | `openclaw skills check --agent graphene` showed `graphene-research`, `dft-qe`, and `pymatgen-structure` as ready and visible. |
| Telegram | After pairing and updating the agent model, the Graphene Lab 0 bot responded to the project status request. It reported the QE-SSP inputs, wiki, and eight convergence cases. |
| Calculation inputs | [SCF and bands](../runs/graphene/bands), [DOS](../runs/graphene/edos), and [carbon pseudopotential SHA-256](pseudopotential-sha256.txt). |
| Optional convergence preparation | [Manifest](../experiments/convergence/manifest.json) lists eight inputs with verified hashes and states of `NOT_RUN`. |
| Research proposal | [Research proposal](research-proposal.md). |
| GitHub | [Private repository](https://github.com/telmen1123/graphene-research). |

## Sources

- QE-SSP revision `7b4af1948e9dde3a77e168d43c22fd5251361bc8`.
- Computational Chemistry Agent Skills revision `8ab83a96292bb4d13ba7e4a2b015015f0332e8cc`.
- [Quantum ESPRESSO 7.5 Windows build](https://github.com/QMatSuite/quantum-espresso-windows-exe/releases/tag/qe-7.5-win-oneapi-msmpi).
