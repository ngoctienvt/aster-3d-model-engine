"""Design sheet -> clean outlines in metres, plus checks that the sheet itself can be trusted."""
import json
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage


class Sheet:
    def __init__(self, folder):
        self.folder = Path(folder)
        self.info = json.loads((self.folder / 'sheet.json').read_text(encoding='utf8'))
        self.rgb = np.asarray(Image.open(self.folder / self.info['image']).convert('RGB'), np.float32) / 255
        paper = np.median(self.rgb[:20].reshape(-1, 3), 0)
        ink = ndimage.binary_fill_holes(ndimage.binary_opening(np.abs(self.rgb - paper).max(2) > .055))
        label, n = ndimage.label(ink)
        size = ndimage.sum(ink, label, range(1, n + 1))
        self.ink = np.isin(label, 1 + np.flatnonzero(size > size.max() * .02))
        self.scale, self.floor = self.info['pixels_per_metre'], self.info['floor']
        self.views = {v['name']: v for v in self.info['views']}

    def point(self, view, pixel):
        """Pixel -> (right, up) in metres on the picture plane of a view."""
        return np.array([(pixel[0] - self.views[view]['centre']) / self.scale, (self.floor - pixel[1]) / self.scale])

    def sample(self, view, u, z, picture=False):
        """Outline (or colour) at picture-plane positions in metres. A symmetric view drops one-sided parts such as a swung tail."""
        s = self.views[view]
        x, y = s['centre'] + u * self.scale, self.floor - z * self.scale
        inside = (x >= s['span'][0]) & (x < s['span'][1])
        if picture:
            return np.stack([ndimage.map_coordinates(self.rgb[..., k], [y, x], order=1, mode='nearest') for k in range(3)], -1)
        out = (ndimage.map_coordinates(self.ink.astype(np.float32), [y, x], order=1, mode='constant') > .5) & inside
        if s.get('symmetric'):
            other = s['centre'] - u * self.scale
            out &= ndimage.map_coordinates(self.ink.astype(np.float32), [y, other], order=1, mode='constant') > .5
        return out

    def usable(self, view, z):
        return z >= self.views[view].get('above', 0.)

    def height(self, view):
        s = self.views[view]
        rows = np.flatnonzero(self.ink[:, s['span'][0]:s['span'][1]].any(1))
        return (self.floor - rows[0]) / self.scale

    def consistency(self):
        """Do the drawings agree with each other? Heights and shared landmarks, as shares of body height."""
        tall = {n: self.height(n) for n in self.views}
        marks = {n: {k: self.point(n, p)[1] for k, p in v.get('landmarks', {}).items()} for n, v in self.views.items()}
        ref = max(tall.values())
        out = {'height': (max(tall.values()) - min(tall.values())) / ref}
        for key in set().union(*marks.values()):
            z = [m[key] for m in marks.values() if key in m]
            if len(z) > 1:
                out[key] = (max(z) - min(z)) / ref
        return {k: round(float(v), 4) for k, v in out.items()}
