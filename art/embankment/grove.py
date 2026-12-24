"""Small riverside park. All foliage and branches use opaque geometry."""
from math import cos, sin, tau
from random import Random

from mesh import add, sub, mul, unit, cross, perpendicular

SOIL = .68
GREEN = ("ParkPine", "ParkMoss", "ParkFern", "ParkLime")
GOLD = ("ParkOchre", "ParkHoney", "ParkWheat", "ParkStraw")
RED = ("ParkWine", "ParkRust", "ParkCopper", "ParkApricot")
BARK, RIDGE = "ParkBark", "ParkRidge"


def _palette(g):
    g.material(BARK, "#503c40", .94)
    g.material(RIDGE, "#876051", .86)
    for palette, colors in (
        (GREEN, ("#213f42", "#326352", "#608350", "#a9b654")),
        (GOLD, ("#795032", "#bf742a", "#ed9e31", "#ffd379")),
        (RED, ("#592e39", "#993c2e", "#d55729", "#ff9141")),
    ):
        for name, color, glow in zip(palette, colors, (.006, .012, .018, .029)):
            g.material(name, color, .81, light=glow)


def _ray(p, angle, reach, height):
    return add(p, (reach*cos(angle), height, reach*sin(angle)))


def _limb(g, path, radii, sides):
    """Tapered, jointed limb. Buried ends sit inside parent limb and foliage."""
    previous = None
    for i, (p, radius) in enumerate(zip(path, radii)):
        tangent = unit(sub(path[min(i+1,len(path)-1)], path[max(i-1,0)]))
        if i == 0:
            u = perpendicular(tangent)
        v = unit(cross(tangent, u))
        u = cross(v, tangent)
        ring = []
        for j in range(sides):
            a = tau*j/sides
            n = add(mul(u,cos(a)),mul(v,sin(a)))
            ring.append((add(p,mul(n,radius)),n))
        if previous:
            for j in range(sides):
                mat = RIDGE if j%3 == 1 else BARK
                pos,norm,uv,faces = g.batch(mat)
                k = len(pos)
                for q,n in previous[j-1], previous[j], ring[j], ring[j-1]:
                    pos.append(q)
                    norm.append(n)
                    uv.append((0,0))
                faces.extend(((k,k+1,k+2),(k,k+2,k+3)))
        previous = ring


def _blade(g, mat, root, tip, half_width, fold):
    """A folded two-triangle leaf oriented towards the promenade."""
    pos,norm,uv,faces = g.batch(mat)
    k = len(pos)
    n = unit(cross(sub(tip,root),half_width))
    if n[0] > 0:
        n = mul(n,-1)
        half_width = mul(half_width,-1)
    mid = add(mul(add(root,tip),.5),mul(n,fold))
    left, right = sub(mid,half_width), add(mid,half_width)
    pos.extend((root,left,tip,right))
    norm.extend([n]*4)
    uv.extend([(0,0)]*4)
    faces.extend(((k,k+1,k+2),(k,k+2,k+3)))


def _spray(g, rng, root, colors, size, count):
    angle = rng.uniform(-.6,.6)
    for i in range(count):
        a = angle + (i-(count-1)*.5)*.81 + rng.uniform(-.2,.2)
        r = size*rng.uniform(.65,1.3)
        tip = add(root, (-r*rng.uniform(.28,.99), -r*cos(a), r*sin(a)))
        color = colors[rng.choice((1,2,2,3))]
        _blade(g,color,root,tip,(0,.27*r*sin(a),.27*r*cos(a)),r*.14)


def _clump(g, rng, center, size, colors, sides, sprays, leaf_size):
    """Distorted masses with shaded undersides and broken leafy outlines."""
    rx,ry,rz = size
    phase = rng.random()*tau
    rings = []
    for h in (-.43,.47):
        ring = []
        for j in range(sides):
            a = phase + j*tau/sides
            radius = rng.uniform(.72,1.06)
            d = (radius*cos(a),h+rng.uniform(-.14,.14),radius*sin(a))
            ring.append((add(center,(rx*d[0],ry*d[1],rz*d[2])),
                         unit((d[0]/rx,d[1]/ry,d[2]/rz))))
        rings.append(ring)
        phase += .5*tau/sides
    bottom = (_ray(center,phase,.13*rx,-ry), (0,-1,0))
    top = (_ray(center,phase,.21*rx,ry), (0,1,0))
    lo, hi = rings
    for j in range(sides):
        facets = ((bottom,lo[j-1],lo[j]), (lo[j-1],hi[j-1],lo[j]),
                  (lo[j],hi[j-1],hi[j]), (top,hi[j],hi[j-1]))
        for tri, value in zip(facets, (0,rng.choice((0,1,1)),1,rng.choice((1,2,2)))):
            pos,norm,uv,faces = g.batch(colors[value])
            k = len(pos)
            for pt, n in tri:
                pos.append(pt)
                norm.append(n)
                uv.append((0,0))
            faces.append((k,k+1,k+2))
    if sprays:
        anchors = [p for p, n in lo+hi if n[0]<.24]
        rng.shuffle(anchors)
        for point in anchors[:sprays]:
            _spray(g,rng,point,colors,leaf_size,5)


def _broadleaf(g, rng, x, z, s, palette):
    origin = (x,SOIL,z)
    a = rng.random()*tau
    fork = _ray(origin,a,.215*s,2.52*s)
    crown = _ray(fork,a+2.7,.35*s,3.54*s)
    _limb(g,[_ray(origin,0,0,-.074),_ray(origin,a,.04*s,.52*s),
             _ray(origin,a-.6,.139*s,1.81*s),fork,_ray(fork,a,.12*s,1.32*s),crown],
          [r*s for r in (.432,.247,.213,.178,.13,.048)],9)
    for j in range(6):
        angle = a+j*tau/6
        _limb(g,[_ray(origin,angle,.132*s,.39*s),_ray(origin,angle,.327*s,.103*s),
                 _ray(origin,angle,rng.uniform(.6,.95)*s,-.049)],
              (.123*s,.101*s,.033*s),5)
    for j in range(11):
        # Stagger the fork heights and rotate the branch whorls to avoid rows.
        angle = a + j*2.39996
        rise = j*.258*s
        reach = s*rng.uniform(1.5,2.06)*(1-.038*j)
        start = add(fork,(0,rise*.89,0))
        mid = _ray(start,angle-.21,.61*reach,s*rng.uniform(.44,.87))
        end = _ray(fork,angle,reach,s*rng.uniform(1.22,1.75)+rise)
        _limb(g,[start,mid,end],(.121*s,.092*s,.032*s),6)
        twig = _ray(mid,angle+1.06,.68*reach,.67*s)
        _limb(g,[mid,twig],(.062*s,.022*s),5)
        size = rng.uniform(.86,1.15)*s
        _clump(g,rng,end,(1.18*size,.91*size,1.21*size),palette,8,4,.208*size)
        _clump(g,rng,twig,(.69*size,.61*size,.73*size),palette,6,3,.183*size)
        for k in range(4):
            q = _ray(end,angle+k*1.57,.833*size,rng.uniform(-.41,.57)*size)
            _clump(g,rng,q,(.572*size,.48*size,.598*size),palette,6,3,.171*size)
    _clump(g,rng,crown,(1.5*s,1.12*s,1.5*s),palette,8,4,.22*s)


def _poplar(g,rng,x,z,s,colors):
    root = (x,SOIL,z)
    a = rng.random()*tau
    _limb(g,[add(root,(0,-.053,0)),_ray(root,a,.09*s,2*s),
             _ray(root,a+.61,.185*s,6.6*s)],(.226*s,.151*s,.058*s),7)
    for j in range(5):
        h = (3.03+j*1.28)*s
        width = s*(1.34-j*.163)
        center = _ray(root,a,.19*s,h)
        _clump(g,rng,center,(width,1.48*s,width),colors,7,0,0)
        for k in range(4):
            p = _ray(center,a+j*.89+k*1.57,.84*width,rng.uniform(-.57,.35)*s)
            _clump(g,rng,p,(.646*width,1.089*s,.658*width),colors,6,1,.181*s)


def _borders(g, rng):
    # Low, asymmetric islands between pools of light, preserving the lamp gaps.
    for z in (-25,-16,-13,-5,4,7,14,17,24,28,33,40):
        color = rng.choice((GREEN,GREEN,RED))
        for _ in range(6):
            scale = rng.uniform(.45,.81)
            loc = (rng.uniform(5.31,7.23),SOIL+.61*scale,z+rng.uniform(-1.6,1.6))
            _clump(g,rng,loc,(scale,scale,1.171*scale),color,7,4,.113)
            for k in range(3):
                tip = _ray(loc,k*2.09,.75*scale,rng.uniform(-.31,.45)*scale)
                _clump(g,rng,tip,(.52*scale,.549*scale,.579*scale),color,5,2,.122)
    for _ in range(640):
        z = rng.uniform(-27.9,46.1)
        x = rng.uniform(4.59,6.54)
        height = rng.uniform(.117,.424)
        if abs(z)<21 and abs(z-round(z/10)*10)<1.07:
            height *= .56
        root = (x,SOIL-.018,z)
        color = rng.choice((GREEN,GREEN,GREEN,GOLD))
        for j in range(8):
            angle = j*2.4
            h = height*rng.uniform(.68,1.25)
            tip = _ray(root,angle,height*rng.uniform(.31,1.01),h)
            _blade(g,color[rng.choice((0,1,1,2))], root,tip,
                   (0,0,.097*h),.107*h)


def grove(g):
    _palette(g)
    rng = Random(83913)
    g.group("ParkCanopy")
    for x,z,s,palette in (
        (8.59,-24,.97,GREEN), (9.17,-16,1.13,GOLD), (7.61,-12.3,.81,RED),
        (8.93,-4.1,1.16,GREEN), (7.52,4.35,.93,GOLD), (10.08,7.82,.81,GREEN),
        (8.92,14.4,1.09,RED), (8.57,23.1,1.14,GOLD), (10.34,27.6,.89,GREEN),
        (8.32,34,.97,RED), (8.67,41.32,1,GREEN),
    ):
        _broadleaf(g,rng,x,z,s,palette)
    for i,z in enumerate((-25,-21,-17,-10,-7,-2,3,7,11,17,21,29,33,39,44)):
        _poplar(g,rng,rng.uniform(12.13,15.77),z,rng.uniform(.83,1.249),
                GOLD if i in (0,5,9,13) else GREEN)
    g.group("ParkBorder")
    _borders(g,rng)
