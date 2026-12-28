"""Validate modular ink recipes: part existence and 4-of-7 uniqueness across named characters."""
from pathlib import Path
import json
import sys
import argparse

from ink_catalog import (
    ROOT, BODY_PRESETS, FACE_SHAPES, EYES, BROWS, NOSES, MOUTHS,
    SKIN_TONES, IRIS_COLORS, MARKS, FRINGES, BACK_HAIRS, HAIR_COLORS,
    HAIR_STREAKS, BEARDS, ORNAMENTS, OUTFITS, CLOTH_PALETTES, PRINTS, TIERS,
)

RECIPES_DIR = ROOT / 'recipes/ink'
LAYERS_DIR = ROOT / 'art/ink/layers'
PARTS_DIR = ROOT / 'godot/character/parts'

UNIQUENESS_KEYS = (
    ('face', 'shape'),
    ('face', 'eyes'),
    ('hair', 'fringe'),
    ('hair', 'back'),
    ('body', 'preset'),
    ('outfit', 'robe'),
    ('outfit', 'palette'),
)


def _get(d: dict, path: tuple[str, ...]):
    cur = d
    for k in path:
        if not isinstance(cur, dict) or k not in cur:
            return None
        cur = cur[k]
    return cur


def check_recipe(path: Path, check_assets: bool = True) -> list[str]:
    errors: list[str] = []
    try:
        r = json.loads(path.read_text(encoding='utf-8'))
    except Exception as e:
        return [f'{path.name}: invalid JSON: {e}']

    rid = r.get('id')
    if not rid or rid != path.stem:
        errors.append(f'{path.name}: id "{rid}" must match filename "{path.stem}"')

    tier = r.get('tier', 'hero')
    if tier not in TIERS:
        errors.append(f'{path.name}: unknown tier "{tier}"')

    # Body
    body = r.get('body', {})
    bpreset = body.get('preset')
    if bpreset not in BODY_PRESETS:
        errors.append(f'{path.name}: unknown body.preset "{bpreset}"')

    # Face
    face = r.get('face', {})
    for field, valid in (
        ('shape', FACE_SHAPES), ('eyes', EYES), ('brows', BROWS),
        ('nose', NOSES), ('mouth', MOUTHS), ('skin', SKIN_TONES), ('iris', IRIS_COLORS),
    ):
        val = face.get(field)
        if val not in valid:
            errors.append(f'{path.name}: unknown face.{field} "{val}"')
    age = face.get('age', 1)
    if age not in (0, 1, 2, 3):
        errors.append(f'{path.name}: face.age must be 0..3, got {age}')
    for m in face.get('marks', []):
        mid = m if isinstance(m, str) else m.get('id')
        if mid not in MARKS:
            errors.append(f'{path.name}: unknown mark "{mid}"')

    # Hair
    hair = r.get('hair', {})
    if hair.get('fringe') not in FRINGES:
        errors.append(f'{path.name}: unknown hair.fringe "{hair.get("fringe")}"')
    if hair.get('back') not in BACK_HAIRS:
        errors.append(f'{path.name}: unknown hair.back "{hair.get("back")}"')
    if hair.get('color') not in HAIR_COLORS:
        errors.append(f'{path.name}: unknown hair.color "{hair.get("color")}"')
    streak = hair.get('streak')
    if streak and streak not in HAIR_STREAKS:
        errors.append(f'{path.name}: unknown hair.streak "{streak}"')
    orn = hair.get('ornament')
    if orn and orn not in ORNAMENTS:
        errors.append(f'{path.name}: unknown hair.ornament "{orn}"')

    # Beard
    beard = r.get('beard')
    if beard and beard not in BEARDS:
        errors.append(f'{path.name}: unknown beard "{beard}"')

    # Outfit
    outfit = r.get('outfit', {})
    if outfit.get('robe') not in OUTFITS:
        errors.append(f'{path.name}: unknown outfit.robe "{outfit.get("robe")}"')
    if outfit.get('palette') not in CLOTH_PALETTES:
        errors.append(f'{path.name}: unknown outfit.palette "{outfit.get("palette")}"')
    if outfit.get('print') not in PRINTS:
        errors.append(f'{path.name}: unknown outfit.print "{outfit.get("print")}"')

    # Check actual files on disk if requested.
    if check_assets:
        for cat, key in (('eyes', 'eyes'), ('brows', 'brows'), ('nose', 'nose'), ('mouth', 'mouth')):
            val = face.get(key)
            if val and not (LAYERS_DIR / f'{cat}/{val}.png').exists():
                errors.append(f'{path.name}: missing face layer art/ink/layers/{cat}/{val}.png')
        fr = hair.get('fringe')
        if fr and fr != 'khong' and not (PARTS_DIR / f'ink-fringe-{fr}.res').exists():
            errors.append(f'{path.name}: missing baked mesh godot/character/parts/ink-fringe-{fr}.res')
        bk = hair.get('back')
        if bk and bk != 'troc' and not (PARTS_DIR / f'ink-hair-{bk}.res').exists():
            errors.append(f'{path.name}: missing baked mesh godot/character/parts/ink-hair-{bk}.res')

    return errors


def check_uniqueness(recipes: list[dict]) -> list[str]:
    """Named characters (non-villager/non-generic) must differ in >= 4 of 7 attributes."""
    named = [r for r in recipes if r.get('tier', 'npc') not in ('villager',) and not r.get('id', '').startswith('dan-lang-')]
    errors: list[str] = []
    for i in range(len(named)):
        for j in range(i + 1, len(named)):
            a, b = named[i], named[j]
            diffs = sum(1 for k in UNIQUENESS_KEYS if _get(a, k) != _get(b, k))
            if diffs < 4:
                same = ['.'.join(k) for k in UNIQUENESS_KEYS if _get(a, k) == _get(b, k)]
                errors.append(f'Too similar ({diffs}/7 diffs, need >=4): {a["id"]} vs {b["id"]} (same: {", ".join(same)})')
    return errors


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument('files', nargs='*', type=Path, help='Specific recipe files (default: all recipes/ink/*.json)')
    ap.add_argument('--no-assets', action='store_true', help='Skip checking baked .res and layer .png files on disk')
    args = ap.parse_args()

    paths = args.files or sorted(RECIPES_DIR.glob('*.json'))
    if not paths:
        print('No recipe files found.')
        sys.exit(1)

    errors: list[str] = []
    loaded: list[dict] = []
    for p in paths:
        errs = check_recipe(p, check_assets=not args.no_assets)
        errors.extend(errs)
        if not errs:
            loaded.append(json.loads(p.read_text(encoding='utf-8')))

    errors.extend(check_uniqueness(loaded))
    if errors:
        for e in errors:
            print('ERROR:', e)
        print(f'RECIPE_CHECK_FAILED errors={len(errors)} checked={len(paths)}')
        sys.exit(1)
    print(f'RECIPE_CHECK_OK checked={len(paths)}')


if __name__ == '__main__':
    main()
