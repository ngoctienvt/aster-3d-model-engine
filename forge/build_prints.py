"""Pack the 5 generated gold-on-black embroidery motifs into hem sheets (R mountains, G gold hem, B damask)."""
from pathlib import Path
import numpy as np
from PIL import Image
from ink_tex import gray, closed_strip

ROOT = Path(__file__).resolve().parents[1]
PRINT_SRC = ROOT / 'art/ink/library/print'
OUT_ENGINE = ROOT / 'logs/prints'
OUT_GAME = Path(r'E:\ImmortalCultivation\game\Assets\characters\ink')
BASE_MOUNTAIN = ROOT / 'logs/ink-mountain.png'


def main() -> None:
    OUT_ENGINE.mkdir(parents=True, exist_ok=True)
    OUT_GAME.mkdir(parents=True, exist_ok=True)
    base = np.asarray(Image.open(BASE_MOUNTAIN).convert('RGB')).astype(float) / 255.0

    for pid in ('song', 'hoa-mai', 'day-leo', 'hac', 'la-cay'):
        src = PRINT_SRC / f'{pid}.png'
        if not src.exists():
            raise FileNotFoundError(src)
        motif = np.asarray(Image.open(src).convert('RGB')).astype(float).max(-1) / 255.0
        # Crop vertical active band and seamlessly tile horizontally into the hem band (rows 424..1010)
        rows = np.where((motif > 0.20).mean(1) > 0.004)[0]
        if len(rows) > 32:
            motif = motif[rows[0]:rows[-1] + 1]
        hem = np.zeros((1024, 2048), float)
        tiled = closed_strip(gray(motif, 2198, 586), 150)
        hem[1024 - 600:1010] = tiled
        out = base.copy()
        out[..., 1] = np.clip(hem, 0, 1)
        im = Image.fromarray((out * 255 + 0.5).astype('uint8'), 'RGB')
        im.save(OUT_ENGINE / f'mountain-{pid}.png')
        im.save(OUT_GAME / f'mountain-{pid}.png')
        print(f'PACKED print {pid} -> mountain-{pid}.png')


if __name__ == '__main__':
    main()
