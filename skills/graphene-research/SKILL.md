---
name: graphene-research
description: Stage-wise, approval-gated graphene DFT research workflow using dft-qe, QE, and a separately installed wiki skill.
---
# Graphene research workflow

1. Require an explicitly user-provided structure: use either the structure in `references/QE-SSP/gr/bands/scf.in` (cite source and show cell/positions), or a researcher-approved uploaded CIF.
2. Capture research question, PP provenance/hash, input_dft, lattice, vacuum, cutoff, charge cutoff, k-grid, occupations, degauss, conv_thr, QE version and resource budget.
3. Use installed `dft-qe` to PREPARE input files only. This skill must not be treated as a job-submission engine.
4. Stage a proposed calculation manifest and display diff; DO NOT execute until human approval records exact manifest hash.
5. Allow a human to execute using vetted `scripts/run_baseline.sh` or hand off to a separately audited `dpdisp-submit` for local/HPC execution.
6. Parse actual completed `JOB DONE` logs and data; on failure mark `failed` and never fabricate successful outputs.
7. Produce figures from raw `gr.bands.gnu` and `gr.dos`, using per-run Fermi references.
8. Request human confirmation of convergence, physical interpretation, and report citations.
9. Ingest only verified results into wiki; link DOI, structure, input hash, PP hash, stdout path, graph path and interpretation. Run wiki consistency checks before publishing into user's iCloud Obsidian vault.
10. Never modify folders outside the repository, use unlimited compute, execute downloaded code, or sync scratch data to iCloud without independent human approval.
