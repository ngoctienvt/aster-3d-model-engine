"""Extract all Wave-1 face layers (skin, 10 eyes, 8 brows, 4 noses, 8 mouths) and build a visual contact sheet."""
from pathlib import Path
import numpy as np
from PIL import Image, ImageDraw
from ink_face_mix import extract_base, extract_layer, _prepare_canonical, _save_rgba, REGIONS, fill, FACE_PX, LAYERS, ART

ROOT = Path(__file__).resolve().parents[1]
FACE_DIR = ART / 'library/face'


def extract_male_skin() -> None:
    img = _prepare_canonical(FACE_DIR / 'male-base.png', relax_brows=False)
    skin_clean = img.copy()
    hole = np.zeros((FACE_PX, FACE_PX), bool)
    for cat in ('eyes', 'brows', 'nose', 'mouth'):
        for y0, y1, x0, x1 in REGIONS[cat]['boxes']:
            hole[y0 + 18:y1 - 18, x0 + 18:x1 - 18] = True
    skin_clean = fill(skin_clean, hole, steps=(48, 24, 12, 6, 3))
    _save_rgba(np.dstack([skin_clean, np.ones((FACE_PX, FACE_PX))]), LAYERS / 'skin/male-base.png')
    print('Saved skin/male-base.png')


def main() -> None:
    extract_base()
    extract_male_skin()

    extractions = [
        # Female
        ('eyes', 'phuong', FACE_DIR / 'phuong.png'),
        ('brows', 'mong-cong', FACE_DIR / 'phuong.png'),
        ('mouth', 'trai-tim', FACE_DIR / 'phuong.png'),
        ('eyes', 'tron', FACE_DIR / 'tron.png'),
        ('brows', 'cup-hien', FACE_DIR / 'tron.png'),
        ('mouth', 'day', FACE_DIR / 'tron.png'),
        ('eyes', 'dao-hoa', FACE_DIR / 'dao-hoa.png'),
        ('brows', 'ngang', FACE_DIR / 'dao-hoa.png'),
        ('mouth', 'nhech-mep', FACE_DIR / 'dao-hoa.png'),
        ('eyes', 'lanh', FACE_DIR / 'lanh.png'),
        ('brows', 'xech-du', FACE_DIR / 'lanh.png'),
        ('mouth', 'mim', FACE_DIR / 'lanh.png'),
        # Male
        ('eyes', 'm-phuong', FACE_DIR / 'male-base.png'),
        ('brows', 'kiem', FACE_DIR / 'male-base.png'),
        ('nose', 'thang', FACE_DIR / 'male-base.png'),
        ('mouth', 'mong', FACE_DIR / 'male-base.png'),
        ('eyes', 'm-kiem', FACE_DIR / 'm-kiem.png'),
        ('nose', 'cao-goc', FACE_DIR / 'm-kiem.png'),
        ('mouth', 'cup', FACE_DIR / 'm-kiem.png'),
        ('eyes', 'm-hien', FACE_DIR / 'm-hien.png'),
        ('nose', 'to-bet', FACE_DIR / 'm-hien.png'),
        ('eyes', 'm-sau', FACE_DIR / 'm-sau.png'),
        ('brows', 'ram', FACE_DIR / 'm-sau.png'),
        ('mouth', 'gia', FACE_DIR / 'm-sau.png'),
        ('eyes', 'm-du', FACE_DIR / 'm-du.png'),
        ('brows', 'bac-dai', FACE_DIR / 'm-du.png'),
    ]
    for cat, lid, src in extractions:
        extract_layer(cat, lid, src)

    # Build a 5x2 contact sheet of all 10 Wave-1 source portraits for visual inspection.
    order = [
        ('hanh (base)', ART / 'face-anime.png'),
        ('phuong', FACE_DIR / 'phuong.png'),
        ('tron', FACE_DIR / 'tron.png'),
        ('dao-hoa', FACE_DIR / 'dao-hoa.png'),
        ('lanh', FACE_DIR / 'lanh.png'),
        ('m-phuong (male)', FACE_DIR / 'male-base.png'),
        ('m-kiem', FACE_DIR / 'm-kiem.png'),
        ('m-hien', FACE_DIR / 'm-hien.png'),
        ('m-sau', FACE_DIR / 'm-sau.png'),
        ('m-du', FACE_DIR / 'm-du.png'),
    ]
    cell = 256
    sheet = Image.new('RGB', (cell * 5, cell * 2), (245, 243, 236))
    draw = ImageDraw.Draw(sheet)
    for i, (label, path) in enumerate(order):
        r, c = divmod(i, 5)
        im = Image.open(path).convert('RGB').resize((cell, cell), Image.LANCZOS)
        sheet.paste(im, (c * cell, r * cell))
        draw.rectangle([c * cell, r * cell, c * cell + 140, r * cell + 20], fill=(30, 26, 28))
        draw.text((c * cell + 6, r * cell + 4), label, fill=(248, 240, 220))
    out = ROOT / 'logs/phaseD/wave1-faces-source.png'
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(f'Wrote contact sheet: {out}')


if __name__ == '__main__':
    main()
