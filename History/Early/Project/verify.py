"""Run isolated module suites from a clean checkout. Does not run a game engine."""
import subprocess,sys
from pathlib import Path
root=Path(__file__).resolve().parent
for folder in ['ref01','primitives','tools','.']:
    print('Verifying',folder,flush=True)
    extra=['-s','tests'] if folder=='.' else []
    subprocess.run([sys.executable,'-B','-m','unittest','discover',*extra],cwd=root/folder,check=True)
