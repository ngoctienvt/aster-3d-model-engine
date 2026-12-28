"""Generate the 5 remaining gold embroidery print textures (song, hoa-mai, day-leo, hac, la-cay) via gpt-image-2."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import subprocess

ROOT = Path(__file__).resolve().parents[1]
PRINT_DIR = ROOT / 'art/ink/library/print'
BASH = r'C:\Program Files\Git\bin\bash.exe'

SPECS = [
    ('song', 'traditional Chinese rolling sea waves and swirling water foam border pattern'),
    ('hoa-mai', 'delicate winter plum blossom branches with five-petal flowers and buds'),
    ('day-leo', 'sinuous thorny crimson-gold creeping vines with sharp leaves and tendrils'),
    ('hac', 'graceful soaring immortal cranes among wispy auspicious clouds'),
    ('la-cay', 'scattered autumn maple and willow leaves drifting in the wind'),
]

TEMPLATE = (
    "Flat orthographic texture asset on pure solid black background #000000. Crisp antique-gold {motif},\n"
    "satin-stitch embroidery, confident calligraphic lines, sharp edges, generous black space.\n"
    "No fabric, no mannequin, no frame, no text, no watermark.\n"
)


def run_one(pid: str, motif: str) -> str:
    txt = PRINT_DIR / f'{pid}.txt'
    out = PRINT_DIR / f'{pid}.png'
    txt.write_text(TEMPLATE.format(motif=motif), encoding='utf-8')
    if out.exists() and out.stat().st_size > 10000:
        return f'SKIP {pid} (exists)'
    cmd = (
        f'cd /d/3D\\ Model\\ Engine && '
        f'S="$HOME/.codex/skills/image-api-endpoint/scripts/image_api.sh" && '
        f'bash "$S" generate --prompt-file art/ink/library/print/{pid}.txt '
        f'--out art/ink/library/print/{pid}.png --size 1024x1024 --quality high --force'
    )
    res = subprocess.run([BASH, '-lc', cmd], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f'{pid} failed: {res.stderr or res.stdout}')
    return f'OK {pid}: {res.stdout.strip()}'


def main() -> None:
    PRINT_DIR.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=5) as ex:
        futs = {ex.submit(run_one, *s): s[0] for s in SPECS}
        for fut in as_completed(futs):
            print(fut.result(), flush=True)


if __name__ == '__main__':
    main()
