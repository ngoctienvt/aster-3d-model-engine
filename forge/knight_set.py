"""Build the whole heavy knight trial set into props/out/knight: python forge/knight_set.py [piece ...]"""
import sys
from concurrent.futures import ProcessPoolExecutor
from pathlib import Path
import knight
import knight_arsenal
import knight_harness

PARTS = {'knight-chest': knight.chest, 'knight-arms': knight.arms, 'knight-shoulders': knight.shoulders,
         'knight-helm': knight_harness.helm, 'knight-legs': knight_harness.legs, 'knight-boots': knight_harness.boots,
         'knight-sword': knight_arsenal.sword, 'knight-shield': knight_arsenal.shield}
OUT = Path(__file__).resolve().parents[1] / 'props/out/knight'


def make(name):
    from glb import Part
    import occlusion
    part = Part(name)
    part.hand = 'plate'                        # The fingers of the gauntlet are steel.
    PARTS[name](part)
    occlusion.bake(part)
    return name, part.save(OUT / (name + '.glb'))


if __name__ == '__main__':
    OUT.mkdir(parents=True, exist_ok=True)
    wanted = ['knight-' + n for n in sys.argv[1:]] or list(PARTS)
    with ProcessPoolExecutor(4) as pool:
        for name, info in pool.map(make, wanted):
            print(name, info['triangles'], 'triangles')
