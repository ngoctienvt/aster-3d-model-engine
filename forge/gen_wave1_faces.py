"""Generate Wave-1 face reference variants in parallel using image_api.sh (gpt-image-2)."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]
FACE_DIR = ROOT / 'art/ink/library/face'
BASH = r'C:\Program Files\Git\bin\bash.exe'

HEADER = (
    "Edit this character face reference. Keep EXACTLY the same framing, camera, head size, head position,\n"
    "eye height, mouth height, chin position, symmetry, flat lighting and plain off-white background.\n"
    "Hair stays fully pulled back, no bangs, ears visible.\n"
    "Same art style: premium anime donghua illustration, clean cel shading, crisp ink line art, smooth skin.\n"
)
FOOTER = "The result must read as a different person. No text, no accessories, no cast shadows.\n"

SPECS = [
    # (id, base_rel, change_only)
    ('tron', 'art/ink/face-anime.png',
     'Change only: large bright round innocent eyes with big warm amber irises, soft gently drooping kind eyebrows, full plump rosy lips with gentle expression.'),
    ('dao-hoa', 'art/ink/face-anime.png',
     'Change only: charming peach-blossom smiling eyes slightly curved with gentle lower lid creases, soft straight horizontal eyebrows, playful subtle smirk lips.'),
    ('lanh', 'art/ink/face-anime.png',
     'Change only: narrow cold aloof icy eyes with crisp dark lashes, sharp fierce slightly upturned eyebrows, closed serious composed lips.'),
    ('m-kiem', 'art/ink/library/face/male-base.png',
     'Change only: sharp narrow sword-like eyes with keen focused gaze, high prominent angular nose bridge, stern slightly downturned mouth, no makeup.'),
    ('m-hien', 'art/ink/library/face/male-base.png',
     'Change only: warm gentle rounder kind male eyes, slightly broader flatter nose, friendly relaxed natural male mouth, no makeup.'),
    ('m-sau', 'art/ink/library/face/male-base.png',
     'Change only: deep-set shadowed thoughtful eyes with distinct upper eyelid crease, thick bushy dark eyebrows, weathered mature thin lips of an older man, no makeup.'),
    ('m-du', 'art/ink/library/face/male-base.png',
     'Change only: fierce intense piercing eyes with smaller focused irises and sharp lower lash line, long dramatic flowing white sage eyebrows, stern resolute expression, no makeup.'),
]


def run_one(fid: str, base_rel: str, change: str) -> str:
    txt = FACE_DIR / f'{fid}.txt'
    out = FACE_DIR / f'{fid}.png'
    txt.write_text(HEADER + change + '\n' + FOOTER, encoding='utf-8')
    if out.exists() and out.stat().st_size > 10000:
        return f'SKIP {fid} (exists)'
    cmd = (
        f'cd /d/3D\\ Model\\ Engine && '
        f'S="$HOME/.codex/skills/image-api-endpoint/scripts/image_api.sh" && '
        f'bash "$S" edit --image {base_rel} --prompt-file art/ink/library/face/{fid}.txt '
        f'--out art/ink/library/face/{fid}.png --size 1024x1024 --quality high --force'
    )
    res = subprocess.run([BASH, '-lc', cmd], capture_output=True, text=True)
    if res.returncode != 0:
        raise RuntimeError(f'{fid} failed: {res.stderr or res.stdout}')
    return f'OK {fid}: {res.stdout.strip()}'


def main() -> None:
    FACE_DIR.mkdir(parents=True, exist_ok=True)
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = {ex.submit(run_one, *s): s[0] for s in SPECS}
        for fut in as_completed(futs):
            print(fut.result(), flush=True)


if __name__ == '__main__':
    main()
