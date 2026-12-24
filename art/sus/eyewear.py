"""Dark acetate frames. Dimensions in head design space, Y down, +Z forward."""
from math import cos, sin, tau, hypot, copysign
from head import world, tube, ease, smooth_rows, mix


def glass_z(x,y):
    # The inset bridge rests on the nose while the hinges wrap back.
    return 230-38*(x/180)**2-.098*(y-285)


# Centreline and half-width of the bevelled acetate. Wider at the endpiece,
# fine at the cheek. The shape follows the upper and lower rims separately.
RIM=[(21,281,6.6),(28,268,7.3),(52,261,7.1),(96,258,6.9),
     (141,258,7.4),(169,261,8.2),(173,271,8.1),(171,289,6.1),
     (165,331,4.6),(158,348,4.6),(143,358,4.2),(115,362,4.0),
     (80,362,4.2),(54,357,4.2),(39,347,4.9),(29,327,5.1),
     (22,301,6.0)]


def rim(mesh,side):
    path=[smooth_rows([RIM[-1],*RIM,*RIM[:2]],1+i/6) for i in range(len(RIM)*6)]
    path=[(x,y+9,w) for x,y,w in path]
    count,steps=len(path),16
    points=[]; faces=[]; uv=[]
    def rounded(v):
        return copysign(abs(v)**.56,v)
    for i,(x,y,w) in enumerate(path):
        a,b=path[i-1],path[(i+1)%count]
        dx,dy=b[0]-a[0],b[1]-a[1]
        l=hypot(dx,dy)
        for j in range(steps):
            angle=tau*j/steps
            t=w*rounded(cos(angle))
            px,py=x+t*dy/l,y-t*dx/l
            z=glass_z(px,py)+(5.1+.08*w)*rounded(sin(angle))
            points.append(world(side*px,py,z))
            uv.append(((px if side>0 else 195-px)/195,(py-246)/142))
            u=i*steps;v=((i+1)%count)*steps;k=(j+1)%steps
            f=(u+j,u+k,v+k,v+j)
            faces.append(f if side>0 else f[::-1])
    mesh('SpecsRim','#ffffff',points,faces,uv,rough=.235,texture='acetate')
    # A thin, very clear curved lens with a quiet blue coating. One surface
    # avoids doubled transparency. Do not cast opaque ambient shadows.
    verts=[world(96*side,319,glass_z(96,319)+4.8)]
    triangles=[]
    for row in range(1,10):
        t=row/9
        for i,(x,y,w) in enumerate(path):
            px=mix(96,x,t);py=mix(319,y,t)
            verts.append(world(side*px,py,glass_z(px,py)+4.8*(1-t*t)))
            j=1+(row-1)*count+i;k=1+(row-1)*count+(i+1)%count
            f=(0,k,j) if row==1 else (j-count,k-count,k,j)
            triangles.append(f if side>0 else f[::-1])
    mesh('SpecsLens','#98b7cf',verts,triangles,rough=.12)


def arm(mesh,s):
    # Flatten the temple above the ear; the short downturned tip fits
    # between pinna and skull. Pins sit on the outside of the endpiece.
    guides=[(165,275,197),(179,275,193),(182,276,186),(184,277,168),
            (185,279,120),(186,281,65),(186,284,25),(185,288,4),
            (184,297,-10),(182,311,-19),(180,328,-26),(179,342,-28)]
    centers=[smooth_rows(guides,i/5) for i in range(5*(len(guides)-1)+1)]
    tube(mesh,'SpecsArm','#2c2121',[(s*x,y,z) for x,y,z in centers],
         lambda t:3.3+1.6*ease((.32-t)/.16),
         lambda t:7.6-2.6*ease(t/.58)+1.4*ease((t-.72)/.18),12,.26)
    tube(mesh,'SpecsHinge','#604d3b',[(s*184.7,276,188),(s*185,277,183)],3.5,6.8,12,.31)
    for x in (167,172):
        z=glass_z(x,274)
        tube(mesh,'SpecsPin','#bba180',[(x*s,274,z+4.4),(x*s,274,z+6.6)],1.75,1.9,10,.31)
    tube(mesh,'SpecsPin','#bba180',[(s*186.5,277,179),(s*189.1,277,179)],1.85,1.85,10,.28)
    tube(mesh,'SpecsPad','#3d2c22',[(s*x,y,z) for x,y,z in
         [(21,297,226),(21,305,220),(20,313,214),(20,319,210),(21,323,208),(22,327,208)]],
         lambda t:4.5-2.8*ease((t-.75)/.25),lambda t:5.7-3.1*ease((t-.77)/.23),12,.31)


def build(mesh):
    for side in (-1,1):
        rim(mesh,side)
        arm(mesh,side)
    path=[(22*sin(i*tau/80),295-10*cos(i*tau/80),231-1.6*sin(i*tau/80)**2)
          for i in range(-20,21)]
    tube(mesh,'SpecsBridge','#2a1e1d',path,lambda t:5.7+1.8*abs(2*t-1)**2,5.8,16,.21)
