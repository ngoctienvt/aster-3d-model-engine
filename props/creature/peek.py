"""Quick software preview of a coloured mesh: python peek.py mesh.npz out.jpg"""
import sys
import numpy as np
from PIL import Image
from numba import njit


@njit(cache=True)
def raster(S, F, W, H, zbuf, ids, bary):
    for i in range(len(F)):
        a, b, c = S[F[i, 0]], S[F[i, 1]], S[F[i, 2]]
        area = (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
        if area == 0:
            continue
        x0, x1 = max(0, int(min(a[0], b[0], c[0]))), min(W - 1, int(max(a[0], b[0], c[0])) + 1)
        y0, y1 = max(0, int(min(a[1], b[1], c[1]))), min(H - 1, int(max(a[1], b[1], c[1])) + 1)
        for y in range(y0, y1 + 1):
            for x in range(x0, x1 + 1):
                u = ((b[0] - x) * (c[1] - y) - (b[1] - y) * (c[0] - x)) / area
                v = ((c[0] - x) * (a[1] - y) - (c[1] - y) * (a[0] - x)) / area
                w = 1 - u - v
                if u >= 0 and v >= 0 and w >= 0:
                    z = u * a[2] + v * b[2] + w * c[2]
                    if z > zbuf[y, x]:
                        zbuf[y, x] = z
                        ids[y, x] = i
                        bary[y, x, 0], bary[y, x, 1], bary[y, x, 2] = u, v, w


def view(v, f, n, c, yaw, pitch, size, scale, centre):
    a, b = np.radians(yaw), np.radians(pitch)
    right = np.array([np.cos(a), np.sin(a), 0])
    back = np.array([np.sin(a) * np.cos(b), -np.cos(a) * np.cos(b), np.sin(b)])
    up = np.cross(back, right)
    R = np.stack([right, up, back])
    q = (v - centre) @ R.T
    S = np.stack([size / 2 + q[:, 0] * scale, size / 2 - q[:, 1] * scale, q[:, 2]], 1)
    z, ids = np.full((size, size), -1e9), np.full((size, size), -1)
    w = np.zeros((size, size, 3))
    raster(S, f, size, size, z, ids, w)
    hit = ids >= 0
    t, k = f[ids[hit]], w[hit][:, :, None]
    N = (n[t] * k).sum(1)
    N /= np.linalg.norm(N, axis=1, keepdims=True) + 1e-9
    light = np.array([-.35, .65, .68]) @ R
    lit = np.clip((N @ light + .06) / .16, 0, 1)[:, None]
    rim = np.clip(1 - np.abs(N @ back), 0, 1)[:, None]**4 * .25
    img = np.full((size, size, 3), .80)
    img[hit] = np.clip((c[t] * k).sum(1) * (np.array([.70, .72, .84]) * (1 - lit) + lit) + rim, 0, 1)
    return img


def sheet(v, f, n, c, path, size=560):
    centre, scale = np.array([0, 0, .60]), size / 1.62
    shots = [(0, 3), (-90, 0), (180, 5), (-38, 14), (-140, 18), (38, 30)]
    tiles = [view(v, f, n, c, *s, size, scale, centre) for s in shots]
    face = [view(v, f, n, c, *s, size, size / .70, np.array([0, -.36, .84])) for s in ((0, 0), (-45, 5), (-90, 0))]
    rows = [np.hstack(tiles[:3]), np.hstack(tiles[3:]), np.hstack(face)]
    Image.fromarray((np.vstack(rows) * 255).astype(np.uint8)).save(path, quality=88)


if __name__ == '__main__':
    m = np.load(sys.argv[1])
    sheet(m['v'].astype(float), m['f'].astype(np.int64), m['n'].astype(float), m['c'].astype(float), sys.argv[2])
