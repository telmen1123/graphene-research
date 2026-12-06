#!/usr/bin/env python3
"""Generate (but DO NOT RUN) isolated QE SCF convergence inputs from book example."""
from pathlib import Path
import argparse, hashlib, json, os, re

p=argparse.ArgumentParser()
p.add_argument('--root',type=Path,default=Path('runs/graphene'))
p.add_argument('--output',type=Path,default=Path('experiments/convergence'))
a=p.parse_args()
source=a.root.resolve()/'bands/scf.in'
pseudo=(a.root.resolve()/'pseudo')
original=source.read_text()
assert "C.pbe-n-rrkjus_psl.0.1.UPF" in original
assert (pseudo/'C.pbe-n-rrkjus_psl.0.1.UPF').exists(), 'Pseudopotential unavailable'
# SCF energy convergence only; band/DOS properties need additional verification.
tests=[('ecut',x,12) for x in (30,40,50,60)] + [('kmesh',50,x) for x in (6,12,18,24)]
manifest=[]
for typ,ecut,k in tests:
    name=f'{typ}_ecut{ecut}_k{k}'
    folder=a.output/name
    folder.mkdir(parents=True,exist_ok=True)
    (folder/'tmp').mkdir(exist_ok=True)
    pseudo_path = Path(os.path.relpath(pseudo, folder)).as_posix()
    text=original
    text=re.sub(r"pseudo_dir\s*=\s*'[^']*'",lambda _: f"pseudo_dir = '{pseudo_path}/'",text,count=1)
    text=re.sub(r"outdir\s*=\s*'[^']*'","outdir = './tmp/'",text,count=1)
    text,n1=re.subn(r"ecutwfc\s*=\s*\d+(?:\.\d+)?",f"ecutwfc = {ecut}\n  ecutrho = {ecut*8}",text,count=1)
    assert n1==1
    text,n2=re.subn(r'K_POINTS \(automatic\)\s*\n\s*\d+\s+\d+\s+\d+\s+\d+\s+\d+\s+\d+',f'K_POINTS (automatic)\n{k} {k} 1 0 0 0',text,count=1)
    assert n2==1
    dest=folder/'scf.in';dest.write_bytes(text.encode())
    manifest.append({'name':name,'input':str(dest),'ecutwfc_Ry':ecut,'ecutrho_Ry':ecut*8,'kmesh':[k,k,1],
                     'input_sha256':hashlib.sha256(text.encode()).hexdigest(),'status':'NOT_RUN'})
a.output.mkdir(parents=True,exist_ok=True)
res=a.output/'manifest.json';res.write_text(json.dumps({'intent':'preparation_only_not_executed','runs':manifest},indent=2))
print(f'Prepared {len(manifest)} input files in {a.output}. NO CALCULATIONS EXECUTED.')
print(f'Manifest: {res}')
