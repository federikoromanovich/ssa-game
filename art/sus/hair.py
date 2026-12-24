"""Civilian cut. Tapered, vertex-shaded ribbons combed over a single scalp.
The hair part and guides live in an azimuthal chart centred on the crown.
"""
from math import acos, atan2, cos, exp, hypot, pi, sin, sqrt, tau
from random import Random
from head import world, profile, skull


def fade(t):
    t = min(1., max(0., t))
    return t*t*(3-2*t)


def unit(p):
    d = sqrt(sum(x*x for x in p)) or 1.
    return tuple(x/d for x in p)


def cross(a,b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def limit(a):
    # The hairline clears the temples and drops behind the pinna.
    ca = cos(a)
    bottom = 127 + 23*fade((1-ca)/.21) + 99*fade((.78-ca)/.62)
    bottom += 19*fade((.2-ca)/.16) + 126*fade((-.03-ca)/.8)
    bottom += 4*sin(5*a) + 3*sin(13*a+.5) + 1.5*sin(26*a-.5)
    return acos((231-bottom)/196)


def surface(u,v):
    a,b = atan2(u,v), hypot(u,v)
    b = max(.0001, b)
    f = b / limit(a)
    y = 35+196*(1-cos(b))
    px,py,pz = skull(a,y,profile(y))
    # Normal in the head's drawing frame (+Y down).
    n = unit((1.12*sin(a)*sin(b), -cos(b), .93*cos(a)*sin(b)))
    crown = exp(-.82*b*b)
    wave = exp(-((v-.64)/.63)**2 - (u/1.03)**2)
    part = exp(-((u-.086-.038*sin(v*4))/.15)**2 - ((v-.46)/.92)**4)
    d = 13+25*crown+26*wave-14*part+2.2*sin(8*u-5*v)+1.4*cos(11*v+3*u)
    d *= 1-fade((f-.72)/.28)
    d -= 5*fade((f-.93)/.07)
    return (px+n[0]*d,py+n[1]*d,pz+n[2]*d), n


def build(mesh):
    rng = Random(865)
    rand = rng.uniform
    vertices, faces, shades = [], [], []

    def add(p,shade,warm=1.):
        vertices.append(world(*p))
        shades.append(tuple(min(1.,max(.004,k*shade)) for k in (warm,1.,1./warm)))

    # No overlapping caps. The crown has a single welded pole.
    def scalp():
        n,m = 104,40
        pole,_ = surface(0,0)
        add(pole,.41)
        for j in range(1,m+1):
            t = j/m
            for i in range(n):
                a = tau*i/n
                b = t*limit(a)
                p,_ = surface(b*sin(a),b*cos(a))
                add(p,.37+.035*sin(a*22+5*t)*t+.06*cos(t*4))
                k = 1+(j-1)*n+i
                l = 1+(j-1)*n+(i+1)%n
                faces.append((0,k,l) if j==1 else (k-n,k,l,l-n))
    scalp()

    def ribbon(ctrl,width,loft,shade,steps,columns,phase,detail):
        # The outer edge lays back into the underlying mass. Variable width
        # and lift keep highlights following the flow of the part.
        path=[]
        warm=rand(.96,1.05)
        for i in range(steps+1):
            t=i/steps
            w=(1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3
            u,v=(sum(ctrl[j][axis]*w[j] for j in range(4)) for axis in (0,1))
            p,n=surface(u,v)
            h=sin(pi*t)**.73
            lift=loft*(h+.10*sin(3*pi*t+phase)*h)
            lift-=4*(1-fade(t/.19))
            lift+=detail*fade((t-.72)/.28)
            path.append((tuple(p[j]+n[j]*lift for j in range(3)),n))
        for i,(p,n) in enumerate(path):
            t=i/steps
            tangent=tuple(v-u for u,v in zip(path[max(0,i-1)][0],path[min(steps,i+1)][0]))
            side=unit(cross(tangent,n))
            radius=width*(.28+.86*sin(pi*t)**.65)*(1-.36*t)*(1-.91*fade((t-.72)/.28))
            depth=radius*(.37 if columns>1 else .09)
            sheen=.76+.24*sin(t*pi)+.09*sin(8*t+phase)
            for k in range(columns+1):
                u=2*k/columns-1
                roll=depth*(.35-1.42*u*u)
                pos=tuple(p[j]+radius*u*side[j]+roll*n[j] for j in range(3))
                value=shade*sheen*(1.-.41*u*u if columns>1 else 1.)
                add(pos,value,warm)
                if i and k:
                    vtx=len(vertices)-1
                    faces.append((vtx-columns-2,vtx-1,vtx,vtx-columns-1))

    for sign in (-1,1):
        for i in range(53):
            f=(i+.48)/53
            a=sign*(.10+f*3.09+rand(-.026,.026))
            front=fade((cos(a)+.21)/1.21)
            b=limit(a)
            u0=.054+.047*sin(4*f)+rand(-.056,.056)
            v0=.995-1.55*f+rand(-.06,.06)
            u3=b*sin(a)
            v3=b*cos(a)
            # Locks grow from a slightly offset part and sweep towards the ears.
            u1=u0+sign*(.25+.11*front)+rand(-.07,.07)
            v1=v0+.29*front-.17+rand(-.1,.07)
            u2=.68*u3+.32*u0+.25*sign+rand(-.11,.07)
            v2=.75*v3+.25*v0+.095*front+rand(-.06,.06)
            strength=rand(.81,1.21)
            width=rand(12,21)
            lift=rand(8,15)+front*9
            phase=rand(0,tau)
            for m in range(13):
                if m==0:
                    w,h,k,steps,cols,detail = width,lift,.47,15,6,-3.
                elif m<5:
                    w,h,k,steps,cols,detail = rand(2.4,6),lift+rand(1,5),rand(.44,.77),13,3,rand(-3,6)
                else:
                    w,h,k,steps,cols,detail = rand(.36,1.23),lift+rand(4,8),rand(.4,1.08),11,1,rand(-1,9)
                # Independent tips within each lock break up the outer edge.
                du=rand(-.057,.057) if m else 0
                dv=rand(-.052,.052) if m else 0
                extension=rand(-.045,.085) if m else -.025
                at=a+du
                bt=limit(at)+extension
                ctrl=((u0+du,v0+dv),(u1+du,v1+dv),(u2+du,v2+dv),(bt*sin(at),bt*cos(at)))
                ribbon(ctrl,w,h,k*strength,steps,cols,phase,detail)
    # Continue around the occiput. A few locks cross the central part.
    for j in range(46):
        ox=rand(-.31,.31)
        az=pi+ox*.55
        b=limit(az)+rand(-.04,.04)
        ctrl=((ox*.3,-.48),(ox-.05,-1.05),(ox+.14,-1.74),(b*sin(az),b*cos(az)))
        ribbon(ctrl,rand(1,10),rand(7,15),rand(.40,.70),16,3,rand(0,tau),-2)
    # Short, fine wisps at the temples and a loose wave on either side of
    # the part. Deliberately leave some forehead exposed between groups.
    for sign in (-1,1):
        for i in range(10):
            az=sign*(.09+.121*i+rand(-.05,.05))
            angle=limit(az)
            drop=rand(.066,.235) if i<6 else rand(.02,.102)
            phase=rand(0,tau)
            for j in range(7):
                a=az+rand(-.05,.05)
                b=angle+drop+rand(-.046,.043)
                ctrl=((.08+sin(a)*.56,.64+.15*cos(a)),
                      (sin(a)*.91+.13,1.08*cos(a)+.11),
                      (sin(a)*b+sign*.09,(b-.055)*cos(a)),
                      (b*sin(a),b*cos(a)))
                ribbon(ctrl, rand(2.4,4.6) if j==0 else rand(.42,1.47),
                       rand(13,20),rand(.36,.86),12,3 if j==0 else 1,phase,rand(6,14))
    mesh('Lock_Cut','#624436',vertices,faces,rough=.64,colors=shades)
