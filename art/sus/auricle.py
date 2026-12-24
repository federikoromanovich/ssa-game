"""One continuous pinna per side, in portrait units. L points to the back."""
from math import cos, sin, tau
from head import world, ease, gauss, mix

# Each section travels from the concha to the helix, over the curl and
# round the back of the ear. The lobe is softer, with no rolled rim.
section = [
    (0, 12, 18), (.49, 16, 21), (.72, 15, 20),
    (.78, 19, 19), (.834, 24, 18), (.893, 26, 16), (.949, 24, 14),
    (.99, 18, 11), (1, 13, 8), (.984, 8, 4), (.935, 5, 1),
    (.80, 3, -3), (.58, -2, -8), (.28, -10, -14), (0, -13, -17)
]

def curve(rows, t):
    for i, (a, b) in enumerate(zip(rows,rows[1:])):
        if t<=b[0]: break
    c,d=rows[max(0,i-1)],rows[min(i+2,len(rows)-1)]
    f=(t-a[0])/(b[0]-a[0])
    return mix(a[1],b[1],ease(f)) + (b[0]-a[0])*f*(1-f)*(
        (1-f)*(b[1]-c[1])/(b[0]-c[0])-f*(d[1]-a[1])/(d[0]-a[0]))

def anatomy(l,h):
    def G(x,y,w,b):
        return gauss(l,x,w)*gauss(h,y,b)
    # The upper and lower crura meet just behind the concha.
    arch=curve([(-58,-3),(-44,2),(-27,14),(-14,21),(4,23),(20,16),(35,2),(54,-1)], max(-58,min(h,54)))
    branch=gauss(h,-24-.24*l,8.4)*ease((l+20)/20)*ease((22-l)/13)
    fold=gauss(l,arch,9.7+2*gauss(h,-37,12))*ease((h+54)/16)*ease((40-h)/17)
    bowl=G(-2,6,20,20)
    meatus=G(-6,10,8,11)
    root=gauss(h,-14+.51*(l+20),8.2)*ease((l+41)/12)*ease((5-l)/17)
    tragus=G(-19,12,10,12)
    anti=G(0,30,10,9)
    notch=G(-12,27,8,6)
    d=6.7*fold + 3.2*branch + 6.5*root + 13*tragus + 8*anti
    d+=6*G(-24,-21,14,24)-4*bowl-3*meatus-4*notch
    return d

def build(mesh,side):
    count=96
    pts=[]; coords=[]; faces=[]
    # Uneven sampling concentrates loops around the cartilage.
    steps=[24,11,4,4,4,4,3,3,3,3,4,5,4,4]
    rings=[]
    for j,n in enumerate(steps):
        for i in range(n):
            t=i/n
            p,q,r,s=section[max(j-1,0)],section[j],section[j+1],section[min(j+2,len(section)-1)]
            rings.append((*[mix(b,c,ease(t))+.5*t*(1-t)*((1-t)*(c-a)-t*(d-b)) for a,b,c,d in zip(p,q,r,s)],j))
    rings.append((*section[-1],len(section)))
    rim=sum(steps[:8])
    for k,(radius,cartilage,flesh,j) in enumerate(rings):
        end=k==0 or k==len(rings)-1
        start=len(pts)
        for i in range(1 if end else count):
            a=tau*i/count
            u,v=radius*cos(a),radius*sin(a)
            h=67*v
            l=41*u*(1-.14*v-.13*v*v)+4*gauss(v,-.72,.38)-2*v
            l-=4*gauss(v,.52,.2)*ease(-u*3)
            l+=3.8*gauss(v,.18,.18)*ease(-u*2)
            l-=3.5*gauss(v,.1,.32)*ease(2*u)
            l-=4*ease((v-.38)/.62)
            flesh_weight=ease((v-.37)/.48)
            fold=anatomy(l,h)
            mask=ease((.87-radius)/.23) if j<8 else 0
            depth=mix(cartilage,flesh,flesh_weight)+fold*mask
            depth+=4*gauss(v,-.53,.54)+6*ease(-u*3)*gauss(v,.08,.54)
            # Round the inner cartilage below the projecting rim.
            depth-=4.6*gauss(v,-.42,.39)*gauss(u,.30,.48)*mask
            depth+=2.2*gauss(v,.13,.4)*gauss(u,-.24,.39)*mask
            # Pull the root into the mastoid while allowing a free rear rim.
            depth-=12*ease((-u-.57)/.42)*gauss(v,0,.75)
            depth+=6*ease((v-.43)/.48)-7*ease((v-.79)/.2)
            depth-=6*ease((v-.46)/.4)*ease((-u+.31)/.75)
            depth-=4*ease((-u-.50)/.25)*ease((v+.48)/.46)
            x=169+.416*l+.909*depth-1.5*v
            z=3-.909*l+.416*depth+8*v
            pts.append(world(side*x,358+h+(1.3 if side==1 else 0),z))
            # Separate the front and back at the outermost ring. The extra
            # radial term allocates space to the rolled edge of the helix.
            rear=k>rim
            span=(len(rings)-1-k)/(len(rings)-1-rim) if rear else k/rim
            width=.81*radius+.19*span
            centre=(512 if side<0 else 2560)+(1024 if rear else 0)
            coords.append(((centre+350*width*cos(a))/4096,(3584+470*width*sin(a))/4096))
        if k:
            for i in range(count):
                p=(i+1)%count
                if k==1: f=(0,start+p,start+i)
                elif end:f=(prev+i,prev+p,start)
                else:f=(prev+i,prev+p,start+p,start+i)
                faces.append(f if side>0 else f[::-1])
        prev=start
    # Relax the pinna along each contour, with a much smaller amount of
    # radial relaxation to preserve the rolled free edge and the lobe.
    for _ in range(5):
        old=pts.copy()
        for k in range(1,len(rings)-1):
            start=1+(k-1)*count
            for i in range(count):
                p=start+i
                a,b=old[start+(i-1)%count],old[start+(i+1)%count]
                c=old[p-count] if k>1 else old[0]
                d=old[p+count] if k<len(rings)-2 else old[-1]
                pts[p]=tuple(.40*t+.19*(j+l)+.11*(m+n) for t,j,l,m,n in zip(old[p],a,b,c,d))
    # Keep one geometric edge and identical normals at the UV split.
    seam=1+(rim-1)*count
    boundary=seam+count
    start=len(pts)
    pts.extend(pts[seam:boundary])
    coords.extend((u+.25,v) for u,v in coords[seam:boundary])
    faces=[tuple(start+i-seam if seam<=i<boundary else i for i in f)
           if max(f)>=boundary else f for f in faces]
    mesh('Ear_L' if side<0 else 'Ear_R','#ffffff',pts,faces,coords,.78,texture='skin')
