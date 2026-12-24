"""Wardrobe variants for background characters. Patterns in millimetres, Y up."""
from math import cos, sin, pi, tau

import body
import lower
from head import ease, mix, smooth_rows

# The material colours multiply the project's tiled knitted cotton and weave.
STREET = {
    '#33353b': '#d87544', '#292a31': '#773a32', '#3f4044': '#f3a669',
    '#3a3b42': '#435674', '#2f3035': '#394961', '#525051': '#b6875d',
    '#342f2b': '#345363', '#b42630': '#e3ceb0', '#e43536': '#f3e8ce',
    '#1b191a': '#463637',
}
CANVAS = '#26505a'
TAPE = '#172d36'
TRIM = '#54777b'
ACCENT = '#efaf55'


def sampled_panel(vertices, faces):
    """Sample an already posed garment grid so appliqués track its folds."""
    width = max(faces[0]) - 1
    height = len(vertices) // width
    assert width * height == len(vertices)

    def sample(u, v):
        x, y = u * (width - 1), v * (height - 1)
        i, j = min(int(x), width - 2), min(int(y), height - 2)
        k = j * width + i
        return tuple(1000 * mix(mix(a, b, x-i), mix(c, d, x-i), y-j)
                     for a, b, c, d in zip(vertices[k], vertices[k+1],
                                           vertices[k+width], vertices[k+width+1]))
    return sample


def sleeve_badge(mesh, panel):
    """Rounded woven patch with two crossing bands in muted ochre."""
    side = 1 if panel(.5, .5)[0] > 0 else -1

    def point(u, v, rise):
        a = (u - .5) * .63 * (1 - .16 * (2*v-1)**8)
        x, y, z = panel(.5+a, .12+.47*v)
        return x + side*rise*cos(1.46*a), y, z + rise*sin(1.46*a)

    def patch(u, v):
        edge = ease(min(u, 1-u, v, 1-v)*16)
        return point(u, v, 3.2*edge-.5), (u*59, v*52), .65+.35*edge

    body.grid(mesh, 'Badge', '#32382f', patch, 22, 18, -side, 'cotton')
    for axis in (0, 1):
        for t in (.076, .924):
            def stitch(f):
                return point(t, f, 3.1) if axis else point(f, t, 3.1)
            body.seam(mesh, [stitch(.076+.848*i/20) for i in range(21)], '#a39973', .82)
    for slope, color in ((1, '#84896b'), (-1, '#d4bb82')):
        def band(u, v):
            y = .43 + slope*.43*(u-.5) + .13*v
            p = point(.2+.6*u, y, 4.1-.42*slope)
            return p, (u*35, v*8), 1.
        body.grid(mesh, 'BadgeBand', color, band, 16, 3, -side, 'cotton')


def chest_print(mesh, panel):
    """Small sun over a ridge, printed onto the curved front of the tee."""
    def print_at(x, y, offset):
        a, b, c = panel(.5+x*.108, .39+y*.18)
        return a, b, c+offset

    def disc(u, v):
        a = (u-.5)*pi
        x, y = .35+.46*sin(a), .28+.8*(v-.5)*cos(a)
        return print_at(x, y, 1.15), (u*52, v*49), 1.

    body.grid(mesh, 'Sun', '#ffe1a3', disc, 24, 12, 1, 'cotton')
    for layer, color in enumerate(('#efdcb7', '#264652')):
        def ridge(u, v):
            x = 2*u-1
            crest = max(.54-1.42*abs(x+.25), .26-1.5*abs(x-.23))
            if layer:
                crest = max(.07-.85*abs(x-.48), -.17-.84*abs(x+.50))
            y = mix(-.66-.1*layer, max(crest, -.64), v)
            return print_at(x, y, 1.9+.68*layer), (u*122, v*78), 1.
        body.grid(mesh, 'Ridge', color, ridge, 32, 12, 1, 'cotton')


def backpack(mesh):
    # A softly boxed main compartment, contrasting base and zippered front pouch.
    main = [
        (1040, -162, 2, 1), (1040, -162, 121, 61), (1054, -162, 143, 74),
        (1090, -163, 148, 79), (1180, -167, 146, 77), (1325, -168, 143, 74),
        (1405, -166, 139, 71), (1460, -163, 122, 64), (1495, -161, 82, 49),
        (1506, -158, 29, 22), (1508, -158, .1, .1),
    ]
    pouch = [
        (1082, -242, .1, .1), (1083, -242, 98, 31), (1096, -242, 118, 38),
        (1145, -243, 120, 41), (1210, -244, 117, 40), (1235, -242, 105, 35),
        (1244, -239, 88, 27), (1247, -239, .1, .1),
    ]

    def shell(rows, u, v, extra=0):
        y, z, w, d = smooth_rows(rows, v)
        a = u*tau
        return ((w+extra)*lower.power(sin(a), .57), y,
                z+(d+extra)*lower.power(cos(a), .62))

    def panel(rows, start, end, color):
        def surface(u, v):
            p = shell(rows, u, mix(start, end, v))
            return p, (u*784, 1510-p[1]), .95
        body.grid(mesh, 'Canvas', color, surface, 52, round((end-start)*5), 1, 'cotton')

    panel(main, 0, 3, TAPE)
    panel(main, 3, 10, CANVAS)
    panel(pouch, 0, 7, '#39636a')
    body.seam(mesh, [shell(main, i/52, 3, .5) for i in range(53)], TRIM, 2)
    for side in (-1, 1):
        body.seam(mesh, [shell(main, .5+.26*side, 4+i/10, .8)
                         for i in range(60)], TAPE, 3.8, 8)
    body.seam(mesh, [(-47*cos(i*pi/30), 1485+48*sin(i*pi/30), -146)
                     for i in range(31)], TAPE, 7, 9)
    for dv, color, radius in ((0, TAPE, 4), (.12, TRIM, 1.3)):
        body.seam(mesh, [shell(pouch, .28+.44*i/40, 4+dv, 2)
                         for i in range(41)], color, radius, 8)
    x, y, z = shell(pouch, .61, 4, 4)
    body.seam(mesh, [(x+dx, y+dy, z+dz) for dx, dy, dz in
                     [(0, 0, 1), (-2, -5, -4), (0, -29, -13),
                      (5, -29, -13), (4, -5, -5), (0, 0, 1)]], ACCENT, 2.4)

    # x, y, z, half width, and orientation of the padded webbing in the XZ plane.
    # Rotate through the armpit to keep the narrow lower tether flat on the ribs.
    path = [
        (107, 1458, -162, 21, .1), (106, 1517, -106, 24, 0),
        (115, 1557, -52, 25, -.15), (120, 1563, -15, 25, -.24),
        (121, 1550, 28, 25, -.3), (118, 1510, 63, 25, -.26),
        (111, 1455, 91, 25, -.32), (108, 1395, 97, 25, -.42),
        (118, 1340, 85, 24, -.53), (133, 1293, 71, 23, -.65),
        (147, 1264, 60, 14, -.8), (156, 1237, 39, 12, -1.14),
        (164, 1196, -2, 12, -1.56), (156, 1155, -62, 12, -1.93),
        (128, 1114, -124, 12, -2.35),
    ]
    for side in (-1, 1):
        def strap(f, t, lift=0):
            x, y, z, w, angle = smooth_rows(path, t)
            x += f*w*cos(angle)
            z += f*w*sin(angle)
            pitch = pi*(1-ease((t-.05)/6))
            return (side*(x-lift*sin(angle)*cos(pitch)), y+lift*sin(pitch),
                    z+lift*cos(angle)*cos(pitch))

        def webbing(u, v):
            a = u*tau
            t = v*(len(path)-1)
            h = 8-5.7*ease(t-9)
            p = strap(lower.power(sin(a), .7), t, h*lower.power(cos(a), .37))
            return p, (132*u, 760*v), .9+.1*cos(a)

        body.grid(mesh, 'Webbing', TAPE, webbing, 20, 98, -side, 'cotton')
        for f in (-.87, .87):
            body.seam(mesh, [strap(f, i/8, 7.8) for i in range(75)], TRIM, 1.5)
        for t in (8.95, 9.35):
            body.seam(mesh, [strap(i/8, t, 10) for i in range(-8, 9)], TRIM, 3)
        for f in (-1, 1):
            body.seam(mesh, [strap(f, 8.95+i/20, 10) for i in range(9)], TRIM, 3)
        if side > 0:
            body.seam(mesh, [strap(i/8, 7, 9) for i in range(-6, 7)], ACCENT, 4)


def build(mesh, army):
    chest = []
    pockets = []

    def dress(name, color, vertices, faces, *args, **kwargs):
        if army and name == 'Body_SleevePocket':
            pockets.append(sampled_panel(vertices, faces))
        elif not army:
            color = STREET.get(color, color)
            if name == 'Body_Cloth' and len(chest) < 4:
                chest.append(sampled_panel(vertices, faces))
        mesh(name, color, vertices, faces, *args, **kwargs)

    body.build(dress, army)
    if army:
        for pocket in pockets:
            sleeve_badge(mesh, pocket)
    else:
        chest_print(mesh, chest[-1])

        def posed(name, color, vertices, faces, *args, **kwargs):
            mesh(name, color, [lower.stance(*p) for p in vertices], faces, *args, **kwargs)

        backpack(posed)
