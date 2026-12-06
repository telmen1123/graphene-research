# Research proposal

## Question
Can an AI-managed QE workflow reproduce graphene's K-point Dirac crossing and a DOS minimum near E_F?

## Study structure
Reference: QE-SSP example; list atom positions, cell, vacuum, PP filename and hash.

## Evidence-based success criteria
- [ ] Original structure and PP are traceable
- [ ] SCF job terminates with JOB DONE and energy is recorded
- [ ] Cutoff/k-grid convergence tables with fixed other settings
- [ ] Band diagram on Γ–K–M–Γ from original QE data
- [ ] DOS on dense uniform mesh from original QE data
- [ ] Report links inputs, outputs, figures, and literature
- [ ] All agent shell executions require researcher approval

## Out of scope
No claim of new material discovery; no artificial bandgap for pristine graphene; no unverified reproduction of experimental ARPES overlay.


## Problem and users

Graphene calculations require consistent input files and a traceable link between each result and its settings. The primary users are capstone students preparing QE jobs and instructors reviewing their evidence.

## User story

As a capstone student, I want the agent to show me the inputs and execution plan before an SCF job so that I can check the scientific parameters and decide whether to approve the run.

## Acceptance criteria

- The preflight check reports each required input and records the SHA-256 hash of the carbon pseudopotential.
- The execution plan lists the structure, cutoffs, k-point mesh, smearing, prefix, and output directory. Execution requires explicit researcher approval.
- An approved run records its input hashes, output path, completion status, and final SCF energy when available.

## Implementation scope

Prepare and validate the reference graphene inputs, then reproduce the SCF, band structure, and DOS workflow. Record calculation settings and link the resulting figures to their raw outputs.

## Individual software engineering extension

Add a read-only command that compares the current input hashes against the approved execution plan and reports which files changed before a run.
