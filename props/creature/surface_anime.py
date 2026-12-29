"""2D anime texture-atlas vertex baker with smooth 4-bone weights, creased normals, and tile UV mapping."""
from __future__ import annotations
import numpy as np
from meshkit import corner_normals
from anime_textures import build_anime_atlas, map_tile_uv


def _resolve_weights(bone_spec, verts: np.ndarray, bone_index: dict[str, int]) -> tuple[np.ndarray, np.ndarray]:
    n = len(verts)
    joints = np.zeros((n, 4), dtype=np.uint8)
    weights = np.zeros((n, 4), dtype=np.float32)
    if isinstance(bone_spec, str):
        joints[:, 0] = bone_index[bone_spec]
        weights[:, 0] = 1.0
        return joints, weights
    rows = bone_spec(verts)
    for i, pairs in enumerate(rows):
        pairs = sorted(pairs, key=lambda kv: kv[1], reverse=True)[:4]
        total = sum(w for _, w in pairs) or 1.0
        for slot, (bname, w) in enumerate(pairs):
            joints[i, slot] = bone_index[bname]
            weights[i, slot] = w / total
    return joints, weights


def bake_textured(solids: list[tuple], is_ice: bool, bone_index: dict[str, int]):
    """Bake vertices, angle-creased normals, 4x4 atlas 2D UVs, and 4-bone skin weights."""
    verts_l, norms_l, uvs_l, joints_l, weights_l = [], [], [], [], []
    crease = 46.0 if is_ice else 64.0
    for solid in solids:
        bone_spec, tile_id, faces, local_uv = solid[:4]
        fv = faces.reshape(-1, 3)
        fn = corner_normals(faces, solid[4] if len(solid) > 4 else crease).reshape(-1, 3)
        fuv = map_tile_uv(local_uv.reshape(-1, 2), tile_id)
        j, w = _resolve_weights(bone_spec, fv, bone_index)
        verts_l.append(fv)
        norms_l.append(fn)
        uvs_l.append(fuv)
        joints_l.append(j)
        weights_l.append(w)

    return (
        np.vstack(verts_l),
        np.vstack(norms_l),
        np.vstack(uvs_l),
        np.vstack(joints_l),
        np.vstack(weights_l),
    )


def atlas(tex_size: int = 1024):
    return build_anime_atlas(tex_size=tex_size)
