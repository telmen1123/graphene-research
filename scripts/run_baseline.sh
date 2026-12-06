#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
DATA="$ROOT/runs/graphene"
for x in pw.x bands.x dos.x; do command -v "$x" >/dev/null || { echo "Missing: $x" >&2; exit 1; }; done
[ -f "$DATA/pseudo/C.pbe-n-rrkjus_psl.0.1.UPF" ] || { echo "Pseudopotential missing" >&2; exit 1; }
[ -d "$DATA/tmp" ] || { echo "Expected $DATA/tmp; see README" >&2; exit 1; }
echo "WARNING: This runs the BOOK BASELINE, not a validated convergence configuration."
read -rp 'Has a researcher APPROVED these exact inputs? Type APPROVED: ' approval
[ "$approval" = 'APPROVED' ] || { echo 'Cancelled'; exit 1; }
cd "$DATA/bands"
pw.x -in scf.in > scf.out
grep -q 'JOB DONE' scf.out
pw.x -in nscf.in > nscf.out
grep -q 'JOB DONE' nscf.out
bands.x -in bands.in > bands.out
grep -q 'JOB DONE' bands.out
cd "$DATA/edos"
pw.x -in scf.in > scf.out
grep -q 'JOB DONE' scf.out
pw.x -in nscf.in > nscf.out
grep -q 'JOB DONE' nscf.out
dos.x -in dos.in > dos.out
grep -q 'JOB DONE' dos.out
printf '\nBand: %s\nDOS: %s\n' "$DATA/bands/gr.bands.gnu" "$DATA/edos/gr.dos"
