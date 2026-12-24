"""Slavon’s rolled jersey, faded graphite jeans and pale leather sneakers.

Pattern dimensions are mm in the shared 1840 mm mannequin space. The exporter
applies final sizing to the garment, the arms and the neck together.
"""
from math import cos, sin, tau, pi, sqrt, exp
from body import grid, seam
from head import ease, mix, smooth_rows
import hands
import lower


JERSEY = '#fffcf5'
RIB = '#f2eee5'
STITCH = '#c9c4b8'


def bell(x, width):
    return exp(-(x / width)**2)


def panel(a, y, side=1, lift=0):
    """Front and back share exact armholes, shoulder ridges and side seams."""
    u = sin(a)
    k = abs(u)
    t = ease((y - 931) / 196)
    chest = ease((y - 1100) / 244)
    h = max(0, (y - 1323) / 232)
    w = 176 - 31*t + 18*chest + 20*h + 3*sin(pi*h)
    x = w*u
    neck = sqrt(max(0, 1 - (x/84)**2))
    peak = 1560 - 24*side*neck - 30*(max(0, (abs(x)-78)/120))**1.5
    yy = y + (peak-1555)*ease((h-.58)/.42)
    depth = 93 + 24*(1-t) + 14*bell(y-1340, 127)
    if side == 1:
        depth += 4*bell(y-1370, 63)*bell(k-.45, .26)
    else:
        depth += 9*bell(y-1400, 94)*bell(k-.53, .34) - 5*bell(y-1090, 80)
    loft = ease((h-.52)/.48)
    cap = 84*sqrt(max(0, 1-(2*h-1)**2))
    z = sqrt(mix(depth**2*(1-u*u), (68*neck)**2, loft) + (cap*k)**2)
    # Tension runs diagonally from the shoulder. Free vertical flutes
    # broaden into asymmetric folds where the shirt rests on the jeans.
    def crease(centre, width):
        d = (y-centre)/width
        return bell(d, 1) - .70*bell(d-1.24, .71)
    wave = .009*y
    f = (2.1*sin(10*a + wave + side) + 1.3*sin(16*a - 1.2*wave)
         + .72*sin(24*a + 1.7*wave))
    f += bell(k-.58,.37)*(5.7*crease(963+46*k-15*u,16)
                         + 6.1*crease(1077-64*k+18*u,15)
                         + 4.5*crease(1081+47*k-18*u,19))
    f += bell(k-.69,.34)*(5.1*crease(1110+190*k+8*u,17)
                         + 3.6*crease(1446-128*k,16)
                         + 3.7*crease(1180+147*k,12))
    f += 2.4*sin(14*a+.012*y)*bell(y-931,76)
    f = f*(1-k**8) + k**8*(6*crease(1015+12*u,16)+4*crease(1095-25*u,25))
    f *= ease((1555-y)/75)
    yy += (8*u + 10*k*k + 4*sin(4*a+side)*(1-u*u))*bell(y-931,72)
    bend = -11 + 12*(1-ease((y-1124)/262)) - 4*bell(y-931,80)
    pos = (x + (f+lift)*u, yy, bend + side*(z+(f+lift)*cos(a)))
    around = ease((h-.36)/.64)
    uv = (301+mix(a*157, x+14*u, around),
          mix(1590-yy+.09*z, 1587-y+z*.72, around))
    shade = .985 - .31*bell(y-1323,75)*k**6 - .048*bell(y-931,12) + .015*f
    return pos, uv, shade


def shirt(mesh):
    for side in (-1, 1):
        for start, end, rows in ((931,1323,76), (1323,1555,36)):
            def surface(u, v):
                t = v if start == 931 else .5-.5*cos(v*pi)
                return panel((u-.5)*pi, mix(start,end,t), side)
            grid(mesh, 'Jersey', JERSEY, surface, 88, rows, side, 'cotton')
        for height in (936, 942):
            seam(mesh,[panel((i/88-.5)*pi,height,side,.52)[0] for i in range(89)], STITCH, .62)
        # Hem folds under, with a darker underside.
        def hem(u,v):
            p, uv, _ = panel((u-.5)*pi,931,side,-2.5*ease(v*3)-6*v)
            return (p[0],p[1]+10*v*v-1.6*sin(pi*v),p[2]), (uv[0],uv[1]+14*v), .79-.34*v
        grid(mesh, 'Turnback', JERSEY, hem, 88, 6, -side, 'cotton')
    # Rib-knit crew neckline, seated around the shared neck profile.
    def neck(u,v):
        a = tau*u
        rows = [(1552,91,76,25),(1559,89,73,25),(1565,84,71,25),
                (1565,80,68,25),(1562,76,64,25),(1557,73,61,24),(1552,71,58,22)]
        y,w,d,drop = smooth_rows(rows,v*6)
        return (w*sin(a),y-(drop+1.4)*cos(a),-11+d*cos(a)), (80*a+62,1512-y), .99-.4*ease((v-.59)/.35)
    grid(mesh,'Rib',RIB,neck,120,23,1,'cotton')
    for h in (.18,.44):
        seam(mesh,[neck(j/120,h)[0] for j in range(121)], STITCH, .77)
    for s in (-1,1):
        sleeve(mesh, s)

    # Single breast pocket. Match the underlying weave by projecting the
    # panel UVs into a second layer and add two bartacks at the opening.
    def pocket(u,v):
        a = .225 + .756*u
        y = 1246 + 142*v + (19*abs(2*u-1)+3*u)*(1-v)
        edge = ease(min(u,1-u,v)*17)
        roll = 1.5*bell(v-.96,.037)
        lift = -.8 + edge*(3.25+2.25*sin(pi*u)*v+roll)
        return panel(a,y,1,lift)
    grid(mesh,'BreastPocket',JERSEY,pocket,30,31,1,'cotton')
    def pocket_line(u,v):
        (x,y,z),_,_ = pocket(u,v)
        return x+.4,y,z+.48
    for u in (.048,.952):
        seam(mesh,[pocket_line(u,.05+.94*j/25) for j in range(26)], STITCH, .67)
        seam(mesh,[pocket_line(u,.937+.056*j/5) for j in range(6)], STITCH, 1.08)
    for v in (.054,.896,.94):
        seam(mesh,[pocket_line(.048+.904*j/32,v) for j in range(33)], STITCH, .63)
    # A folded, understated slate-coloured fabric tab.
    def label(u,v):
        (x,y,z), uv, _ = pocket(.77+.155*u, .83+.167*v)
        d = -.3 + 2.2*ease(12*min(u,1-u,v,1-v))
        return (x+d*.75,y,z+d*.68),uv,.92
    grid(mesh,'Tab','#5a6b75',label,12,10,1,'cotton')


def sleeve(mesh, s):
    def armhole(a):
        return panel(s*pi/2,1323+116*(1+cos(a)),1 if sin(a)>=0 else -1)[0]
    def rim(a,y,offset=0):
        k, q = cos(a), sin(a)
        fold = (1.45*sin(6*a+y/48) + sin(9*a-y/80+s) + .85*cos(14*a+y/24))
        x = 239 - .14*(y-1272) + k*(61.5+offset+fold)
        z = -10 + q*(69.5+offset+fold)
        pt = hands.relax(s,x,y + k*8 + 1.8*sin(3*a+s),z)
        return pt, ((a-pi)*64+s*77,1580-y), .96+.018*fold+.04*k
    def cap(u,v):
        a = (u-.5)*tau
        q = cos(a)
        p = armhole(a)
        end = rim(a,1295)[0]
        m = .5+.5*q
        c1 = p[0]+s*(58*m+4*(1-m)), p[1]-10-18*m, p[2]+sin(a)*6
        c2 = end[0]+s*(1-4*m), end[1]+11+128*m, end[2]+sin(a)*7
        pt = [p[i]*(1-v)**3 + 3*c1[i]*(1-v)**2*v + 3*c2[i]*(1-v)*v*v + end[i]*v**3 for i in range(3)]
        f = (1.6*sin(6*a+v*7+s) + 1.35*sin(12*a-v*4)
             + 4.2*sin(5*a+11*v)*bell(q+.37,.51))*sin(v*pi)
        pt[0] += s*f*q
        pt[2] += f*sin(a)
        return pt, ((a-pi)*64+s*77,285-(1-v)*(46+205*m)), .95+.05*q-.16*(1-v)*(1-m)+.022*f
    grid(mesh,'Jersey',JERSEY,cap,72,32,s,'cotton')
    seam(mesh,[armhole(i*pi/36) for i in range(73)], STITCH, .9, 7)
    seam(mesh,[cap(i/72,.046)[0] for i in range(73)], STITCH, .58)
    # Double roll: a rounded fold at the top and a curved underside that
    # turns in far enough to meet the arm, covering the open sleeve end.
    rows = [(1295,0),(1290,0),(1289,1.5),(1293,2.4),(1298,3.8),(1299,5.3),
            (1295,6.6),(1288,6),(1279,5.6),(1274,6.5),(1271,5),(1270,2),
            (1272,-1),(1277,-5),(1284,-13),(1288,-20)]
    def fold(u,v):
        a = tau*(u-.5)
        y,off = smooth_rows(rows,v*15)
        pt, (tx,_), shade = rim(a,y,off)
        return pt,(tx,285+75*v),shade-.18*bell(v-.12,.13)-.43*ease((v-.76)/.19)
    grid(mesh,'RolledCuff',RIB,fold,72,36,s,'cotton')
    for h in (6/15,8.5/15):
        seam(mesh,[fold(i/72,h)[0] for i in range(73)],STITCH,.72)


def denim_and_shoes(mesh):
    # Reuse the shared trouser topology, but change the cut, wash and shoe
    # profile here. Positioning all layers together keeps seams registered.
    palette = {
        'Legs':'#515257', 'Rear':'#47484c', 'Outseam':'#67676c',
        'Piping':'#626266', 'Stitch':'#666363', 'Eyelets':'#86827a',
        'Sole':'#504f50', 'Midsole':'#f1ede4', 'Welt':'#c6c2b9',
        'Upper':'#e3e1da', 'Toe':'#bbbcb9', 'Band':'#77858a',
        'Cuff':'#b8b8b5', 'EyeletHole':'#565356', 'Laces':'#fffaf0',
    }
    def piece(name,color,verts,faces,uv=None,rough=.84,texture=None):
        part = name.removeprefix('Body_')
        pts, wash = [], []
        for x,y,z in verts:
            # Taper the knee slightly. Widen the opening over the shoe.
            k = 1 - .073*bell(y-.57,.211) + .052*bell(y-.193,.061)
            foot = ease((.29-y)/.12)
            centre = (.13 if x>0 else -.13)*(1-ease((y-.662)/.152))
            advance = -.035 if x>0 else .036
            x = centre + (x-centre)*mix(k,.96,foot)
            if part == 'Legs':
                # Separate the front and back edges just above the inseam.
                # This opens the saddle gradually while keeping paired
                # vertices on opposite halves of the waist coincident.
                if .8305 < y < .85 and abs(x)<.00001:
                    z += (.00065 if z>-.00587 else -.00065)*bell(y-.831,.007)
            if part == 'Toe':
                # Tuck the rear edge of the top disk inside the previous
                # ring. Its old overhang reversed the shading at the instep.
                z += .009*ease((y-.076)/.004)*ease((.136+advance-z)/.044)
            z = mix(z*k,advance+(z-advance)*1.046,foot)
            y -= .018*bell(y-.169,.085)*ease(y/.08)
            pts.append((x,y,z))
            if uv is not None:
                # Fine wear on the thighs, whisker lines and knee fronts.
                front = ease((z+.004)/.07)
                fade = (.19*bell(y-.72,.119)+.155*bell(y-.512,.064))
                ridge = (.06*cos(176*y+41*abs(x))*bell(y-.8,.058))
                tint = .761 + (fade+ridge)*front + .027*sin(x*98+y*12)
                wash.append((tint,tint,tint))
        mesh(name,palette.get(part,color),pts,faces,uv=uv,rough=rough,texture=texture,colors=wash or None)
    lower.build(piece, False)


def build(mesh):
    def posed(name, color, verts, faces, *args, **kwargs):
        mesh(name, color, [lower.stance(*p) for p in verts], faces, *args, **kwargs)
    shirt(posed)
    denim_and_shoes(posed)
