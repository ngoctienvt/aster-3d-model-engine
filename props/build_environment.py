"""Generic Multi-Biome Environment Builder (Marmor 0.8.0 + Blender 5.2 Cycles + props/check.py).

Drives any collection declared under `recipes/<collection>/kit.json` (both Marmor architectural kits and
`blenderProps` organic recipes) so new maps/biomes build and validate with one command.

Usage:
  python props/build_environment.py <collection> [--only id1,id2] [--skip-marmor] [--skip-blender] [--device CPU]
"""
import argparse
import json
import os
import subprocess
import sys
from pathlib import Path

ENGINE_ROOT = Path(__file__).resolve().parent.parent
BLENDER = os.environ.get('BLENDER_BIN', r'C:\Program Files\Blender Foundation\Blender 5.2\blender.exe')
FORGE = ENGINE_ROOT / 'props' / 'forge.py'
CHECK = ENGINE_ROOT / 'props' / 'check.py'
COMPILE_MARMOR = ENGINE_ROOT / 'three' / 'compile-environment.mjs'


def run_marmor(collection: str, only: set[str] | None, marmor_ids: set[str]):
    if only is not None:
        targets = sorted(only & marmor_ids)
        if not targets:
            return
        for tid in targets:
            print(f'\n=== MARMOR {collection}/{tid} ===', flush=True)
            r = subprocess.run(['node', str(COMPILE_MARMOR), collection, '--only', tid], check=False)
            if r.returncode != 0:
                sys.exit(r.returncode)
    else:
        print(f'\n=== MARMOR {collection} (all) ===', flush=True)
        r = subprocess.run(['node', str(COMPILE_MARMOR), collection], check=False)
        if r.returncode != 0:
            sys.exit(r.returncode)


def run_blender(blender_props: list[dict], only: set[str] | None, device: str):
    env = os.environ.copy()
    env['PROP_DEVICE'] = device
    for entry in blender_props:
        name = entry['id']
        size = int(entry.get('size', 512))
        if only is not None and name not in only:
            continue
        print(f'\n=== BLENDER BAKE {name} ({size}px, {device}) ===', flush=True)
        r = subprocess.run(
            [BLENDER, '-b', '--factory-startup', '-P', str(FORGE), '--', name, str(size)],
            env=env, capture_output=True, text=True,
        )
        for line in r.stdout.splitlines():
            if line.startswith(('BAKE ', 'PROP ')):
                print(line, flush=True)
        if r.returncode != 0:
            print('STDERR:', r.stderr[-2000:], flush=True)
            sys.exit(r.returncode)
        c = subprocess.run([sys.executable, str(CHECK), name], capture_output=True, text=True)
        print(c.stdout.strip(), flush=True)
        if c.returncode != 0:
            print('CHECK FAILED:', c.stderr, flush=True)
            sys.exit(c.returncode)


def main():
    p = argparse.ArgumentParser(description='Build Marmor + Blender environment kits from recipes/<collection>/kit.json')
    p.add_argument('collection', help='Collection folder under recipes/ (e.g. ice-cathedral)')
    p.add_argument('--only', help='Comma-separated asset IDs to rebuild')
    p.add_argument('--skip-marmor', action='store_true')
    p.add_argument('--skip-blender', action='store_true')
    p.add_argument('--device', default='CPU', choices=['CPU', 'GPU'])
    args = p.parse_args()

    kit_path = ENGINE_ROOT / 'recipes' / args.collection / 'kit.json'
    if not kit_path.exists():
        sys.exit(f'Missing kit manifest: {kit_path}')
    kit = json.loads(kit_path.read_text(encoding='utf-8'))
    only = set(args.only.split(',')) if args.only else None
    marmor_ids = {a['id'] for a in kit.get('assets', [])}
    blender_props = kit.get('blenderProps', [])

    if not args.skip_marmor:
        run_marmor(args.collection, only, marmor_ids)
    if not args.skip_blender and blender_props:
        run_blender(blender_props, only, args.device)
    print(f'\nENVIRONMENT_BUILD_OK: {args.collection}', flush=True)


if __name__ == '__main__':
    main()
