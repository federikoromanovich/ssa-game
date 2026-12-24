"""Furniture and food props, modelled in metres in the room coordinate system."""
from math import ceil, cos, sin, tau, sqrt
from random import Random

from mesh import add, cross, mul, sub, unit

TOP = .755
# The last two columns give the number of seats and the upholstery colour.
TABLES = (
    (-6.07, .15, 4, "DiningFir"),
    (-6.07, 3.54, 2, "DiningClay"),
    (5.90, -1.20, 2, "DiningFir"),
    (5.90, 2.10, 4, "DiningClay"),
    (5.90, 5.25, 2, "DiningFir"),
    (-2.28, 5.16, 4, "DiningClay"),
    (1.78, 5.16, 4, "DiningFir"),
)


def _chairs(index):
    x, z, count, colour = TABLES[index]
    for side in (-1, 1):
        for j, dz in enumerate((-.359, .359) if count == 4 else (0.,)):
            # Allow for chairs that have been left a little further out.
            d = (.704, .801, .736, .861, .786)[(index * 2 + side + j) % 5]
            yield x + d*side, z + dz, side, colour


# Seven tables followed by the chairs, all measured up from Y = 0.
COLLISIONS = [(x, z, .9, 1.50 if n == 4 else .9, TOP) for x, z, n, _ in TABLES]
COLLISIONS += [(x+.024*s, z, .529, .488, .842) for i in range(len(TABLES))
               for x, z, s, _ in _chairs(i)]

INK, STEEL, OAK = "DiningInk", "DiningSteel", "DiningOak"
PAPER, IVORY, GREEN, RED = "DiningPaper", "DiningIvory", "DiningGreen", "DiningRed"
GOLD, FRY = "DiningGold", "DiningFry"
BUN, TOAST, BEEF, LEAF = "DiningBun", "DiningToast", "DiningBeef", "DiningLeaf"


def _palette(g):
    g.material(INK, "#2a292c", .39, .46)
    g.material(STEEL, "#efeddf", .32, .65, texture="metal")
    g.material(OAK, "#edba86", .42, texture="wood")
    g.material("DiningFir", "#20614d", .52, texture="leather")
    g.material("DiningClay", "#ce5a34", .52, texture="leather")
    g.material("DiningCream", "#fff4db", .32, texture="stone")
    g.material(PAPER, "#fff6e2", .85)
    g.material(IVORY, "#fffcf2", .31)
    g.material(GREEN, "#0b5742", .38)
    g.material(RED, "#f04219", .38)
    g.material(GOLD, "#ffad1b", .58)
    g.material(FRY, "#ffda79", .68)
    g.material(BUN, "#e79a47", .63)
    g.material(TOAST, "#bd5723", .53)
    g.material(BEEF, "#622c18", .66)
    g.material(LEAF, "#93c52e", .62)


def _surface(g, mat, rows, loop=True, reverse=False, caps=False, flat_top=True):
    """Separate profiles for the rolled edges, seating shells and tapered dishes."""
    points, normals, uv, faces = g.batch(mat)
    offset = len(points)
    width = len(rows[0])
    orient = -1 if reverse else 1
    for j, ring in enumerate(rows):
        for i, p in enumerate(ring):
            before = i-1 if loop or i > 0 else i
            after = (i+1) % width if loop or i+1 < width else i
            t = sub(rows[min(j+1,len(rows)-1)][i], rows[max(j-1,0)][i])
            u = sub(ring[after],ring[before])
            points.append(p)
            normals.append(mul(unit(cross(t,u)),orient))
            uv.append((p[0]+p[1]*.71,p[2]+p[1]*.69))
            if j and after != i:
                a = offset + width*(j-1) + i
                b = offset + width*(j-1) + after
                if reverse:
                    faces.extend(((a,b,a+width),(b,b+width,a+width)))
                else:
                    faces.extend(((a,a+width,b),(b,a+width,b+width)))
    if caps:
        for j, side in [(0,-1),(-1,1)]:
            if side > 0 and not flat_top:
                continue
            k = len(points)
            ring = rows[j]
            center = tuple(sum(axis)/width for axis in zip(*ring))
            for p in (center, *ring):
                points.append(p)
                normals.append((0,side,0))
                uv.append((p[0]+p[1]*.71,p[2]+p[1]*.69))
            for i in range(width):
                a, b = k+1+i, k+1+(i+1)%width
                faces.append((k,b,a) if side > 0 else (k,a,b))


def _rim(x, z, y, w, d, radius, steps):
    ring = []
    for c, (sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for i in range(steps+1):
            t = (c+i/steps)*tau/4
            ring.append((x+sx*(w/2-radius)+radius*cos(t), y,
                         z+sz*(d/2-radius)+radius*sin(t)))
    return ring


def _slab(g, mat, x, z, low, high, w, d, radius, roll):
    rows = [_rim(x,z,h,w-2*b,d-2*b,radius-b,4) for h,b in
            ((low,roll),(low+roll,0.),(high-roll,0.),(high,roll))]
    _surface(g,mat,rows,caps=True,flat_top=high!=TOP)
    if high == TOP:
        # Bake local contact shadows under each prop without darkening the
        # whole table through interpolation from a single central vertex.
        a,b,r = w/2-radius,d/2-radius,radius-roll
        def patch(dx,dz,width,depth):
            nx,nz = ceil(width/.052),ceil(depth/.052)
            strips = [[(x+dx+width*(i/nx-.5),high,z+dz+depth*(j/nz-.5))
                       for i in range(nx+1)] for j in range(nz+1)]
            _surface(g,mat,strips,loop=False)
        patch(0.,0.,2*a,2*b)
        for side in (-1,1):
            patch(side*(a+r/2),0.,r,2*b)
            patch(0.,side*(b+r/2),2*a,r)
        pos,n,uv,faces = g.batch(mat)
        for i,(sx,sz) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
            k=len(pos)
            for p in [(x+sx*a,high,z+sz*b)] + rows[-1][i*5:(i+1)*5]:
                pos.append(p)
                n.append((0,1,0))
                uv.append((p[0]+high*.71,p[2]+high*.69))
            for j in range(4):
                faces.append((k,k+j+2,k+j+1))


def _turn(g, mat, x, y, z, profile, sides=18, wobble=0.):
    rows = []
    for h, r in profile:
        ring = []
        for i in range(sides):
            a = tau*i/sides
            radius = r + wobble*(.6*cos(a*7)+.4*sin(a*11))
            ring.append((x+radius*cos(a), y+h,z+radius*sin(a)))
        rows.append(ring)
    _surface(g,mat,rows,caps=True)


def _seat(g,x,z,side,colour):
    # Bent tubular base with ferrules and anti-slip feet.
    def p(d,h,w):
        return x+d*side,h,z+w
    for w in (-1,1):
        g.tube(INK,[p(-.215,.024,w*.205),p(-.154,.366,w*.156),
                    p(-.119,.402,w*.156),p(.113,.402,w*.156),
                    p(.154,.366,w*.156),p(.21,.024,w*.205)],.016,9)
        for d in (-.215,.21):
            g.rod(INK,p(d,0,w*.205),p(d,.027,w*.205),.019,8)
            g.rod(STEEL,p(d,.023,w*.205),p(d,.034,w*.205),.018,8)
        g.tube(INK,[p(.123,.383,w*.156),p(.174,.43,w*.163),
                    p(.216,.537,w*.161),p(.226,.645,w*.159)],.015,8)
    for d in (-.118,.118):
        g.rod(INK,p(d,.397,-.16),p(d,.397,.16),.012,8)
    _slab(g,OAK,x,z,.404,.431,.455,.472,.074,.006)
    _slab(g,colour,x-.006*side,z,.429,.478,.459,.465,.079,.017)
    # Continuous sculpted wrap. The back is oak and the inner panel padded.
    def curve(h, depth, width):
        result = []
        for i in range(15):
            q = i/7-1
            result.append(p(depth-.089*q*q, h-.037*q*q,q*width))
        return result
    outer = [curve(*row) for row in [
        (.537,.204,.182),(.554,.224,.2),(.591,.23,.217),(.738,.259,.237),
        (.819,.272,.23),(.842,.268,.212),(.842,.249,.21)]]
    inner = [curve(*row) for row in [
        (.537,.204,.182),(.55,.192,.194),(.591,.184,.21),(.738,.214,.23),
        (.819,.224,.226),(.836,.239,.21),(.842,.249,.21)]]
    _surface(g,OAK,outer,False,side<0)
    _surface(g,colour,inner,False,side>0)
    for e in (0,-1):
        # Both halves share end points. Close the ends with two wedges and a strip.
        pos,n,uv,faces = g.batch(OAK)
        for j in range(len(outer)-1):
            corners = [outer[j][e], outer[j+1][e], inner[j+1][e], inner[j][e]]
            if j==0:
                corners.pop()
            if j==len(outer)-2:
                corners.pop(2)
            if (e==0)==(side>0):
                corners.reverse()
            base = len(pos)
            pos.extend(corners)
            n.extend([unit(cross(sub(corners[1],corners[0]),sub(corners[2],corners[0])))]*len(corners))
            uv.extend((q[0],q[1]) for q in corners)
            faces.append((base,base+1,base+2))
            if len(corners)==4:
                faces.append((base,base+2,base+3))
        d = -.152 if e==0 else .152
        g.rod(STEEL,p(.182,.609,d),p(.202,.609,d),.009,8)
    g.tube(colour,curve(.828,.224,.207),.0035,6)


def _table(g,x,z,n,index):
    width, length = .90, 1.50 if n==4 else .90
    for dz in ((-.382,.382) if n==4 else (0.,)):
        _turn(g,INK,x,0,z+dz,[(0,.215),(.016,.217),(.028,.202),
                               (.038,.089),(.055,.058),(.676,.058),
                               (.687,.069),(.7,.161)],20)
        g.rod(STEEL,(x,.051,z+dz),(x,.062,z+dz),.0595,20)
        g.box(INK,(x,.702,z+dz),(.435,.023,.34),.006)
    _slab(g,OAK,x,z,.711,.742,width,length,.071,.006)
    finish = OAK if index in (0,3,5) else "DiningCream"
    _slab(g,finish,x,z,.741,TOP,width,length,.071,.004)
    # Small enamel table number, readable from both sides with no font atlas.
    g.box(INK,(x,TOP+.008,z-.093),(.084,.016,.099),.005)
    g.rod(STEEL,(x,TOP+.016,z-.093),(x,TOP+.167,z-.093),.006,9)
    g.box(GREEN,(x,TOP+.182,z-.093),(.014,.092,.113),.005)
    for s in (-1,1):
        def stroke(h,d,w,l):
            g.face(IVORY,(x+s*.0077,TOP+.182+h,z-.093-s*d),(0,0,-s*w),(0,l,0))
        for bar in ("bc","abged","abgcd","fgbc","afgcd","afgecd","abc")[index]:
            if bar in "agd":
                stroke({"a":.03,"g":0,"d":-.03}[bar],0,.036,.0065)
            else:
                stroke(.015 if bar in "fb" else -.015,
                       .016 if bar in "bc" else -.016,.0065,.025)
    g.box(STEEL,(x,TOP+.059,z+.048),(.099,.118,.145),.011)
    g.box(INK,(x,TOP+.118,z+.048),(.028,.004,.119),.001)
    for s in (-1,1):
        g.box(PAPER,(x+s*.005,TOP+.129,z+.048),(.004,.033,.098),.001)
        g.face(GREEN,(x+s*.05,TOP+.059,z+.048),(0,0,-s*.098),(0,.061,0))
        _mark(g,x+s*.051,TOP+.059,z+.048,s,.84)


def _mark(g,x,y,z,s,scale):
    def p(h,w):
        return x,y+h*scale,z-s*w*scale
    g.rod(RED,p(-.008,-.017),add(p(-.008,-.017),(s*.001,0,0)),.0065*scale,9)
    for w in (-.002,.012):
        g.face(RED,p(0,w),(0,0,-s*.008*scale),(0,.028*scale,s*.013*scale))


def _sandwich(g,x,y,z,rng):
    # A toasted cut edge, patty, melting square cheese, and tomato.
    _turn(g,BUN,x,y,z,[(0,.048),(.004,.056),(.014,.059),(.023,.059)],26)
    _turn(g,TOAST,x,y,z,[(.022,.06),(.027,.059)],26)
    _turn(g,BEEF,x,y,z,[(.026,.055),(.029,.061),(.042,.062),(.048,.057)],36,.0028)
    cheese = []
    for h in (.048,.051):
        row = []
        for i in range(32):
            a = tau*i/32
            r = min(.078,.056/max(abs(cos(a)),abs(sin(a))))
            row.append((x+r*cos(a), y+h-1.42*max(0,r-.059),z+r*sin(a)))
        cheese.append(row)
    cheese.append([(x+.051*cos(tau*i/32),y+.052,z+.051*sin(tau*i/32)) for i in range(32)])
    _surface(g,GOLD,cheese)
    _turn(g,RED,x-.002,y,z,[(.051,.045),(.052,.057),(.062,.057),(.063,.048)],24)
    greens = []
    for r,h in ((.05,.062),(.066,.061),(.068,.065),(.058,.071)):
        row = []
        for i in range(72):
            a = tau*i/72
            radius = r+.004*cos(9*a)+.002*cos(14*a)
            row.append((x+radius*cos(a), y+h+.005*sin(11*a)+.002*sin(17*a),z+radius*sin(a)))
        greens.append(row)
    _surface(g,LEAF,greens)
    _turn(g,PAPER,x,y,z,[(.066,.051),(.069,.06),(.072,.059)],28,.0015)
    _turn(g,BUN,x,y,z,[(.071,.058),(.075,.062),(.082,.062),(.094,.058),
                        (.104,.046),(.111,.029),(.114,.012),(.1145,.003)],32)
    # Toasted sesame seeds follow the curved bun.
    profile = ((.0,.1145),(.012,.114),(.029,.111),(.046,.104),(.058,.094))
    for k in range(31):
        a = k*2.39
        r = .052*sqrt((k+.5)/31)
        for (r0,h0),(r1,h1) in zip(profile,profile[1:]):
            if r<=r1:
                h = h0+(h1-h0)*(r-r0)/(r1-r0)
                break
        b = a+rng.random()*tau
        p = x+r*cos(a),y+h,z+r*sin(a)
        d = (.00182*cos(b),0,.00182*sin(b))
        g.rod(PAPER,sub(p,d),add(p,d),.00092,6)


def _chips(g,x,y,z,s,rng):
    rows = [_rim(x,z,y+h,w,d,r,3) for h,w,d,r in
            ((0,.041,.067,.012),(.006,.051,.079,.014),(.074,.062,.107,.017))]
    _surface(g,RED,rows,caps=True)
    for side in (-1,1):
        g.face(GREEN,(x+side*.029,y+.049,z),(0,0,-.055*side),(.0032*side,.043,0))
        _mark(g,x+side*.031,y+.052,z,side,.8)
    # Square-cut chips with uneven heights, a few tipped outside the carton.
    for j in range(4):
        for i in range(8):
            dx = .011*(j-1.5)
            dz = .011*(i-3.5)
            h = rng.uniform(.097,.154)
            mat = FRY if (i+j)%3 else GOLD
            g.rod(mat,(x+dx,y+.068,z+dz),(x+dx*1.52,y+h,z+dz*1.45),.0067,4)
    for i in range(3):
        g.rod(FRY,(x+s*.059,y+.007+i*.004,z-.017+.013*i),
              (x+s*(.071+.009*i),y+.007+i*.004,z+.072),.006,4)


def _soda(g,x,y,z,s,short=False):
    height = .111 if short else .145
    _turn(g,IVORY,x,y,z,[(0,.032),(.004,.035),(height,.046)],24)
    _turn(g,GREEN,x,y,z,[(.022,.0377),(height-.018,.0453)],24)
    for side in (-1,1):
        _mark(g,x+side*.0426,y+.50*height,z,side,1.)
    _turn(g,IVORY,x,y+height,z,[(0,.047),(.004,.049),(.009,.049),
                               (.011,.041),(.017,.039),(.018,.034)],24)
    if short:
        g.box(INK,(x+.031,y+height+.018,z),(.009,.0018,.015),.0007)
    else:
        g.rod(GREEN,(x,y+height+.018,z),(x,y+height+.02,z),.008,10)
        g.tube(IVORY,[(x,y+height+.018,z),(x-s*.01,y+height+.085,z),
                      (x-s*.013,y+height+.09,z),(x-s*.04,y+height+.111,z-.012)],.004,8)
        g.rod(RED,(x-s*.006,y+height+.058,z),(x-s*.007,y+height+.065,z),.0042,8)


def _check(g,x,y,z,rng):
    g.box(PAPER,(x,y+.0008,z),(.071,.0014,.157))
    def ink(dx,dz,w,d):
        g.face(INK,(x+dx,y+.0017,z+dz),(w,0,0),(0,0,-d))
    ink(0,-.066,.043,.005)
    for i in range(12):
        width = rng.uniform(.014,.037)
        line = -.053+.006*i
        ink(-.03+width*.5,line,width,.0012)
        ink(.02,line,.014,.0013)
    ink(0,.026,.057,.003)
    for j in range(21):
        ink(-.026+j*.0026,.054,rng.uniform(.0006,.002),.021)


def _meal(g,x,z,s,rng):
    _slab(g,INK,x,z,TOP,TOP+.011,.327,.456,.027,.003)
    _surface(g,INK,[_rim(x,z,TOP+h,w,d,.031,4) for h,w,d in
                    ((.003,.323,.451),(.02,.337,.465),(.023,.334,.462),
                     (.023,.327,.455),(.011,.313,.441))])
    _slab(g,PAPER,x,z,TOP+.011,TOP+.013,.302,.42,.015,.0005)
    y = TOP+.013
    _sandwich(g,x+s*.043,y,z-.076*s,rng)
    _chips(g,x+s*.040,y,z+.082*s,s,rng)
    _soda(g,x-s*.086,y,z+.121*s,s)
    _check(g,x-s*.09,y,z-.041*s,rng)
    for delta,mat in ((.063,RED),(-.035,GREEN)):
        center = x+s*delta,y+.003,z-.177*s
        g.box(mat,center,(.085,.005,.046),.002)
        g.face(PAPER,add(center,(0,.0029,0)),(.043,0,0),(0,0,-.012))


def dining(g):
    _palette(g)
    rng = Random(15883)
    for index,(x,z,n,_) in enumerate(TABLES):
        g.group("Table%02d" % (index+1))
        _table(g,x,z,n,index)
        for seat in _chairs(index):
            _seat(g,*seat)
        if index in (0,3,6):
            side = 1 if index==0 else -1
            _meal(g,x+side*.215,z+(.30 if index==3 else -.30),side,rng)
        if index in (1,5):
            _soda(g,x+.239,TOP,z+.18,1,short=True)
            _check(g,x+.274,TOP,z-.052,rng)
