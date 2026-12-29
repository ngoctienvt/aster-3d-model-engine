"""Optional local HairDeck inference. No model dependencies in the Aster process."""
from dataclasses import dataclass
from hashlib import sha256
import json
import logging
import os
from pathlib import Path
import subprocess

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
PIECE = 'anime-hairdeck'
RELEASE = '2f954d5cc13185709af45dfa0940d4b9310b838c'
MAX_BYTES = 16 * 1024 * 1024
SOURCE = Path(os.environ.get('ASTER_HAIRDECK_HOME') or ROOT/'.build'/'hairdeck-src').resolve()
MODELS = Path(os.environ.get('HAIRDECK_ROOT') or ROOT/'.build'/'hairdeck-data').resolve()
PYTHON = SOURCE/'.venv'/('Scripts/python.exe' if os.name == 'nt' else 'bin/python')


@dataclass(frozen=True)
class Deck:
    cards: list
    raw: bytes
    origin: dict

    def save(self, directory):
        directory.mkdir(parents=True, exist_ok=True)
        with (directory/'cards.json').open('xb') as out:
            out.write(self.raw)
        with (directory/'source.json').open('x', encoding='utf8') as out:
            json.dump(self.origin, out, indent=2, allow_nan=False)


def matrix(value, columns, limit):
    if not isinstance(value, list) or not 1 <= len(value) <= limit:
        raise ValueError('Invalid HairDeck row count')
    if any(not isinstance(row, list) or len(row) != columns or
           any(type(x) not in (int, float) or not -10 <= x <= 10 for x in row) for row in value):
        raise ValueError('Expected finite numeric HairDeck rows')
    return np.array(value, dtype=float)


def read_cards(path, *, origin=None):
    """Accept the released eight-column cards, never Python objects or pickled tokens."""
    path = Path(path)
    if (path.suffix.lower() != '.json' or str(path).startswith(('//', '\\\\')) or
            ':' in str(path)[len(path.drive):] or not path.is_file() or path.is_symlink()):
        raise ValueError('Expected a local HairDeck cards JSON file')
    with path.open('rb') as stream:
        raw = stream.read(MAX_BYTES + 1)
    if len(raw) > MAX_BYTES:
        raise ValueError('HairDeck JSON exceeds 16 MiB')
    try:
        data = json.loads(raw.decode('utf-8-sig'))
    except (ValueError, RecursionError) as exc:
        raise ValueError('Invalid HairDeck JSON') from exc
    if not isinstance(data, list) or not 1 <= len(data) <= 192:
        raise ValueError('Expected 1 to 192 HairDeck cards')
    cards = []
    total = 0
    for item in data:
        if not isinstance(item, dict) or item.get('shape') not in ('square', 'triangle'):
            raise ValueError('Unknown HairDeck section')
        seq = matrix(item.get('seq'), 8, 256)
        colors = matrix(item['colors'], 3, 64) if 'colors' in item else None
        if colors is not None and (colors.min() < 0 or colors.max() > 1):
            raise ValueError('HairDeck sRGB colors must be in 0..1')
        total += len(seq)
        if (total > 20000 or np.any(abs(seq[:, :3]) > 2) or np.any(seq[:, 3:5] < 0) or
                np.any(seq[:, 3:5] > .35)):
            raise ValueError('HairDeck card outside geometric limits')
        # The upstream mesher also skips decoded cards with fewer than three points.
        if len(seq) >= 3 and np.linalg.norm(np.ptp(seq[:, :3], axis=0)) > 1.e-6:
            cards.append((item['shape'], seq, colors))
    if not cards:
        raise ValueError('No usable HairDeck cards')
    meta = {**(origin or {'method': 'import'}), 'cards_sha256': sha256(raw).hexdigest(),
            'count': len(cards), 'skipped': len(data)-len(cards),
            'colored': sum(c is not None for _, _, c in cards)}
    logging.info('HairDeck %s', meta)
    return Deck(cards, raw, meta)


def generate(image, directory, seed, count=1):
    """One isolated inference call for all seeds. Input paths never become command options."""
    from anime_vision import read_image
    from PIL import Image, ImageOps
    if type(seed) is not int or not 0 <= seed <= 2147483647 or type(count) is not int or not 1 <= count <= 4:
        raise ValueError('Invalid HairDeck seed or sample count')
    cli = SOURCE/'scripts'/'image_to_hair.py'
    if not (PYTHON.is_file() and cli.is_file() and (MODELS/'ckpt/image_model/model.safetensors').is_file()):
        raise RuntimeError('Missing local HairDeck installation. See docs/hairdeck.md or pass cards_seedN.json.')
    image = Path(image)
    directory = Path(directory).absolute()
    read_image(image)
    if not directory.resolve().is_relative_to(ROOT) or directory.exists():
        raise ValueError('Use a new local HairDeck output directory')
    directory.mkdir(parents=True)
    sanitized = directory/'reference.png'
    with Image.open(image, formats=['PNG', 'JPEG', 'WEBP']) as im:
        pixels = ImageOps.exif_transpose(im).convert('RGBA')
        pixels.info.clear()
        pixels.save(sanitized)
    env = dict(os.environ, HAIRDECK_ROOT=str(MODELS), HF_HUB_OFFLINE='1', HF_HUB_DISABLE_TELEMETRY='1',
               PYTHONUTF8='1', PYTHONNOUSERSITE='1', PYTHONDONTWRITEBYTECODE='1')
    env.pop('PYTHONPATH', None)
    cmd = [PYTHON, cli, sanitized, '--out', directory, '--seed', str(seed), '--n', str(count), '--no-chains']
    log = directory/'debug.log'
    logging.info('Generating %s local HairDeck sample(s), seed %d, log %s', count, seed, log)
    with log.open('xb') as stream:
        try:
            result = subprocess.run(cmd, cwd=SOURCE, env=env, stdout=stream, stderr=subprocess.STDOUT,
                                    stdin=subprocess.DEVNULL, timeout=1800, check=False)
        except (OSError, subprocess.TimeoutExpired) as exc:
            raise RuntimeError(f'HairDeck could not finish. See {log}') from exc
    if result.returncode:
        raise RuntimeError(f'HairDeck exit {result.returncode}. See {log}')
    info_path = directory/'reference'/'info.json'
    if not info_path.is_file() or info_path.stat().st_size > 2_000_000:
        raise RuntimeError(f'Missing HairDeck run report. See {log}')
    info = json.loads(info_path.read_text(encoding='utf8'))
    if not info.get('ok'):
        raise RuntimeError(f'HairDeck could not isolate this hairstyle. See {log}')
    logging.info('HairDeck preprocessing: %s, timings: %s', info.get('status'), info.get('timings'))
    if info.get('notes'):
        logging.warning('HairDeck reported %s note(s). See %s', len(info['notes']), info_path)
    variants = []
    digest = sha256(image.read_bytes()).hexdigest()
    for n in range(seed, seed+count):
        path = directory/'reference'/f'cards_seed{n}.json'
        if not path.is_file():
            logging.warning('No HairDeck result at seed %d', n)
            continue
        origin = {'method': 'image', 'seed': n, 'image_sha256': digest, 'interface': RELEASE}
        try:
            variants.append(read_cards(path, origin=origin))
        except ValueError as exc:
            logging.warning('Rejected HairDeck sample %d: %s', n, exc)
    if not variants:
        raise RuntimeError(f'No hair produced. See {log}')
    return variants
