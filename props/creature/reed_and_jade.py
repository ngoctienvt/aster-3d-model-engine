import numpy as np
import bpy


def sculpt_details(mesh, info, out):
    wolf = info['name'] == 'beast_wolf'
    far = out.name.endswith('_far')
    bones = [row[0] for row in info['bones']]
    data = {key: mesh[key].copy() for key in ('v', 'n', 'w', 'uv', 'm', 'f')}
    points = data['v']
    width, depth, height = points.T
    if wolf:
        stance = np.clip((.56 - height) / .37, 0, 1) * (depth > .08) * (depth < .51)
        width += np.sign(width) * .018 * stance
        depth -= np.sign(width) * .033 * stance
        snout = np.clip((-depth - .695) / .075, 0, 1)
        width *= 1 + .39 * snout
        depth -= .038 * snout
        height += .018 * snout
        crest = np.clip((height - .84) / .27, 0, 1) * np.clip((depth + .59) / .12, 0, 1)
        height -= .075 * crest
    else:
        crown = np.clip((height - 1.23) / .26, 0, 1) * (depth < -.1)
        head = np.clip((-depth - .47) / .14, 0, 1) * np.clip((height - .88) / .12, 0, 1)
        width *= 1 + .12 * head + .31 * crown
        height += .14 * (height - 1.05) * head + .115 * crown
        depth -= .007 * head
    texture = bpy.data.images.load(str(out / (info['name'] + '_color.png')))
    pixels = np.empty(texture.size[0] * texture.size[1] * 4, dtype=np.float32)
    texture.pixels.foreach_get(pixels)
    image = pixels.reshape(texture.size[1], texture.size[0], 4)[::-1, :, :3] * 255
    samples = {}
    for color in (['f3e7cc','af8351','674730','ded0ad'] if wolf else ['23554e','74b6a4','d5b265','426b60']):
        error = np.sum((image - list(bytes.fromhex(color))) ** 2, axis=2)
        row, col = np.unravel_index(error.argmin(), error.shape)
        samples[len(samples)] = [(col + .5) / image.shape[1], 1 - (row + .5) / image.shape[0]]
    additions = {key: [value] for key, value in data.items()}
    offset = len(points)

    def facet(start, end, radius, bone, colors, flat=1.):
        nonlocal offset
        axis = np.subtract(end, start)
        axis /= np.linalg.norm(axis)
        across = np.cross(axis, [1., 0., 0.])
        across /= np.linalg.norm(across)
        normal = np.cross(axis, across)
        count = 4 if far else 6
        rings = []
        for fraction, size in [(.0, .68), (.42, 1.), (1., .06)]:
            center = start + np.subtract(end, start) * fraction
            for angle in np.arange(count) * (2 * np.pi / count):
                rings.append(center + radius * size * (np.cos(angle) * across + np.sin(angle) * normal * flat))
        faces = []
        for level in (0, count):
            for index in range(count):
                left, right = level + index, level + (index + 1) % count
                faces.extend([(left, right, right + count), (left, right + count, left + count)])
        for index in range(1, count - 1):
            faces.extend([(0, index + 1, index), (2 * count, 2 * count + index, 2 * count + index + 1)])
        verts = np.array(rings)
        faces = np.array(faces)
        normals = np.zeros_like(verts)
        for first, second, third in faces:
            normals[[first, second, third]] += np.cross(verts[second] - verts[first], verts[third] - verts[first])
        normals /= np.maximum(np.linalg.norm(normals, axis=1, keepdims=True), 1e-12)
        weights = np.zeros((len(verts), len(bones)))
        weights[:, bones.index(bone)] = 1
        uv = np.array([[samples[colors[(index // 2) % len(colors)]]] * 3 for index in range(len(faces))])
        for key, value in dict(v=verts, f=faces + offset, n=normals, w=weights, m=np.zeros(len(faces), dtype=int), uv=uv).items():
            additions[key].append(value)
        offset += len(verts)

    for side in (-1, 1):
        if wolf:
            for index in range(1 if far else 2):
                level = .895 - .062 * index
                facet([side * .085, -.533, level], [side * (.17 - .009 * index), -.344, level - .087], .048, 'neck', [1,3,1,2], .66)
                facet([side * .047, -.539, level - .088], [side * .091, -.461 + index * .023, level - .159], .045, 'neck', [0,3,0], .79)
        else:
            for index, (center, level, radius) in enumerate([(-.37,.755,.132),(-.238,.719,.11),(-.131,.688,.089),(.192,.768,.123),(.314,.701,.101)]):
                if far and index == 2:
                    continue
                facet([side * .115, center - .052, level + .042], [side * .207, center + .088, level - .156], radius, 'chest' if center < 0 else 'hips', [0,3,1,1,3,0], .62)
            for start, end, radius in [((.073,-.55,1.161),(.266,-.396,1.545),.044),((.17,-.47,1.35),(.383,-.367,1.586),.033),((.18,-.472,1.36),(.204,-.65,1.531),.026),((.245,-.418,1.43),(.446,-.462,1.482),.024),((.215,-.45,1.43),(.166,-.375,1.69),.026),((.299,-.403,1.49),(.327,-.522,1.652),.022),((.338,-.382,1.534),(.486,-.31,1.622),.023),((.189,-.426,1.535),(.085,-.46,1.61),.019)]:
                facet(np.multiply(start, [side,1,1]), np.multiply(end, [side,1,1]), radius, 'head', [2,2,3,2])
    return {key: np.concatenate(values) for key, values in additions.items()}
