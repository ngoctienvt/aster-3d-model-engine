"""Batch-bake all Blender 5.2 organic Ice Cathedral props and verify with props/check.py.

Usage:
  python props/build_ice_props.py [--only name1,name2]
"""
import os
import subprocess
import sys
from pathlib import Path

BLENDER = r"C:\Program Files\Blender Foundation\Blender 5.2\blender.exe"
PROPS_DIR = Path(__file__).resolve().parent
FORGE = PROPS_DIR / "forge.py"
CHECK = PROPS_DIR / "check.py"

RECIPES = [
    ("ice_snowdrift_bank", 512),
    ("ice_boulder_cluster", 512),
    ("ice_column_boss_note", 512),
    ("ice_gate_thorns", 512),
    ("brazier_small", 512),
    ("cathedral_statue_fallen", 1024),
    ("frozen_pine_dead", 512),
    ("glacier_peak_vista", 1024),
]


def main():
    only = None
    for a in sys.argv[1:]:
        if a.startswith("--only="):
            only = set(a.split("=", 1)[1].split(","))
    env = os.environ.copy()
    env["PROP_DEVICE"] = "CPU"
    for name, size in RECIPES:
        if only and name not in only:
            continue
        print(f"\n=== BAKE {name} ({size}px) ===", flush=True)
        r = subprocess.run([BLENDER, "-b", "--factory-startup", "-P", str(FORGE), "--", name, str(size)],
                           env=env, capture_output=True, text=True)
        for line in r.stdout.splitlines():
            if line.startswith(("BAKE ", "PROP ")):
                print(line, flush=True)
        if r.returncode != 0:
            print("STDERR:", r.stderr[-1500:], flush=True)
            sys.exit(r.returncode)
        c = subprocess.run([sys.executable, str(CHECK), name], capture_output=True, text=True)
        print(c.stdout.strip(), flush=True)
        if c.returncode != 0:
            print("CHECK FAILED:", c.stderr, flush=True)
            sys.exit(c.returncode)
    print("\nALL_BLENDER_ICE_PROPS_OK", flush=True)


if __name__ == "__main__":
    main()
