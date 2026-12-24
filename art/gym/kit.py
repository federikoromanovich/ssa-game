"""Loose training gear on the wooden benches."""

from math import cos, sin, tau, copysign
from mesh import cross, sub, unit


def _loft(g, rings, materials, axis=2):
    """Closed loft, with smooth normals across fabric panels of different colours."""
    count = len(rings[0])
    for j in range(len(rings)):
        p, n, uv, faces = g.batch(materials[max(0, j-1)])
        if j in (0, len(rings)-1):
            first = len(p)
            for i, point in enumerate(rings[j]):
                p.append(point)
                n.append(tuple((-1 if j == 0 else 1) if k == axis else 0 for k in range(3)))
                uv.append((point[0] * 5, point[3-axis] * 5))
            for i in range(1, count-1):
                a, b = first+i, first+i+1
                faces.append((first, b, a) if not j else (first, a, b))
        if not j:
            continue
        start = len(p)
        for row in (j-1, j):
            ring = rings[row]
            for i in range(count+1):
                k = i % count
                p.append(ring[k])
                tangent = sub(ring[(k+1) % count], ring[k-1])
                along = sub(rings[min(row+1, len(rings)-1)][k], rings[max(row-1, 0)][k])
                n.append(unit(cross(tangent, along)))
                uv.append((i/count, row/len(rings)))
        for i in range(count):
            a, b = start+i, start+count+1+i
            faces.extend(((a,a+1,b+1), (a,b+1,b)))


def _bag(g):
    g.group("Duffel")

    def at(x, y, z):
        return -3.48+x, .455+y, .78+z

    def rounded(v):
        return copysign(abs(v)**.69, v)

    def section(z, scale):
        contour = []
        for i in range(24):
            a = i*tau/24
            y = rounded(sin(a))
            x = rounded(cos(a)) * (.143 - .014*y)
            crease = .004 * sin(31*z + 4*a) * cos(2*a) if abs(z)<.21 else 0
            h = max(0, .119 + .125*y*scale + crease)
            contour.append(at(x*scale + crease, h, z))
        return contour

    half = [(.0, .976), (.084, 1), (.132, .975), (.187, 1), (.225, .99),
            (.233, 1.01), (.272, .975), (.292, .87), (.300, .70)]
    profile = [(-z,s) for z,s in half[:0:-1]] + half
    rings = [section(z,s) for z,s in profile]
    _loft(g, rings, ["Nylon"]*2 + ["Scarlet"]*2 + ["Nylon"]*8 + ["Scarlet"]*2 + ["Nylon"]*2)
    for i in (2, 4, 12, 14):
        edge = [(x, max(y, .459), z) for x,y,z in rings[i]]
        g.tube("Cord", edge, .0036, 6, closed=True)

    # Side compartment with a raised welt, metal slider and short pull tab.
    g.box("Indigo", at(.136,.102,0), (.044,.128,.241), .019)
    g.box("Tread", at(.158,.139,0), (.005,.011,.196), .002)
    g.box("Zinc", at(.163,.138,.074), (.008,.013,.018), .002)
    g.rod("Zinc", at(.164,.138,.074), at(.167,.112,.061), .004)
    for j in range(16):
        z = -.096 + j*.012
        g.box("Cord", at(.159,.06,z), (.002,.0018,.006))

    top = [(x,y+.002,z) for x,y,z in (r[6] for r in rings[3:-3])]
    g.tube("Tread", top, .007, 8)
    g.tube("Zinc", [(x,y+.006,z) for x,y,z in top], .0024, 5)
    g.box("Zinc", at(0,.255,.187), (.018,.012,.024), .003)
    g.rod("Rim", at(0,.259,.183), at(.018,.259,.148), .005)

    for sign in (-1, 1):
        for z in (-.143, .143):
            g.box("Tread", at(sign*.138,.106,z), (.022,.177,.034), .006)
            g.box("Scarlet", at(sign*.149,.104,z), (.004,.153,.016))
            g.box("Zinc", at(sign*.14,.192,z), (.024,.022,.042), .004)
        path = [(.138,.19,-.143), (.119,.246,-.143), (.074,.305,-.129),
                (.042,.333,-.088), (.037,.343,-.049), (.037,.344,.054),
                (.049,.331,.089), (.089,.298,.128), (.118,.249,.143), (.138,.19,.143)]
        handle = [at(sign*x, h + (.018 if sign<0 and h>.29 else 0), z) for x,h,z in path]
        g.tube("Tread", handle, .011, 8)
        g.tube("Scarlet", handle[3:7], .014, 8)


def _bottle(g, x, z, shaker):
    g.group("Shaker" if shaker else "Flask")
    if shaker:
        profile = [(0,.036), (.009,.04), (.142,.049), (.16,.049), (.177,.038), (.183,.034)]
        colours = ["Tread", "Seafoam", "Tread", "Tread", "Cord"]
    else:
        profile = [(0,.032), (.008,.038), (.107,.038), (.122,.033), (.136,.033),
                   (.145,.037), (.173,.037), (.194,.027), (.199,.026)]
        colours = ["Tread", "Cord", "Scarlet", "Scarlet", "Cord", "Cord", "Cord", "Tread"]
    rings = [[(x+r*cos(tau*i/20), .455+h, z-r*sin(tau*i/20)) for i in range(20)]
             for h,r in profile]
    _loft(g, rings, colours, axis=1)

    def cap(mat, y, end, r):
        g.rod(mat, (x,.455+y,z), (x,.455+end,z), r, 20)
    if shaker:
        cap("Tread", .181,.204,.016)
        g.box("Seafoam", (x,.661,z-.022), (.036,.012,.083), .005)
        g.box("Seafoam", (x,.645,z-.041), (.036,.03,.014), .004)
    else:
        cap("Scarlet", .198,.22,.03)
        cap("Tread", .219,.23,.023)
        cap("Rim", .229,.247,.012)
        cap("Tread", .243,.249,.014)
        for i in range(16):
            a = i*tau/16
            g.box("Rim", (x+.03*cos(a),.664,z+.03*sin(a)), (.003,.017,.003))


def _towel(g):
    g.group("Towel")
    def p(a,r,z):
        return 3.48+r*cos(a), .526+r*sin(a), 1.97+z
    profile = [(-.141,.062),(-.137,.07),(-.12,.071),(-.107,.071),(-.10,.071),
               (-.096,.071),(.096,.071),(.1,.071),(.107,.071),(.12,.071),(.137,.07),(.141,.062)]
    _loft(g, [[p(i*tau/24,r,z) for i in range(24)] for z,r in profile],
          ["Terry" if i not in (2,4,6,8) else "Indigo" for i in range(11)])
    for side in (-1,1):
        coil = [p(i*tau/28,.009+i*.00096,side*.141) for i in range(57)]
        g.tube("Cord", coil, .004, 5)


def build(g):
    g.material("Nylon", "#233456", .82, texture="rubber")
    g.material("Terry", "#e7daba", .95, texture="rubber")
    g.material("Seafoam", "#378487", .76)
    _bag(g)
    _bottle(g, -3.48, .30, False)
    _towel(g)
    _bottle(g, 3.48, 2.24, True)
