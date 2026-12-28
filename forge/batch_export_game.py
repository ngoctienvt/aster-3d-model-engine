"""Mix faces for all 41 recipes and export all 29 named characters (4 players + 25 NPCs) to the game."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import json
import subprocess
import sys

from ink_face_mix import mix_face, skin_tint_for
from ink_catalog import SKIN_TONES

ROOT = Path(__file__).resolve().parents[1]
RECIPES_DIR = ROOT / 'recipes/ink'
GAME_CHARS = Path(r'E:\ImmortalCultivation\game\Assets\characters')
GODOT = Path.home() / r'Desktop\Godot_v4.8-stable_win64.exe\Godot_v4.8-stable_win64_console.exe'


def export_one(recipe_path: Path) -> dict:
    r = json.loads(recipe_path.read_text(encoding='utf-8'))
    rid = r['id']
    out_glb = GAME_CHARS / f'{rid}.glb'
    cmd = [
        str(GODOT), '--headless', '--path', str(ROOT / 'godot'),
        '--script', 'res://tools/export_game.gd', '--',
        str(out_glb).replace('\\', '/'),
        f'recipe=recipes/ink/{rid}.json',
    ]
    res = subprocess.run(cmd, capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f'Export failed for {rid}:\n{res.stdout}\n{res.stderr}')
    info = {}
    for line in res.stdout.splitlines():
        if line.startswith('GAME_EXPORT '):
            info = json.loads(line[len('GAME_EXPORT '):])
    info['id'] = rid
    info['skin_hex'] = SKIN_TONES.get(r['face'].get('skin', 'nga'), 'f8dcc9')
    return info


def main() -> None:
    recipes = sorted(RECIPES_DIR.glob('*.json'))
    print(f'Mixing faces for {len(recipes)} recipes...', flush=True)
    for p in recipes:
        r = json.loads(p.read_text(encoding='utf-8'))
        mix_face(r)
    print(f'Mixed all {len(recipes)} faces.', flush=True)

    # Export all 29 named characters (4 players + 25 NPCs) to the game Assets/characters/
    named = [p for p in recipes if not p.stem.startswith('dan-lang-')]
    print(f'Exporting {len(named)} named characters to {GAME_CHARS}...', flush=True)
    results = []
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(export_one, p): p.stem for p in named}
        for fut in as_completed(futs):
            info = fut.result()
            results.append(info)
            print(f'  EXPORTED {info["id"]}: {info.get("triangles", "?")} tris', flush=True)

    results.sort(key=lambda d: d['id'])
    summary_path = ROOT / 'logs/phaseG/export-summary.json'
    summary_path.parent.mkdir(parents=True, exist_ok=True)
    summary_path.write_text(json.dumps(results, indent=2) + '\n', encoding='utf-8')
    print(f'BATCH_EXPORT_OK count={len(results)} summary={summary_path}')


if __name__ == '__main__':
    main()
