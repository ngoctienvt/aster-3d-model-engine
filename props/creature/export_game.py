"""Export a built creature from props/out/<name>/next/ to a game-ready GLB with ink-creature materials & game clips.

Usage: python props/creature/export_game.py <name> <dest.glb> [--src DIR] [--tex-size 1024]
"""
import argparse
import os
import shutil
import subprocess
import tempfile
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parents[2]
BLENDER = Path(r'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe')


def export(name, dest, src=None, tex_size=None):
    src = Path(src) if src else (ROOT / 'props' / 'out' / name / 'next')
    dest = Path(dest)
    dest.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory() as tmp:
        work = Path(tmp)
        for p in src.iterdir():
            if p.suffix in ('.npz', '.json', '.png'):
                if tex_size and p.suffix == '.png':
                    im = Image.open(p)
                    if max(im.size) > tex_size:
                        scale = tex_size / max(im.size)
                        im = im.resize((max(16, int(im.size[0] * scale)), max(16, int(im.size[1] * scale))), Image.LANCZOS)
                        im.save(work / p.name, optimize=True)
                        continue
                shutil.copy2(p, work / p.name)
        env = {**os.environ, 'GAME_OUT': str(dest)}
        cmd = [str(BLENDER), '-b', '--factory-startup', '--python-exit-code', '1',
               '-P', str(ROOT / 'props' / 'creature' / 'rig.py'), '--', str(work)]
        res = subprocess.run(cmd, cwd=ROOT, capture_output=True, text=True, encoding='utf8', errors='replace', env=env)
        for line in (res.stdout + res.stderr).splitlines():
            if any(k in line for k in ('FEET', 'RIG', 'Error', 'Traceback')):
                print(line)
        if res.returncode != 0:
            raise SystemExit(f'Export failed for {name}:\n' + '\n'.join((res.stdout + res.stderr).splitlines()[-15:]))


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('name')
    ap.add_argument('dest')
    ap.add_argument('--src')
    ap.add_argument('--tex-size', type=int)
    a = ap.parse_args()
    export(a.name, a.dest, a.src, a.tex_size)
