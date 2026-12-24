"""Mirrored arm anatomy. Loft sections in mm, world Y up and Z forward."""
from math import sin, cos, pi, sqrt, exp, copysign

SKIN = '#e2a182'
NAIL = '#edb09b'


def bell(v, w):
    return exp(-(v/w)**2)


def relax(side,x,y,z):
    """Local positive-X pattern to posed coordinates, shared with both sleeves."""
    def smooth(t):
        t=max(0,min(1,t))
        return t*t*(3-2*t)
    upper=smooth((1350-y)/240)
    fore=smooth((1150-y)/300)
    # Keep the elbows back, bringing the wrists toward the thighs. The
    # palms turn inwards progressively rather than hinging at the cuff.
    yaw=(.34+.055*side)*smooth((1160-y)/319)
    dx,dz=x-288,z-33
    x=288+dx*cos(yaw)-dz*sin(yaw)
    z=33+dx*sin(yaw)+dz*cos(yaw)
    x-=4+29*upper+(9-side)*fore
    z-=(14-3*side)*upper
    z+=(37-17*side)*fore
    return side*x,y+(3-side*3)*fore,z


def unit(v):
    scale = sqrt(sum(x*x for x in v))
    return tuple(x/scale for x in v)


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def interpolate(rows, steps):
    """Catmull-Rom with tangents adjusted for uneven vertical spacing."""
    out = []
    for i, (p, q) in enumerate(zip(rows, rows[1:])):
        r, s = rows[max(i-1,0)], rows[min(i+2,len(rows)-1)]
        h = q[0]-p[0]
        for j in range(steps):
            t = j/steps
            out.append(tuple(a+(b-a)*t*t*(3-2*t)+h*t*(1-t)*(
                (1-t)*(b-c)/(q[0]-r[0])-t*(d-a)/(s[0]-p[0]))
                for a,b,c,d in zip(p,q,r,s)))
    return out+[rows[-1]]


def build(mesh, army):
    skin, nails = ([],[],[]), ([],[],[])
    # Wrist bones blend into the flat of the hand. Rows descend towards the feet.
    rows = [
        (1375,225,-9,45,51), (1348,229,-10,49,55),
        (1312,235,-10,50,56), (1260,245,-9,49,58),
        (1220,253,-11,47,54), (1175,260,-15,41,46),
        (1152,264,-17,38,43), (1136,267,-16,38,42),
        (1112,270,-13,41,45), (1083,274,-8,42,46),
        (1052,278,-1,40,44), (1017,282,7,36,40),
        (977,285,15,30,35), (927,287,25,25,32),
        (898,288,30,23,31), (881,288,32,22,32),
        (869,288,33,21,31), (854,288,36,21,34),
        (830,289,41,21,42), (809,290,44,19,43),
        (792,291,45,17,43), (779,291,45,15,42),
        (770,290,45,12,39), (762,288,45,5,31),
        (759,288,45,2,23)]
    rows = interpolate(rows[14:] if army else rows, 4)

    def put(grid, side, count, rings, closed=True, cap=True):
        vertices, faces, shades = grid
        start = len(vertices)
        for j, ring in enumerate(rings):
            for i, (x,y,z,shade) in enumerate(ring):
                a = len(vertices)
                vertices.append(tuple(c*.001 for c in relax(side,x,y,z)))
                shades.append(shade)
                if j and (closed or i):
                    b = a-1 if i else a+count-1
                    face = (b-count,b,a,a-count)
                    faces.append(face if side>0 else face[::-1])
        if cap:
            for first in (True,False):
                k = start if first else start + (len(rings)-1)*count
                points = vertices[k:k+count]
                index = len(vertices)
                vertices.append(tuple(sum(axis)/count for axis in zip(*points)))
                shades.append(shades[k])
                for i in range(count):
                    face = (index,k+i,k+(i+1)%count)
                    faces.append(face if first==(side>0) else face[::-1])

    def arm_row(p):
        y,x,z,w,d = p
        ring=[]
        for i in range(32):
            a = 2*pi*i/32
            s, c = sin(a), cos(a)
            k = 1-.27*bell(y-783,60)
            dx = copysign(abs(s)**k,s)*w
            dz = copysign(abs(c)**k,c)*d
            ridge = max(0,s)**3
            # Extensor tendons, knuckles and the subtle point of the elbow.
            ripple = cos((z+dz-34)*pi/10)
            dx += ridge*((ripple*.6+.22)*bell(y-822,43)
                         +(1.6+ripple)*bell(y-781,9)
                         +1.45*bell(y-886,10)*bell(dz+16,13))
            dx -= max(0,-s)**2*bell(y-825,26)*3.1*bell(dz-16,16)
            dz -= max(0,-c)**4*4*bell(y-1141,19)
            dz += max(0,c)**3*(3*bell(y-1240,50)-2.5*bell(y-1156,12))
            warmth = bell(y-1143,29)+bell(y-781,18)+.35*bell(y-885,10)
            shade = (.92+.035*s+.026*c-.23*bell(y-764,10)
                     -.24*bell(y-(881 if army else 1327),27 if army else 38)
                     -.06*max(0,c)*bell(y-1156,7))
            color = (shade,shade*(1-.09*warmth),shade*(1-.07*warmth))
            ring.append((x+dx,y+min(0,dz)*.24*bell(y-776,20),z+dz,color))
        return ring

    for side in (-1,1):
        put(skin,side,32,[arm_row(p) for p in rows])

    def digit(points, thumb=False):
        # The local dorsal vector follows each joint, including the thumbnail.
        path = interpolate(points,3)
        rings=[]
        nail_rows=[]
        for j,(y,x,z,w,d) in enumerate(path):
            q, r = path[max(0,j-1)], path[min(len(path)-1,j+1)]
            axis = unit((r[1]-q[1],r[0]-q[0],r[2]-q[2]))
            back = (-.43,-.25,1.) if thumb else (1.,0.,.04)
            lateral = unit(cross(axis,back))
            dorsal = unit(cross(lateral,axis))
            tip = y-points[-1][0]
            m = (points[0][0]-y)/(points[0][0]-points[-1][0])
            knuckle = bell(m-.46,.055)+bell(m-.76,.045)

            def at(a, inset, color):
                u,v = sin(a)*(w+inset),cos(a)*(d+inset)
                return (*(pos+u*b+v*l for pos,b,l in zip((x,y,z),dorsal,lateral)),color)

            ring=[]
            for i in range(16):
                a = i*pi/8
                f=.89+.065*sin(a)-.21*bell(m,.20)-.09*knuckle*max(0,-sin(a))
                ring.append(at(a,0,(f,f*(.93-.055*knuckle),f*.95)))
            rings.append(ring)
            length = 13 if thumb else 11
            if 1.5<tip<length+1.5:
                t=(tip-1.5)/length
                spread = .77*max(.15,1-(2*t-1)**4)**.38
                nail_rows.append([at(pi/2+(i/4-1)*spread, .24+.24*sin(i*pi/8),
                                      (.96,.96,.96) if t>.14 else (1.,1.,1.))
                                  for i in range(9)])
        for side in (-1,1):
            put(skin,side,16,rings)
            put(nails,side,9,nail_rows,False,False)

    # Joint flexion increases towards the little finger.
    for i,(y,z,length,r,flex) in enumerate(((788,75,93,10.3,29),
                                            (788,54,100,10.5,37),
                                            (787,33,92,10.1,43),
                                            (791,13,77,9.0,45))):
        points=[]
        for t,bend,width in [(0,0,1.05),(.13,0,1.05),(.3,.057,.92),
                             (.44,.114,.96),(.49,.15,.96),(.61,.30,.83),
                             (.73,.46,.85),(.78,.535,.84),(.87,.715,.79),
                             (.92,.81,.76),(.965,.92,.61),(.99,.975,.35),(1,1,.12)]:
            points.append((y-length*t+5*bend*bend,291-flex*bend,z+(1.5-i)*2.1*t,
                           r*width,r*width*.98))
        digit(points)
    digit([(847,282,59,15,14),(832,278,67,16,15),(816,272,77,14,14),
           (800,266,86,12,12),(791,264,89,12,11),(780,262,91,11,10),
           (773,261,91,10,9),(768,260,90,9,8),(764,260,90,7,6),
           (762,260,89,4,4),(761,260,89,1,1)],True)
    for (v,f,c),name,albedo,roughness in ((skin,'ArmsAndHands',SKIN,.78),
                                         (nails,'Nails',NAIL,.45)):
        mesh('Body_'+name,albedo,v,f,rough=roughness,colors=c)
