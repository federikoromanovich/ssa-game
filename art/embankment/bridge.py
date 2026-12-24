"""Covered river crossing. Scene coordinates in metres, arch centred on x = -27."""
from math import cos, sin, hypot, pi

from mesh import sub, cross, unit

Z = -33.0
IRON, PATINA, GILT = "BridgeIron", "BridgePatina", "BridgeGilt"
RIB, AMBER, EDGE = "BridgeRib", "BridgeAmber", "BridgeEdge"
LAMP, MILK, LIT = "BridgeLamp", "BridgeMilk", "BridgeLit"
GLASS, SKY, SLATE = "BridgeGlass", "BridgeSky", "BridgeSlate"
ROCK, ASH, TRIM, LOCK = "BridgeRock", "BridgeAsh", "BridgeTrim", "BridgeLock"


def _palette(g):
    g.material(IRON, "#253549", .39, .68)
    g.material(PATINA, "#56828e", .46, .42, light=.043)
    g.material(GILT, "#d29453", .34, .57, light=.108)
    g.material(RIB, "#b55227", .47, .28, light=.31)
    g.material(AMBER, "#ffaa40", .44, .31, light=.61)
    g.material(EDGE, "#ffcb68", .4, .18, light=.86)
    g.material(LAMP, "#ffdf9a", .28, light=1)
    g.material(MILK, "#ffebbe", .31, light=.58)
    g.material(LIT, "#ffde96", .3, light=.27)
    g.material(GLASS, "#3b6286", .19, .29, light=.115)
    g.material(SKY, "#5f94b1", .23, .36, light=.14)
    g.material(SLATE, "#293e61", .36, .51, light=.054)
    g.material(ROCK, "#829baa", .85, texture="stone", light=.049)
    g.material(ASH, "#adbdc3", .81, texture="stone", light=.075)
    g.material(TRIM, "#e1ddc2", .74, texture="stone", light=.093)
    g.material(LOCK, "#ffbe7b", .82, texture="stone", light=.22)


def _quad(g, mat, points, uv=None):
    p, n, t, f = g.batch(mat)
    offset = len(p)
    normal = unit(cross(sub(points[1], points[0]), sub(points[2], points[0])))
    p.extend(points)
    n.extend([normal]*4)
    t.extend(uv or [(x, -y) for x, y, z in points])
    f.extend([(offset, offset+1, offset+2), (offset, offset+2, offset+3)])


def _block(g, mat, z, depth, corners, inner=None):
    """Prismatic voussoir or girder with four counter-clockwise profile points."""
    a, b = z - depth/2, z + depth/2
    _quad(g, mat, [(x, y, b) for x, y in corners])
    _quad(g, mat, [(x, y, a) for x, y in reversed(corners)])
    for i, (x, y) in enumerate(corners):
        u, v = corners[(i+1) % 4]
        length = hypot(u-x, v-y)
        _quad(g, inner if i == 0 and inner else mat,
              ((x,y,a), (u,v,a), (u,v,b), (x,y,b)),
              ((0,a), (length,a), (length,b), (0,b)))


def _girder(g, mat, z, a, b, height, depth):
    x, y = a
    u, v = b
    scale = height / (2*hypot(u-x, v-y))
    dx, dy = scale*(v-y), scale*(x-u)
    _block(g, mat, z, depth, [(x+dx,y+dy), (u+dx,v+dy),
                              (u-dx,v-dy), (x-dx,y-dy)])


def _truss(g):
    """Two tied arches, each passing from under the deck to above the gallery."""
    def chord(i, h=0.0):
        k = i/20-1
        return -27+21.15*k, 8.15-7.82*k*k+h

    for side in (-1, 1):
        z = Z+side*2.52
        for i in range(40):
            # Spaced rolled flanges, with a bright front lip and a darker return.
            color = AMBER if 6 <= i < 34 else RIB
            for y in (0, -1.02):
                a, b = chord(i, y), chord(i+1, y)
                _girder(g, RIB, z, a, b, .214, .33)
                _girder(g, color, z+.171*side, a, b, .134, .034)
                _girder(g, EDGE if not y else GILT, z+.198*side,
                        chord(i, y+.086), chord(i+1, y+.086), .044, .045)
            high, low = chord(i), chord(i, -1.02)
            _girder(g, GILT, z, high, low, .08, .125)
            _girder(g, color, z+.063*side, high if i % 2 else low,
                    chord(i+1, -1.02 if i % 2 else 0), .123, .16)
            x, y = high
            if i % 2 == 0 and i > 0:
                if y < 4.35:
                    _girder(g, RIB, z, high, (x, 4.82), .14, .2)
                    g.box(IRON, (x, y, Z), (.16, .2, 5.12))
                if y > 6.05:
                    _girder(g, GILT, z, low, (x, 5.04), .092, .15)
                for h in (y, y-1.02):
                    g.box(GILT, (x, h, z+side*.225), (.207, .199, .043))
                    for dx in (-.059, .059):
                        for dy in (-.054, .054):
                            g.rod(IRON, (x+dx,h+dy,z+side*.24),
                                  (x+dx,h+dy,z+side*.273), .025, 5)
                g.box(EDGE, (x, y+.146, z+side*.11), (.178, .095, .181))
                if y > 5.65:
                    g.box(LAMP, (x, y-.99, z+side*.27), (.174, .091, .105))

    # Steel crossbars seen from the river and below the far end of the walk.
    for i in range(21):
        x = -48+i*2.1
        g.box(IRON, (x, 4.58, Z), (.22, .25, 5.36))
        g.box(GILT, (x, 4.452, Z), (.32, .058, 5.5))
        if i < 20:
            g.rod(IRON, (x,4.52,Z-2.31), (x+2.1,4.52,Z+2.31), .065, 6)
            g.rod(IRON, (x,4.52,Z+2.31), (x+2.1,4.52,Z-2.31), .065, 6)


def _gallery(g):
    # The barrel vault is a series of faceted blue panes with wrought ribs.
    width, length = 2.19, 90
    g.box(IRON, (-25, 4.96, Z), (length, .55, 4.83))
    roof = [(width*sin(i*pi/16), 7.18+1.23*cos(i*pi/16)) for i in range(-8,9)]
    for i, ((z,y), (u,v)) in enumerate(zip(roof, roof[1:])):
        g.face((GLASS, SLATE, GLASS, SKY)[i % 4], (-25,(y+v)/2,Z+(z+u)/2),
               (-length,0,0), (0,v-y,u-z))
        if i % 2 == 0:
            g.box(IRON, (-25,y,Z+z), (length,.069,.069))
    g.box(PATINA, (-25,8.43,Z), (length,.108,.165))

    for i in range(46):
        x = -70 + i*2
        g.tube(IRON, [(x,y+.03,Z+z) for z,y in roof], .055, sides=5)
        if i % 3 == 0:
            g.box(PATINA, (x,8.52,Z), (.23,.16,.29))
    for side in (-1, 1):
        z = Z+side*width
        for mat,y,w,d in ((GILT,4.73,.081,.46), (RIB,4.931,.23,.47),
                          (AMBER,4.977,.047,.51), (IRON,5.21,.32,.52),
                          (PATINA,5.425,.102,.25), (IRON,6.11,.064,.13),
                          (PATINA,6.68,.083,.15), (IRON,7.12,.135,.28),
                          (GILT,7.208,.058,.327)):
            offset = .244*side if y < 5.3 else 0
            g.box(mat, (-25,y,z+offset), (length,w,d))
        for i in range(90):
            x = i-69.5
            g.box(IRON if i%2 else PATINA, (x-.5,6.27,z),
                  (.062 if i%2 else .118, 1.82,.149))
            g.face(GLASS if i%3 else SKY, (x,6.24,z-.016*side),
                   (.999*side,0,0), (0,1.76,0))
            g.face(SLATE, (x,5.783,z+.019*side), (.959*side,0,0), (0,.61,0))
            # Reflected roof lights interrupted by the gallery's vertical frames.
            if i%5 != 3:
                g.face(MILK if i%3 == 1 else LIT, (x,6.421,z+.038*side),
                       (.288*side,0,0), (0,.242 if i%4 else .369,0))
            g.box(SKY, (x,6.978,z+.038*side), (.883,.054,.041))
            if i%2 == 0:
                g.box(IRON, (x-.5,4.941,z+.523*side), (.18,.486,.157))
                g.box(LAMP, (x-.5,4.848,z+.612*side), (.126,.109,.057))
        # Open-view balustrade on the narrow maintenance ledge.
        for h in (5.8, 6.027):
            g.box(PATINA, (-25,h,z+side*.209), (length,.047,.061))
        for i in range(180):
            g.box(IRON, (i*.5-69.75,5.696,z+side*.209), (.048,.666,.055))


def _arcade(g, centre, radius, lit):
    # Real opening, stone ceiling and individual radial blocks around the arch.
    def ring(a, k):
        return centre-radius*k*cos(pi*a), 1.14+3.21*k*sin(pi*a)

    for i in range(25):
        a, b = i/25, (i+1)/25
        p, q = ring(a,1), ring(b,1)
        _block(g, ROCK, Z, 5.24, [p, q, (q[0],5.249), (p[0],5.249)],
               RIB if lit else ASH)
        extent = 1.179 if i == 12 else 1.119
        for side in (-1,1):
            z = Z+side*2.72
            stone = LOCK if i == 12 else TRIM if i%2 else ASH
            _block(g, stone, z, .268,
                   [ring(a+.001,1), ring(b-.001,1),
                    ring(b-.001,extent), ring(a+.001,extent)])
            _block(g, AMBER if lit else GILT, z+side*.01, .294,
                   [ring(a,.99),ring(b,.99),ring(b,1.01),ring(a,1.01)])
            if lit and i%2 == 0:
                x,y = ring(a+.02,.976)
                g.box(LAMP, (x,y,z-.18*side), (.133,.134,.211))
    for side in (-1,1):
        z = Z+side*2.74
        g.box(TRIM, (centre,5.22,z), (2*radius,.174,.31))
        for sign in (-1,1):
            x = centre + sign*radius*.787
            g.box(ASH, (x,4.526,z), (.134,1.2,.247))
            for dx in (-.462,.462):
                _girder(g, TRIM, z, (x+dx,4.402), (x,4.955), .106,.207)
                _girder(g, ASH, z, (x+dx,4.402), (x,3.849), .106,.207)
            g.box(LIT, (x,4.402,z+.107*side), (.215,.587,.145))


def _pier(g, x):
    g.box(ROCK, (x,1.636,Z), (2,7.28,5.68))
    for y,h,w,d,mat in ((-.64, .619,2.77,6.76,IRON), (-.24,.207,2.6,6.44,ASH),
                        (.137,.56,2.45,6.34,ROCK), (.49,.15,2.63,6.53,ASH),
                        (1.113,.176,2.18,6.1,TRIM), (4.829,.213,2.33,6.32,ASH),
                        (5.056,.244,2.57,6.61,TRIM)):
        g.box(mat, (x,y,Z), (w,h,d), .043)
    for side in (-1,1):
        for i in range(13):
            y = .72+i*.298
            for row in (-1,1):
                g.box(ASH if (i+row)%3 else ROCK, (x+.478*row,y,Z+side*2.926),
                      (.936,.284,.227), .011)
        for dx in (-.771,.771):
            g.box(TRIM, (x+dx,3.025,Z+side*3.072), (.182,3.533,.205), .02)
        z = Z+side*3
        g.box(IRON, (x,3.155,z+.069*side), (1.173,1.315,.153))
        for dx in (-.505,.505):
            for dy in (-.572,.572):
                _girder(g, GILT, z+.208*side, (x+dx,3.155), (x,3.155+dy), .069,.075)
        g.rod(GILT, (x,3.155,z+.145*side), (x,3.155,z+.246*side), .265, 12)
        g.rod(LIT, (x,3.155,z+.246*side), (x,3.155,z+.277*side), .147, 8)
        # Chamfered masonry plinth and the tall backlit square lantern.
        z = Z+side*2.884
        for y,h,w,d,mat in ((5.378,.4,1.777,1.42,ASH),(5.618,.132,1.913,1.582,GILT),
                            (5.827,.283,1.636,1.228,TRIM),(6.036,.14,1.53,1.21,IRON),
                            (7.063,1.92,1.164,.962,MILK),(8.054,.129,1.454,1.209,GILT),
                            (8.266,.285,1.698,1.517,PATINA),(8.445,.121,1.841,1.653,IRON)):
            g.box(mat, (x,y,z), (w,h,d), .032)
        for dx in (-.619,.619):
            for dz in (-.51,.51):
                g.box(TRIM, (x+dx,7.074,z+dz), (.201,2.122,.191))
                g.box(GILT, (x+dx,7.945,z+dz), (.267,.195,.241))
        for dx in (-.226,.226):
            g.box(IRON, (x+dx,7.064,z+.508*side), (.049,1.981,.066))
        for y in (6.415,7.685):
            g.box(GILT, (x,y,z+.534*side), (1.143,.055,.064))
        for dx in (-.78,.78):
            for dz in (-.65,.65):
                _quad(g, PATINA, [(x+dx,8.49,z-dz), (x+dx,8.49,z+dz),
                                  (x+dx*.23,9.17,z+dz*.23),
                                  (x+dx*.23,9.17,z-dz*.23)] if dx*dz < 0 else
                                 [(x-dx,8.49,z+dz), (x+dx,8.49,z+dz),
                                  (x+dx*.23,9.17,z+dz*.23),
                                  (x-dx*.23,9.17,z+dz*.23)])
                g.rod(GILT, (x+dx,8.49,z+dz), (x+dx*.23,9.17,z+dz*.23), .044, 5)
        g.box(IRON, (x,9.201,z), (.466,.139,.429))
        g.rod(GILT, (x,9.243,z), (x,9.943,z), .041, 8)
        g.ball(EDGE, (x,9.437,z), .149, 10, 6)


def bridge(g):
    _palette(g)
    g.group("BridgeGallery")
    _gallery(g)
    _truss(g)
    for x in (-49,-5,6):
        _pier(g,x)
    _arcade(g,.5,4.5,True)
    _arcade(g,-55,5,False)
    _arcade(g,12,5,False)
    for x,w in ((-65,10),(18.5,3)):
        g.box(ROCK, (x,1.617,Z), (w,7.28,5.24))
        g.box(ASH, (x,5.22,Z), (w,.18,5.61))
