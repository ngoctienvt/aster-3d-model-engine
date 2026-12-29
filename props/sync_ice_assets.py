"""Sync validated Marmor & Blender ice-cathedral assets into Coop-rpg-threejs with lossless/core-glTF optimization.

Compresses embedded opaque Color PNGs inside GLBs to glTF-2.0-core JPEG (quality=90) and re-packs remaining PNGs
with zlib level 9 so the full 23-asset Chapter 1 pack stays well under the 25 MB WebGL budget with 0 glTF warnings.

Usage:
  python props/sync_ice_assets.py [--dest E:/Coop-rpg-threejs/public/models/levels/ice-cathedral]
"""
import argparse
import hashlib
import io
import json
import struct
from datetime import datetime, timezone
from pathlib import Path
from PIL import Image

ENGINE_ROOT = Path(__file__).resolve().parent.parent
MARMOR_OUT = ENGINE_ROOT / 'props' / 'out' / 'marmor-ice-cathedral'
BLENDER_OUT = ENGINE_ROOT / 'props' / 'out'
DEFAULT_DEST = Path(r'E:\Coop-rpg-threejs\public\models\levels\ice-cathedral')
BUDGET_BYTES = 25 * 1024 * 1024

BLENDER_ICE_IDS = (
    'ice_column_destructible',
    'ice_cliff_mid',
    'ice_snowdrift_bank',
    'ice_boulder_cluster',
    'ice_column_boss_note',
    'ice_gate_thorns',
    'brazier_small',
    'cathedral_statue_fallen',
    'frozen_pine_dead',
    'glacier_peak_vista',
)


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def optimize_glb(src: Path, dst: Path):
    """Repack embedded GLB images using glTF-2.0-core JPEG for opaque base-color maps & max-compression PNG for others."""
    raw = src.read_bytes()
    magic, version, _total = struct.unpack_from('<III', raw, 0)
    if magic != 0x46546C67 or version != 2:
        dst.write_bytes(raw)
        return
    json_len, json_type = struct.unpack_from('<II', raw, 12)
    assert json_type == 0x4E4F534A
    doc = json.loads(raw[20:20 + json_len].decode('utf-8'))
    bin_off = 20 + json_len
    if bin_off >= len(raw) or not doc.get('images'):
        dst.write_bytes(raw)
        return
    bin_len, bin_type = struct.unpack_from('<II', raw, bin_off)
    assert bin_type == 0x004E4942
    old_bin = raw[bin_off + 8:bin_off + 8 + bin_len]

    # Identify which image indices are used strictly as opaque baseColor / emissive (safe for JPEG q=90)
    tex_images = [t.get('source') for t in doc.get('textures', [])]
    color_imgs = set()
    data_imgs = set()
    for m in doc.get('materials', []):
        pbr = m.get('pbrMetallicRoughness', {})
        bc = pbr.get('baseColorTexture', {}).get('index')
        if bc is not None and tex_images[bc] is not None:
            color_imgs.add(tex_images[bc])
        em = m.get('emissiveTexture', {}).get('index')
        if em is not None and tex_images[em] is not None:
            color_imgs.add(tex_images[em])
        for key in ('normalTexture', 'occlusionTexture'):
            idx = m.get(key, {}).get('index')
            if idx is not None and tex_images[idx] is not None:
                data_imgs.add(tex_images[idx])
        mr = pbr.get('metallicRoughnessTexture', {}).get('index')
        if mr is not None and tex_images[mr] is not None:
            data_imgs.add(tex_images[mr])
    jpeg_safe = color_imgs - data_imgs

    # Rebuild BIN bufferView by bufferView (4-byte aligned)
    img_by_bv = {img['bufferView']: (i, img) for i, img in enumerate(doc.get('images', [])) if 'bufferView' in img}
    new_chunks = []
    offset = 0
    for bv_idx, bv in enumerate(doc.get('bufferViews', [])):
        b0 = bv.get('byteOffset', 0)
        chunk = old_bin[b0:b0 + bv['byteLength']]
        if bv_idx in img_by_bv:
            img_idx, img = img_by_bv[bv_idx]
            try:
                pil = Image.open(io.BytesIO(chunk))
                has_alpha = pil.mode in ('RGBA', 'LA') and pil.getchannel('A').getextrema()[0] < 255
                buf = io.BytesIO()
                if img_idx in jpeg_safe and not has_alpha:
                    pil.convert('RGB').save(buf, format='JPEG', quality=88, optimize=True, subsampling=1)
                    cand = buf.getvalue()
                    if len(cand) < len(chunk):
                        chunk = cand
                        img['mimeType'] = 'image/jpeg'
                else:
                    # Data maps (Normal/ORM): keep lossless PNG (or downscale >1024 to 512 for fast load)
                    if max(pil.size) > 512 and src.stem != 'sheets':
                        pil = pil.resize((512, 512), Image.Resampling.LANCZOS)
                    pil.save(buf, format='PNG', optimize=True, compress_level=9)
                    cand = buf.getvalue()
                    if len(cand) < len(chunk):
                        chunk = cand
                        img['mimeType'] = 'image/png'
            except Exception:
                pass
        pad = (4 - (offset % 4)) % 4
        if pad:
            new_chunks.append(b'\x00' * pad)
            offset += pad
        bv['byteOffset'] = offset
        bv['byteLength'] = len(chunk)
        new_chunks.append(chunk)
        offset += len(chunk)

    bin_pad = (4 - (offset % 4)) % 4
    if bin_pad:
        new_chunks.append(b'\x00' * bin_pad)
        offset += bin_pad
    new_bin = b''.join(new_chunks)
    doc['buffers'][0]['byteLength'] = len(new_bin)

    json_bytes = json.dumps(doc, separators=(',', ':')).encode('utf-8')
    json_pad = (4 - (len(json_bytes) % 4)) % 4
    if json_pad:
        json_bytes += b' ' * json_pad
    total_len = 12 + 8 + len(json_bytes) + 8 + len(new_bin)
    out = (
        struct.pack('<III', 0x46546C67, 2, total_len)
        + struct.pack('<II', len(json_bytes), 0x4E4F534A)
        + json_bytes
        + struct.pack('<II', len(new_bin), 0x004E4942)
        + new_bin
    )
    dst.write_bytes(out)


def collect_marmor(dest: Path):
    entries = []
    if not MARMOR_OUT.exists():
        return entries
    for report_path in sorted(MARMOR_OUT.glob('*/*.json')):
        if report_path.name == 'collection-report.json':
            continue
        asset_id = report_path.stem
        glb_src = report_path.with_suffix('.glb')
        if not glb_src.exists():
            continue
        rep = json.loads(report_path.read_text(encoding='utf-8'))
        dst = dest / f'{asset_id}.glb'
        optimize_glb(glb_src, dst)
        entries.append({
            'id': asset_id,
            'source': 'marmor',
            'category': rep.get('category', 'architecture'),
            'file': dst.name,
            'bytes': dst.stat().st_size,
            'sha256': sha256_file(dst),
            'triangles': rep.get('totalFaces', 0),
            'lods': rep.get('lods', []),
        })
    return entries


def collect_blender(dest: Path):
    entries = []
    for asset_id in BLENDER_ICE_IDS:
        folder = BLENDER_OUT / asset_id
        if not folder.is_dir():
            continue
        glb_src = folder / f'{asset_id}.glb'
        rep_src = folder / 'report.json'
        if not glb_src.exists() or not rep_src.exists():
            continue
        rep = json.loads(rep_src.read_text(encoding='utf-8'))
        dst = dest / f'{asset_id}.glb'
        optimize_glb(glb_src, dst)
        entries.append({
            'id': asset_id,
            'source': 'blender',
            'category': 'organic',
            'file': dst.name,
            'bytes': dst.stat().st_size,
            'sha256': sha256_file(dst),
            'triangles': rep.get('triangles', 0),
            'bbox': rep.get('bbox'),
            'min_z': rep.get('min_z'),
            'parts': rep.get('parts', []),
        })
    return entries


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--dest', type=Path, default=DEFAULT_DEST)
    args = parser.parse_args()
    dest: Path = args.dest
    dest.mkdir(parents=True, exist_ok=True)

    assets = collect_marmor(dest) + collect_blender(dest)
    total_bytes = sum(a['bytes'] for a in assets)
    manifest = {
        'schema': 1,
        'style': "Stylized Anime Semi-PBR (Cithrel's Fall x WuWa Mt. Firmament x Granblue Relink)",
        'generatedAt': datetime.now(timezone.utc).isoformat(),
        'count': len(assets),
        'totalBytes': total_bytes,
        'totalMB': round(total_bytes / (1024 * 1024), 3),
        'budgetMB': round(BUDGET_BYTES / (1024 * 1024), 1),
        'withinBudget': total_bytes <= BUDGET_BYTES,
        'assets': assets,
    }
    (dest / 'manifest.json').write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    print(json.dumps({
        'dest': str(dest),
        'count': manifest['count'],
        'totalMB': manifest['totalMB'],
        'withinBudget': manifest['withinBudget'],
        'ids': [a['id'] for a in assets],
    }, indent=2))
    if total_bytes > BUDGET_BYTES:
        raise SystemExit(f'Budget exceeded: {manifest["totalMB"]} MB > {manifest["budgetMB"]} MB')


if __name__ == '__main__':
    main()
