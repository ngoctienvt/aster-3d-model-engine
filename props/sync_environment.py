"""Generic Multi-Biome Environment Sync & glTF-2.0-Core GLB Packager.

Reads `recipes/<collection>/kit.json`, optimizes all Marmor & Blender GLBs (opaque baseColor -> JPEG q=88,
Normal/ORM -> optimized lossless PNG, 4-byte aligned BIN), copies into `--dest`, and emits `manifest.json`.

Usage:
  python props/sync_environment.py <collection> --dest <target_dir> [--only id1,id2] [--merge] [--budget-mb 25]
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


def sha256_file(path: Path) -> str:
    h = hashlib.sha256()
    with path.open('rb') as f:
        for chunk in iter(lambda: f.read(65536), b''):
            h.update(chunk)
    return h.hexdigest()


def optimize_glb(src: Path, dst: Path, jpeg_quality: int = 88, max_data_dim: int = 512):
    """Repack embedded GLB images using glTF-2.0-core JPEG for opaque color maps & max-compression PNG for data maps."""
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

    tex_images = [t.get('source') for t in doc.get('textures', [])]
    color_imgs, data_imgs = set(), set()
    for m in doc.get('materials', []):
        pbr = m.get('pbrMetallicRoughness', {})
        for slot in (pbr.get('baseColorTexture'), m.get('emissiveTexture')):
            if slot and slot.get('index') is not None and tex_images[slot['index']] is not None:
                color_imgs.add(tex_images[slot['index']])
        for slot in (m.get('normalTexture'), m.get('occlusionTexture'), pbr.get('metallicRoughnessTexture')):
            if slot and slot.get('index') is not None and tex_images[slot['index']] is not None:
                data_imgs.add(tex_images[slot['index']])
    jpeg_safe = color_imgs - data_imgs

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
                    pil.convert('RGB').save(buf, format='JPEG', quality=jpeg_quality, optimize=True, subsampling=1)
                    cand = buf.getvalue()
                    if len(cand) < len(chunk):
                        chunk = cand
                        img['mimeType'] = 'image/jpeg'
                else:
                    if max(pil.size) > max_data_dim and src.stem != 'sheets':
                        pil = pil.resize((max_data_dim, max_data_dim), Image.Resampling.LANCZOS)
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
    dst.write_bytes(
        struct.pack('<III', 0x46546C67, 2, total_len)
        + struct.pack('<II', len(json_bytes), 0x4E4F534A)
        + json_bytes
        + struct.pack('<II', len(new_bin), 0x004E4942)
        + new_bin
    )


def retained_assets(manifest_path: Path, collection: str) -> dict:
    if not manifest_path.exists():
        return {}
    previous = json.loads(manifest_path.read_text(encoding='utf-8'))
    if (not isinstance(previous, dict) or previous.get('schema') != 1
            or previous.get('collection') != collection or not isinstance(previous.get('assets'), list)):
        raise ValueError('Incompatible manifest schema or collection')
    retained = {}
    for entry in previous['assets']:
        asset_id = entry.get('id') if isinstance(entry, dict) else None
        if not isinstance(asset_id, str) or not asset_id or entry.get('file') != f'{asset_id}.glb':
            raise ValueError('Invalid manifest asset ID or filename')
        filename = entry['file']
        if any(char in filename for char in '/\\:') or '\x00' in filename:
            raise ValueError('Expected a local GLB filename')
        target = manifest_path.parent / filename
        if target.is_file() and not target.is_symlink():
            retained[asset_id] = dict(entry, bytes=target.stat().st_size, sha256=sha256_file(target))
    return retained


def main():
    p = argparse.ArgumentParser(description='Sync & optimize Marmor + Blender environment pack into target game folder')
    p.add_argument('collection', help='Collection folder under recipes/ (e.g. ice-cathedral)')
    p.add_argument('--dest', type=Path, required=True)
    p.add_argument('--only', help='Comma-separated asset IDs to sync')
    p.add_argument('--merge', action='store_true', help='Keep existing files in the manifest and replace matching IDs')
    p.add_argument('--budget-mb', type=float, default=25.0)
    args = p.parse_args()
    only = set(args.only.split(',')) if args.only else None

    kit_path = ENGINE_ROOT / 'recipes' / args.collection / 'kit.json'
    kit = json.loads(kit_path.read_text(encoding='utf-8'))
    marmor_out = ENGINE_ROOT / 'props' / 'out' / f'marmor-{args.collection}'
    blender_out = ENGINE_ROOT / 'props' / 'out'
    args.dest.mkdir(parents=True, exist_ok=True)

    manifest_path = args.dest / 'manifest.json'
    if args.merge:
        try:
            retained = retained_assets(manifest_path, args.collection)
        except (ValueError, OSError) as error:
            p.error(f'Cannot merge manifest: {error}')
    assets = []
    if marmor_out.exists():
        for rep_path in sorted(marmor_out.glob('*/*.json')):
            if only is not None and rep_path.stem not in only:
                continue
            if rep_path.name == 'collection-report.json':
                continue
            glb_src = rep_path.with_suffix('.glb')
            if not glb_src.exists():
                continue
            rep = json.loads(rep_path.read_text(encoding='utf-8'))
            dst = args.dest / f'{rep_path.stem}.glb'
            optimize_glb(glb_src, dst)
            assets.append({
                'id': rep_path.stem, 'source': 'marmor', 'category': rep.get('category', 'architecture'),
                'file': dst.name, 'bytes': dst.stat().st_size, 'sha256': sha256_file(dst),
                'triangles': rep.get('totalFaces', 0), 'lods': rep.get('lods', []),
            })

    for entry in kit.get('blenderProps', []):
        aid = entry['id']
        if only is not None and aid not in only:
            continue
        folder = blender_out / aid
        glb_src, rep_src = folder / f'{aid}.glb', folder / 'report.json'
        if not glb_src.exists() or not rep_src.exists():
            continue
        rep = json.loads(rep_src.read_text(encoding='utf-8'))
        dst = args.dest / f'{aid}.glb'
        optimize_glb(glb_src, dst)
        assets.append({
            'id': aid, 'source': 'blender', 'category': entry.get('category', 'organic'),
            'file': dst.name, 'bytes': dst.stat().st_size, 'sha256': sha256_file(dst),
            'triangles': rep.get('triangles', 0), 'bbox': rep.get('bbox'), 'min_z': rep.get('min_z'),
            'parts': rep.get('parts', []),
        })

    if args.merge:
        retained.update((asset['id'], asset) for asset in assets)
        assets = list(retained.values())
    total_bytes = sum(a['bytes'] for a in assets)
    budget_bytes = int(args.budget_mb * 1024 * 1024)
    manifest = {
        'schema': 1, 'collection': args.collection, 'style': kit.get('style', 'Stylized Anime Semi-PBR'),
        'generatedAt': datetime.now(timezone.utc).isoformat(),
        'count': len(assets), 'totalBytes': total_bytes, 'totalMB': round(total_bytes / (1024 * 1024), 3),
        'budgetMB': args.budget_mb, 'withinBudget': total_bytes <= budget_bytes, 'assets': assets,
    }
    manifest_path.write_text(json.dumps(manifest, indent=2), encoding='utf-8')
    print(json.dumps({
        'collection': args.collection, 'dest': str(args.dest),
        'count': manifest['count'], 'totalMB': manifest['totalMB'], 'withinBudget': manifest['withinBudget'],
    }, indent=2))
    if total_bytes > budget_bytes:
        raise SystemExit(f'Budget exceeded: {manifest["totalMB"]} MB > {args.budget_mb} MB')


if __name__ == '__main__':
    main()
