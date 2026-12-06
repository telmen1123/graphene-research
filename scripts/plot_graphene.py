#!/usr/bin/env python3
"""Replot the book's two panels from ACTUAL QE outputs, no dummy data."""
import argparse
from pathlib import Path
import re
import numpy as np
import matplotlib.pyplot as plt

def scf_fermi(path):
    txt = path.read_text(errors="replace")
    m = re.findall(r"the Fermi energy is\s+([+\-\d.]+)\s+ev", txt, re.IGNORECASE)
    if not m:
        raise RuntimeError(f"Fermi energy not found in {path}; inspect log manually")
    return float(m[-1])

def dos_fermi(path):
    header = path.open().readline()
    m = re.search(r"EFermi\s*=\s*([+\-\d.]+)", header, re.IGNORECASE)
    if not m:
        raise RuntimeError(f"DOS Fermi energy missing in {path}; inspect its header")
    return float(m.group(1))

def plot(root, out):
    bands_dir = root / 'bands'
    dos_dir = root / 'edos'
    for p in [bands_dir/'gr.bands.gnu',bands_dir/'scf.out',dos_dir/'gr.dos']:
        if not p.is_file(): raise FileNotFoundError(p)
    e_bands = scf_fermi(bands_dir/'scf.out')
    raw=np.loadtxt(bands_dir/'gr.bands.gnu')
    if raw.ndim!=2 or raw.shape[1]<2: raise ValueError('Unexpected bands GNU format')
    k=np.unique(raw[:,0])
    if k.size!=91 or len(raw)%k.size: raise ValueError(f'Expected 91 path k points, got {k.size}. Verify K_POINTS.')
    bands=raw[:,1].reshape(-1,k.size)
    fig, ax=plt.subplots(figsize=(8,5))
    for band in bands: ax.plot(k,band-e_bands,linewidth=.85,color='tab:blue')
    for i in (40,60):ax.axvline(k[i],linestyle=':',color='gray',linewidth=.8)
    ax.axhline(0,linestyle='--',color='gray',linewidth=.9)
    ax.set_xticks([k[0],k[40],k[60],k[90]],['Γ','K','M','Γ'])
    ax.set_ylabel('Energy − $E_F$ (eV)');ax.set_ylim(-20,20);ax.set_xlim(k[0],k[-1]);ax.set_title('Graphene electronic band structure (QE output)')
    fig.tight_layout(); fig.savefig(out/'graphene_bands.png',dpi=200);fig.savefig(out/'graphene_bands.pdf');plt.close(fig)
    e_dos=dos_fermi(dos_dir/'gr.dos')
    dos=np.loadtxt(dos_dir/'gr.dos',comments='#')
    if dos.ndim!=2 or dos.shape[1]<2:raise ValueError('Unexpected DOS format')
    fig,ax=plt.subplots(figsize=(8,5));ax.plot(dos[:,0]-e_dos,dos[:,1],color='tab:blue',linewidth=.9)
    ax.axvline(0,linestyle='--',color='gray',linewidth=.9)
    ax.set(xlabel='Energy − $E_F$ (eV)',ylabel='DOS (states/eV/unit cell)',title='Graphene electronic density of states (QE output)',xlim=(-20,20))
    fig.tight_layout();fig.savefig(out/'graphene_dos.png',dpi=200);fig.savefig(out/'graphene_dos.pdf');plt.close(fig)
    print(f'Calculated plots saved in {out}. SCF Fermi={e_bands:.6f} eV, DOS Fermi={e_dos:.6f} eV')

if __name__=='__main__':
    p=argparse.ArgumentParser();p.add_argument('--root',type=Path,default=Path('runs/graphene'));p.add_argument('--out',type=Path,default=Path('figures'))
    a=p.parse_args();a.out.mkdir(parents=True,exist_ok=True);plot(a.root,a.out)
