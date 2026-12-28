"""Generate Wave-2 face reference variants in parallel using image_api.sh (gpt-image-2)."""
from pathlib import Path
from concurrent.futures import ThreadPoolExecutor, as_completed
import subprocess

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
    ('buon', 'art/ink/face-anime.png',
     'Change only: melancholic gently drooping outer-corner eyes, tiny short traditional dot eyebrows, deep dark plum-purple painted lips.'),
    ('ho-ly', 'art/ink/face-anime.png',
     'Change only: alluring fox-like eyes with very long sweeping upturned outer corners, no eyebrows at all (clean smooth brow skin), classical Tang-style small red center-dot petal lips.'),
    ('mot-mi', 'art/ink/face-anime.png',
     'Change only: elegant sharp monolid eyes with crisp single lid line, bright wide joyful smile showing a hint of teeth.'),
    ('m-lim-dim', 'art/ink/library/face/male-base.png',
     'Change only: half-closed languid drowsy eyes, rugged eyebrows with a clear notched scar gap in the left brow, prominent hooked aquiline nose, no makeup.'),
    ('m-cuoi', 'art/ink/library/face/male-base.png',
     'Change only: warm cheerful smiling crescent eyes, noticeably crooked slightly broken nose bridge, friendly relaxed expression, no makeup.'),
    ('m-mu', 'art/ink/library/face/male-base.png',
     'Change only: pale cloudy milky-white blind eyes with faint pale gray irises, thick connected dark unibrow, solemn calm expression, no makeup.'),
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
