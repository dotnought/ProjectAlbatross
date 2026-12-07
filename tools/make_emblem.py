#!/usr/bin/env python3
"""Generate the Albatross artwork and platform icons from the vector paths below.

The same drawing feeds the UI emblem, window icon, documentation, and packaged icons.
Run with Python and Pillow.
"""
import io
import os
import re
import struct

from PIL import Image, ImageDraw

TILE = (17, 48, 62)
IVORY = (249, 244, 225)
SHADOW = (185, 208, 208)
GOLD = (238, 177, 100)
# An albatross banking above the viewer. Broad wings, swept tips, and a short tail.
SHAPES = (
    ('fill', IVORY, 'M90 337C232 340 338 401 477 490C506 457 538 428 579 426'
                    'C607 425 620 440 633 456C735 385 818 323 939 308'
                    'C855 385 766 476 633 550C603 594 577 624 548 645'
                    'L519 727L485 741L491 680L437 708L453 624'
                    'C350 582 276 473 90 337Z', 0),
    ('fill', SHADOW, 'M90 337C252 380 351 456 473 559L453 624'
                     'C350 582 276 473 90 337Z', 0),
    ('fill', SHADOW, 'M633 550C766 476 855 385 939 308'
                     'C843 435 763 504 633 550Z', 0),
    ('fill', GOLD, 'M593 455L651 468L605 492L584 475Z', 0),
)
FIT = 0.99, 512, 514


def points(path, steps):
    """The path's points on the 16 unit grid (the tile is 1 to 15), each curve in `steps` lines."""
    out = []
    for op, args in re.findall('([MLC])([^MLCZ]*)', path):
        n = [float(v) for v in args.split()]
        if op != 'C':
            out.append((n[0], n[1]))
            continue
        for x1, y1, x2, y2, x3, y3 in zip(*[iter(n)] * 6):
            x0, y0 = out[-1]
            for k in range(1, steps + 1):
                t, s = k / steps, 1 - k / steps
                out.append((s ** 3 * x0 + 3 * s * s * t * x1 + 3 * s * t * t * x2 + t ** 3 * x3,
                            s ** 3 * y0 + 3 * s * s * t * y1 + 3 * s * t * t * y2 + t ** 3 * y3))
    if path.endswith('Z') and out[0] == out[-1]:
        out.pop()
    k, cx, cy = FIT
    return [(8 + (x - cx) * k * 14 / 1024, 8 + (y - cy) * k * 14 / 1024) for x, y in out]


def draw(size, circle=False):
    """The emblem, size px square: the tile with round corners, or a disc (Android's round icon). Drawn large and
    reduced by a box filter."""
    n = size * (16 if size < 256 else 8)
    u = n / 16
    im = Image.new('RGBA', (n, n), TILE + (0,))
    d = ImageDraw.Draw(im)
    if circle:
        d.ellipse((u, u, 15 * u - 1, 15 * u - 1), fill=TILE + (255,))
    else:
        d.rounded_rectangle((u, u, 15 * u - 1, 15 * u - 1), radius=3 * u, fill=TILE + (255,))
    for kind, color, path, width in SHAPES:
        p = [(x * u, y * u) for x, y in points(path, 32)]
        r = width * FIT[0] * 14 / 1024 * u / (1 if kind == 'dot' else 2)
        if kind == 'fill':
            d.polygon(p, fill=color + (255,))
            continue
        if kind == 'line':
            d.line(p, fill=color + (255,), width=round(2 * r))
        for x, y in p:  # a line's ends and joints are round
            d.ellipse((x - r, y - r, x + r, y + r), fill=color + (255,))
    return im.resize((size, size), Image.BOX)


def svg_shapes():
    """The bird, on a 1024 px tile."""
    out = []
    for kind, color, path, width in SHAPES:
        c = '#%02X%02X%02X' % color
        if kind == 'fill':
            out.append(f'<path fill="{c}" d="{path}"/>')
        elif kind == 'line':
            out.append(f'<path fill="none" stroke="{c}" stroke-width="{width}" stroke-linecap="round" d="{path}"/>')
        else:
            x, y = path[1:].split()
            out.append(f'<circle cx="{x}" cy="{y}" r="{width}" fill="{c}"/>')
    k, cx, cy = FIT
    return f'<g transform="translate(512 512) scale({k}) translate({-cx} {-cy})">{"".join(out)}</g>'


def logo(text, accent):
    """Transparent lockup with a light or dark theme wordmark."""
    ink, label = ('#%02X%02X%02X' % color for color in (text, accent))
    return ('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 960 256" role="img"'
            ' aria-labelledby="title"><title id="title">Project Albatross</title>'
            '<g transform="translate(20 24) scale(.203125)">'
            '<rect width="1024" height="1024" rx="224" fill="#%02X%02X%02X"/>' % TILE
            + svg_shapes() + '</g>'
            '<g font-family="system-ui, DejaVu Sans, sans-serif">'
            f'<text x="265" y="76" fill="{label}" font-size="30" font-weight="650" letter-spacing="6">PROJECT</text>'
            f'<text x="261" y="158" fill="{ink}" font-size="93" font-weight="750" letter-spacing="-2">Albatross</text>'
            f'<text x="266" y="208" fill="{ink}" font-size="27">New Horizons. Smoother skies.</text>'
            '</g></svg>\n')


def emblem_inc():
    """The shapes for theme_emblem, in the 16 unit grid."""
    pts, shapes = [], []
    for kind, color, path, width in SHAPES:
        p = points(path, 10)
        if kind == 'fill' and sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(p, p[1:] + p[:1])) < 0:
            p.reverse()  # clockwise on the screen, for ImGui's smooth edges
        w = width * FIT[0] * 14 / 1024
        shapes.append("    {'%s', IM_COL32(%d, %d, %d, 255), %.4ff, %d, %d},  // %s\n" %
                      (kind[0], *color, w, len(pts), len(p), path[:12].rstrip()))
        pts += p
    text = ('// The emblem (tools/make_emblem.py), on a grid of 16 units: f: a filled shape; l: a line this wide, with\n'
            '// round ends; d: a circle of this radius.\n'
            'constexpr ImU32 kEmblemTile = IM_COL32(%d, %d, %d, 255);\n'
            'constexpr float kEmblemPoints[][2] = {\n' % TILE)
    for i in range(0, len(pts), 8):
        text += '    ' + ' '.join('{%.3ff, %.3ff},' % p for p in pts[i:i + 8]) + '\n'
    return (text + '};\nconstexpr struct {\n    char kind;\n    ImU32 color;\n    float width;\n'
            '    int first, count;\n} kEmblemShapes[] = {\n' + ''.join(shapes) + '};\n')


def rle(data):
    """The .icns run-length coding: 0-127: n + 1 bytes as they are; 128-255: the next byte n - 125 times."""
    out, lit, i = bytearray(), bytearray(), 0

    def flush():
        for k in range(0, len(lit), 128):
            out.append(len(lit[k:k + 128]) - 1)
            out.extend(lit[k:k + 128])
        lit.clear()

    while i < len(data):
        n = 1
        while i + n < len(data) and n < 130 and data[i + n] == data[i]:
            n += 1
        if n >= 3:
            flush()
            out += bytes((n + 125, data[i]))
        else:
            lit.extend(data[i:i + n])
        i += n
    flush()
    return bytes(out)


def png(im):
    f = io.BytesIO()
    im.save(f, 'PNG', optimize=True)
    return f.getvalue()


def icns():
    """What iconutil makes of 16 to 512 px and their @2x: PNGs, and 16 and 32 px as ARGB (a PNG there is not shown
    as an app's icon)."""
    out = b''
    for kind, size in (('ic04', 16), ('ic05', 32), ('ic11', 32), ('ic12', 64), ('ic07', 128), ('ic13', 256),
                       ('ic08', 256), ('ic14', 512), ('ic09', 512)):
        im = draw(size)
        if kind in ('ic04', 'ic05'):
            r, g, b, a = (c.tobytes() for c in im.split())
            data = b'ARGB' + b''.join(rle(c) for c in (a, r, g, b))
        else:
            data = png(im)
        out += kind.encode() + struct.pack('>I', len(data) + 8) + data
    return b'icns' + struct.pack('>I', len(out) + 8) + out


def main():
    os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..'))
    draw(512).save('assets/acnhrecomp.png', optimize=True)
    sizes = [16, 24, 32, 48, 64, 128, 256]
    draw(256).save('assets/acnhrecomp.ico', sizes=[(s, s) for s in sizes], append_images=[draw(s) for s in sizes[:-1]])
    with open('assets/acnhrecomp.icns', 'wb') as f:
        f.write(icns())
    for name, colors in (('logo', (TILE, (47, 100, 110))), ('logo-dark', (IVORY, (149, 206, 211)))):
        with open(f'assets/{name}.svg', 'w') as f:
            f.write(logo(*colors))
    with open('runtime/src/ui/emblem.inc', 'w') as f:
        f.write(emblem_inc())
    px = draw(128).tobytes()
    with open('runtime/src/app_icon_rgba.inc', 'w') as f:
        f.write('// 128x128 RGBA: the emblem (tools/make_emblem.py)\n')
        for i in range(0, len(px), 32):
            f.write(','.join(str(b) for b in px[i:i + 32]) + ',\n')
    for name, size in (('mdpi', 48), ('hdpi', 72), ('xhdpi', 96), ('xxhdpi', 144), ('xxxhdpi', 192)):
        folder = f'android/res/mipmap-{name}'
        os.makedirs(folder, exist_ok=True)
        draw(size).save(f'{folder}/ic_launcher.png', optimize=True)
        draw(size, circle=True).save(f'{folder}/ic_launcher_round.png', optimize=True)


if __name__ == '__main__':
    main()
