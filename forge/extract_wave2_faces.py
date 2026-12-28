"""Extract all Wave-2 face layers (6 eyes, 4 brows, 2 noses, 3 mouths) and build a contact sheet."""
from pathlib import Path
from PIL import Image, ImageDraw
from ink_face_mix import extract_layer, ART

ROOT = Path(__file__).resolve().parents[1]
FACE_DIR = ART / 'library/face'


def main() -> None:
    extractions = [
        ('eyes', 'buon', FACE_DIR / 'buon.png'),
        ('brows', 'cham', FACE_DIR / 'buon.png'),
        ('mouth', 'son-sam', FACE_DIR / 'buon.png'),
        ('eyes', 'ho-ly', FACE_DIR / 'ho-ly.png'),
        ('brows', 'khong-may', FACE_DIR / 'ho-ly.png'),
        ('mouth', 'son-chia', FACE_DIR / 'ho-ly.png'),
        ('eyes', 'mot-mi', FACE_DIR / 'mot-mi.png'),
        ('mouth', 'cuoi-rong', FACE_DIR / 'mot-mi.png'),
        ('eyes', 'm-lim-dim', FACE_DIR / 'm-lim-dim.png'),
        ('brows', 'dut', FACE_DIR / 'm-lim-dim.png'),
        ('nose', 'khoam', FACE_DIR / 'm-lim-dim.png'),
        ('eyes', 'm-cuoi', FACE_DIR / 'm-cuoi.png'),
        ('nose', 'gay-lech', FACE_DIR / 'm-cuoi.png'),
        ('eyes', 'm-mu', FACE_DIR / 'm-mu.png'),
        ('brows', 'noi-lien', FACE_DIR / 'm-mu.png'),
    ]
    for cat, lid, src in extractions:
        extract_layer(cat, lid, src)

    order = ['buon', 'ho-ly', 'mot-mi', 'm-lim-dim', 'm-cuoi', 'm-mu']
    cell = 256
    sheet = Image.new('RGB', (cell * 3, cell * 2), (245, 243, 236))
    draw = ImageDraw.Draw(sheet)
    for i, fid in enumerate(order):
        r, c = divmod(i, 3)
        im = Image.open(FACE_DIR / f'{fid}.png').convert('RGB').resize((cell, cell), Image.LANCZOS)
        sheet.paste(im, (c * cell, r * cell))
        draw.rectangle([c * cell, r * cell, c * cell + 120, r * cell + 20], fill=(30, 26, 28))
        draw.text((c * cell + 6, r * cell + 4), fid, fill=(248, 240, 220))
    out = ROOT / 'logs/phaseH/wave2-faces-source.png'
    out.parent.mkdir(parents=True, exist_ok=True)
    sheet.save(out)
    print(f'Wrote Wave-2 contact sheet: {out}')


if __name__ == '__main__':
    main()
