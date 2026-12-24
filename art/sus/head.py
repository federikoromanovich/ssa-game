"""Profile loft in the portrait's design coordinates. Y in the portrait points down."""
from math import sin,cos,pi,sqrt,exp,tau
from pathlib import Path
import subprocess, json

U=.236/559
def world(x,y,z):
    return x*U,1.84-(y-35)*U,z*U-.012
def sat(x):return min(1.,max(0.,x))
def ease(x):
    x=sat(x)
    return x*x*(3-2*x)
def gauss(x,c,w):return exp(-((x-c)/w)**2)
def mix(a,b,u):return a+(b-a)*u

# Height, half width, front depth, side depth, rear depth.
sections=[
(35,0.2,-20,-20,-21),(40,47,38,-20,-76),(55,91,92,-20,-119),
(80,125,133,-18,-158),(110,149,162,-16,-186),(150,170,184,-12,-207),
(197,183,199,-9,-222),(236,185,208,-6,-230),(266,183,208,-3,-231),
(303,179,197,1,-228),(330,178,202,5,-222),(360,175,207,10,-212),
(404,169,211,17,-191),(446,162,220,25,-155),(471,155,221,35,-111),
(491,145,219,47,-63),(515,126,217,68,-19),(548,92,226,113,53),
(574,59,223,151,108),(588,32,211,178,145),(594,.35,191,190,189)]
def profile(y):
    # monotone cubic interpolation, no steps at the cheek or temple
    for i,(l,r) in enumerate(zip(sections,sections[1:])):
        if y<=r[0]:break
    a,b=sections[max(0,i-1)],sections[min(i+2,len(sections)-1)]
    h=r[0]-l[0]
    t=sat((y-l[0])/h)
    return [mix(l[k],r[k],ease(t))+h*t*(1-t)*(
        (1-t)*(r[k]-a[k])/(r[0]-a[0])-t*(b[k]-l[k])/(b[0]-l[0])) for k in range(1,5)]

def relief(x,y):
    x=abs(x)
    G=lambda u,v,w,h:gauss(x,u,w)*gauss(y,v,h)
    # Frontal eminence, orbit, nose root. The lateral orbital rim is
    # much flatter than the rear skull, especially under the brow.
    z=10*G(81,263,58,22)-18*G(79,302,53,31)+4*G(0,272,23,21)
    z+=9*G(108,278,53,79)+7*G(118,352,51,49)
    z+=4*G(74,362,59,46)+2*G(128,434,33,49)-3*G(145,304,22,28)
    h=gauss(x,83,37)
    arch=(x-83)**2/133
    upper=294+arch-.044*(x-80)
    lower=315-arch*.71-.036*(x-80)
    z+=16*G(84,304,37,18)+h*(4*gauss(y,upper-1,4)-3*gauss(y,upper-6,3)
                     +2.6*gauss(y,lower+1,4.3)-1.9*gauss(y,lower+9,6.1))
    z-=3*G(41,310,9,13)+3*G(125,307,12,10)
    # Dorsum, alae, columella and the crease where each ala meets the cheek.
    z+=31*G(0,352,24,66)+32*G(0,390,31,28)+4*G(0,397,24,16)
    z+=21*G(34,400,15,17)-5*G(50,409,6,15)
    z+=10*G(0,414,11,10)-11*G(25,411,11,6)-5*G(28,420,17,5)
    z+=3*G(11,443,7,18)-3*G(0,443,7,17)
    # The upper lip rolls out along the cupid's bow and turns sharply
    # back at the contact line. Lower lip transitions into the chin pad.
    z+=9*G(14,473,29,10)+3*G(0,461,35,13)+10*G(0,493,42,11)
    z-=5*gauss(x,49,100)*gauss(y,483-.00095*x*x,3.8)*ease((65-x)/24)
    z-=6*G(61,479,13,9)+4*G(0,517,42,13)
    z+=4*G(0,553,51,24)-3*G(60,519,27,24)
    z-=2.2*gauss(x,51+.36*(y-414),11)*gauss(y,441,30)
    return z

def skull(a,y,pr):
    r,f,m,b=pr
    c=cos(a)
    x=r*sin(a)
    z=m+((f-m)*c**.82 if c>=0 else (m-b)*c)
    z+=relief(x,y)*ease(c*2)
    sy=y-ease((y-370)/157)*ease((.35-c)/1.35)*54*ease((594-y)/83)
    x*=1+.04*gauss(y,512,66)
    z+=9*gauss(y,471,42)*ease(c)-4*gauss(y,566,19)*ease(c)+6*gauss(y,527,19)*ease(c)
    return (x,sy,z)

def tube(mesh,name,color,path,rx,ry=None,n=9,rough=.64):
    # Parallel frame for closed rims, temples and hair clumps.
    def unit(v):
        d=sqrt(sum(k*k for k in v)) or 1
        return [k/d for k in v]
    def cross(a,b):
        return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
    out=[];faces=[]
    aux=(0,0,1) if name.startswith('SpecsRim') else (0,1,0)
    for j,p in enumerate(path):
        d=unit([m-l for m,l in zip(path[min(j+1,len(path)-1)],path[max(0,j-1)])])
        u=unit(cross(aux,d))
        aux=unit(cross(d,u))
        k=j/(len(path)-1)
        w=rx(k) if callable(rx) else rx
        h=w if ry is None else ry(k) if callable(ry) else ry
        for i in range(n):
            a=tau*i/n
            out.append(world(*[p[t]+w*cos(a)*u[t]+h*sin(a)*aux[t] for t in range(3)]))
            if j:
                b=j*n+i;c=j*n+(i+1)%n
                faces.append((b-n,b,c,c-n))
    if name.startswith('Specs'):
        faces.append(tuple(range(n)))
        faces.append(tuple(range(len(out)-1,len(out)-n-1,-1)))
    mesh(name,color,out,faces,rough=rough)
# One loop per cross-section. First the skull then the jaw and throat.
# Each profile gives width, front, lateral and occipital depths and three
# independent downward coordinates so the chin can turn back under the jaw.
jaw=[
 (169,211,17,-191,404,404,394),
 (161,220,23,-161,446,437,421),
 (155,224,29,-145,478,461,443),
 (149,222,30,-139,509,479,461),
 (141,225,26,-138,538,492,479),
 (132,225,18,-139,559,505,499),
 (124,216,10,-141,578,520,519),
 (118,198,4,-143,589,537,538),
 (115,173,-1,-145,594,555,555),
 (112,150,-5,-147,600,571,569),
 (114,133,-6,-148,612,590,582),
 (119,127,-6,-150,631,613,602),
 (126,121,-6,-153,659,634,617),
 (135,128,-7,-159,686,652,632),
 (153,136,-6,-166,711,674,652),
 (182,148,-5,-174,741,708,680),
 (205,158,-4,-181,778,741,703),
 (218,161,-4,-185,795,762,720)]
def smooth_rows(rows,t):
    j=min(int(t),len(rows)-2)
    f=t-j
    a,b,c,d=rows[max(0,j-1)],rows[j],rows[j+1],rows[min(j+2,len(rows)-1)]
    return [mix(x,y,ease(f))+.5*f*(1-f)*((1-f)*(y-p)-f*(q-x)) for p,x,y,q in zip(a,b,c,d)]

def loops():
    # Keep extra samples around the eyelids and lips.
    rows=[]
    for j in range(129):
        v=j/128
        y=35+369*(.55*v+.45*v*v) if j>=12 else 35+369*(.55*(12/128)+.45*(12/128)**2)*(j/12)**2
        w,f,s,b=profile(y)
        if y<66:
            h=sqrt(max(0,(y-35)/31))
            w,f,s,b=map(lambda k:mix(k[0],k[1],ease(h)),zip((109*h,119*h-20,-20,-20-129*h),(w,f,s,b)))
        rows.append((w,f,s,b,y,y,y-10*ease((y-335)/69)))
    # Extra cross sections for the eyelid rims, nostrils and vermilion.
    coarse=rows
    rows=[]
    for prev,row in zip(coarse,coarse[1:]):
        rows.append(prev)
        if 277 < row[4] < 335 or row[4]>376:
            for t in (1/3,2/3):
                y=mix(prev[4],row[4],t)
                rows.append((*profile(y),y,y,y-10*ease((y-335)/69)))
    rows.append(coarse[-1])
    for j in range(len(jaw)-1):
        steps=[20,14,18,11][j] if j<4 else 6
        for i in range(1,steps+1):
            rows.append(smooth_rows(jaw,j+i/steps))
    return rows

def points(a,section):
    r,f,m,b,front,side,back=section
    c=cos(a)
    x=r*sin(a)
    z=m+((f-m)*(c**.88) if c>=0 else (m-b)*c)
    # Round off the jaw and keep the eye-to-mouth region in projection.
    y=side+((front-side)*c**2 if c>=0 else (back-side)*c*c)
    if front>404:
        # Extend the angle of the mandible behind the chin, then tuck
        # the soft tissue beneath it. The neck has its own turning plane.
        y+=20*gauss(front,561,50)*sin(a)**2*max(c,0)
        x*=1+.015*gauss(front,541,40)*gauss(abs(a),1.15,.42)
        x*=1-.012*gauss(front,583,26)*gauss(abs(a),1.14,.42)
        z-=6*gauss(front,542,49)*gauss(abs(a),.68,.37)
    z+=relief(x,y)*ease(c*1.65)*ease((610-front)/36)
    z+=6*gauss(y,469,46)*ease(c)*ease((600-front)/30)
    # Neck muscles and soft hollow at the base of the throat.
    w=ease((front-578)/45)
    z+=w*(gauss(abs(a),.25+.006*(751-front),.15)*6+gauss(x,0,26)*gauss(front,652,24)*4-8*gauss(x,0,33)*gauss(front,733,20))
    # Tuck the lower trapezius inside the round and stand collars.
    z+=22*ease((front-619)/93)*ease(-c*1.1)
    x*=1-.087*ease((front-638)/95)
    x*=1+w*.043*gauss(abs(a),1.49-.0047*(front-527),.23)*gauss(front,612,87)
    # The masseter ends in front of the sternocleidomastoid.
    x*=1-.026*gauss(abs(a),1.59,.18)*gauss(front,526,51)
    x*=1+.017*gauss(abs(a),1.36,.22)*gauss(front,495,44)
    # Seat the concha in the temporal bone, leaving the canal visible.
    x*=1-.067*gauss(z,14,25)*gauss(y,366,32)*gauss(abs(a),1.54,.36)
    return (x,y,z)

def make_head(mesh):
    rows=loops()
    n=274
    v=[];tc=[];faces=[];grid=[]
    for j,row in enumerate(rows):
        line=[]
        for i in range(n+1):
            u=i/n
            a=(u-.5)*tau
            a-=.52*sin(a)
            p=points(a,row)
            line.append((*p,a))
            v.append(world(*p))
            tc.append((u,.75*j/(len(rows)-1)))
            if i*j:
                k=len(v)-1
                faces.append((k-n-2,k-1,k,k-n-1) if j>1 else (k-n-2,k-1,k))
        grid.append(line)
    # Skin texture is baked per surface point. The crown uses one shared normal.
    HERE=Path(__file__).parent
    if not getattr(make_head,'baked',False):
        subprocess.run(['node',str(HERE/'materials'/'bake.cjs')],input=json.dumps(grid),text=True,check=True)
        make_head.baked=True
    mesh('Face','#ffffff',v,faces,tc,.78,texture='skin')
def chin_hairs(mesh):
    # Seven sparse, tapered fibres anchored just inside the skin.
    # Offsets follow the surface under the chin, in 0.422 mm units.
    hairs=[(-.22,5.77,-3,14),(-.145,5.91,-2,15),(-.104,5.60,1,14.4),
           (-.024,5.85,-1,15.2),(.039,5.57,3,14.1),(.142,5.65,-.6,15.5),(.196,5.98,2,14.7)]
    for i,(angle,row,dx,mm) in enumerate(hairs):
        x,y,z=points(angle,smooth_rows(jaw,row))
        length=mm*.001/U
        path=[]
        for j in range(11):
            t=j/10
            path.append((x+t*dx+sin(t*pi)*cos(3*i)*1.3,
                         y-1+length*t,
                         z-1.6+t*(6+(i%3))+2*sin(pi*t)))
        tube(mesh,'ChinHair','#493129',path,lambda t:(.39+.04*(i%3))*(1-.89*t**1.55),n=6,rough=.76)

def build(mesh,army):
    make_head(mesh)
    import auricle
    for s in [-1,1]:
        auricle.build(mesh,s)
    chin_hairs(mesh)
    if not army:
        import hair
        hair.build(mesh)
    import eyewear
    eyewear.build(mesh)
