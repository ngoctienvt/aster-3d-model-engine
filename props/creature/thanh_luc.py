import numpy as np


def coat(name, colors, original, owners):
    deer = name == 'boss_stone_deer'
    palette = dict(mane='40605d', ivory='f5edd6', antler='dcb568', gold_dark='826541', slate='78958c', ink='263334', hoof='263334') if deer else dict(body='454553', mane='936438', cream='f5edd6', flame='dfcda3', nose='263334')
    for key, value in palette.items():
        if key in colors:
            colors[key][:] = np.array(list(bytes.fromhex(value))) / 255

    def paint(points):
        result = original(points)
        mirrored = points.copy()
        mirrored[:, 0] = abs(mirrored[:, 0])
        width, depth, height = mirrored.T
        region = owners(mirrored)
        grain = np.floor(depth * 13 + height * 7) * .011
        ridge = height + grain % .037 - .22 * width
        bands = np.select([ridge < .32, ridge < .59], [.72, .89], default=1.)
        result *= bands[:, None]
        seam = (abs(ridge - .59) < .005) & (grain % .026 > .008) & (region < 3)
        result[seam] *= .56
        if deer:
            facets = (abs(depth + .19) * .73 + abs(height - .62 + grain % .055) < .16) & (width > .088) & (region < 3)
            result[facets] = np.where((ridge[facets] > .57)[:, None], [.45, .68, .64], [.16, .52, .47])
        if deer:
            for lateral, center, level, radius in [(.125, -.358, .716, .118), (.128, -.251, .699, .098), (.114, -.153, .688, .082), (.118, .207, .715, .102), (.134, .302, .663, .082)]:
                along = depth - center
                rise = height - level + .38 * along
                edge = (.93 * abs(width - lateral) + .69 * abs(along) + .69 * abs(rise)) / radius
                plate = (edge < 1.13) & (width > .116)
                result[plate] = np.where((rise[plate] > .018)[:, None], [.48,.76,.68], [.13,.39,.36])
                result[plate & (edge > 1.04)] = [.12,.19,.20]
                result[plate & (abs(rise + .43 * along) < .004)] = [.86,.71,.41]
                result[plate & (edge > .945) & (grain % .036 > .012)] *= .48
            brow = ((depth + .626) / .056) ** 2 + ((height - 1.105 + .24 * (depth + .626)) / .013) ** 2
            result[(brow < 1) & (width > .056)] = [.12,.19,.18]
        else:
            bib = (region < 3) & (height < .38) & (height > .065)
            result[bib] = [.34,.32,.31]
            result[region == 3] = [.30,.29,.32]
            result[(region == 3) & (depth > .64)] = [.52,.49,.43]
            result[(region == 4) & (height < .81)] = [.66,.50,.31]
        return result
    return paint
