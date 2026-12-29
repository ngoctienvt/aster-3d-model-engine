"""Apply lossy WebP to Godot texture sidecars outside icons and UI."""

import argparse
import re
from pathlib import Path


def update_params(data: bytes, quality: str) -> bytes:
    values = {
        b'compress/mode': b'1',
        b'compress/lossy_quality': quality.encode('ascii'),
        b'mipmaps/generate': b'true',
    }
    lines = data.splitlines(keepends=True)
    in_params = False
    for index, line in enumerate(lines):
        if line.lstrip().startswith(b'['):
            in_params = line.strip() == b'[params]'
        if not in_params:
            continue
        key = line.partition(b'=')[0].strip()
        if key in values:
            lines[index], count = re.subn(
                rb'(?<==)([ \t]*)[^\s;#]+', rb'\g<1>' + values[key], line, count=1
            )
            if count:
                del values[key]
    if values:
        raise ValueError(f'Missing texture parameters: {list(values)}')
    return b''.join(lines)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('assets', type=Path, help='cultivation-together asset directory')
    parser.add_argument('--quality', choices=['0.85', '0.80'], default='0.85')
    args = parser.parse_args()
    if not args.assets.is_dir():
        parser.error('Expected an asset directory')
    changes = {}
    checked = 0
    for path in args.assets.rglob('*.import'):
        if not path.name.lower().endswith(('.png.import', '.jpg.import')):
            continue
        if {'icons', 'ui'}.intersection(part.lower() for part in path.parent.parts):
            continue
        if path.is_symlink() or not path.resolve().is_relative_to(args.assets.resolve()):
            parser.error(f'Unexpected linked path: {path}')
        original = path.read_bytes()
        try:
            updated = update_params(original, args.quality)
        except ValueError as error:
            parser.error(f'{path}: {error}')
        checked += 1
        if updated != original:
            changes[path] = updated
    for path, data in changes.items():
        path.write_bytes(data)
    print(f'Updated {len(changes)} of {checked} textures at quality {args.quality}')


if __name__ == '__main__':
    main()
