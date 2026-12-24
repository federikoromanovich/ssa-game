"""Slavon 1.2 portrait loft, measured in the reference image's local frame."""
from math import sin, cos, tau, asin, sqrt
from random import Random
from pathlib import Path
import tempfile
import json
import subprocess
import os

import auricle
from head import gauss, ease, world, mix, smooth_rows

HERE = Path(__file__).resolve().parent

# Width / depth of forehead, midface, chin and nape are controlled
# independently. Last 3 columns trace the section heights from front to back.
LOFT = [
    (0,-20,-20,-20,35,35,35),
    (48,36,-20,-77,40,40,40),
    (90,90,-19,-124,55,55,55),
    (125,130,-18,-163,80,80,80),
    (150,160,-16,-193,111,111,110),
    (169,183,-13,-216,151,151,150),
    (178,199,-11,-230,195,195,194),
    (179,203,-9,-236,230,230,228),
    (178,200,-7,-238,261,261,259),
    (177,195,-5,-236,293,293,291),
    (177,198,-1,-230,325,325,322),
    (176,204,5,-219,361,361,353),
    (173,210,11,-200,404,398,381),
    (169,217,14,-179,435,423,400),
    (164,221,15,-161,464,445,417),
    (158,220,15,-151,488,463,432),
    (151,217,13,-146,514,478,447),
    (144,218,10,-144,540,491,461),
    (137,219,6,-143,563,501,477),
    (131,214,3,-143,580,511,494),
    (127,200,0,-143,591,522,512),
    (126,177,-3,-144,595,535,529),
    (127,151,-5,-146,597,550,544),
    (129,130,-6,-148,603,567,559),
    (132,116,-7,-151,615,585,573),
    (135,111,-8,-154,636,606,588),
    (140,114,-8,-157,659,629,607),
    (146,124,-7,-161,686,652,628),
    (155,136,-6,-167,711,674,652),
    (182,148,-5,-174,741,708,680),
    (205,158,-4,-181,778,741,703),
    (218,161,-4,-185,795,762,720),
]


def sections():
    out=[LOFT[0]]
    for j in range(len(LOFT)-1):
        height=LOFT[j+1][4]
        spacing=(4 if height<210 else 2.45 if height<270 else
                 1.18 if height<350 else 1.8 if height<380 else
                 1.20 if height<510 else 2.65 if height<590 else 4)
        steps=max(5,round((height-LOFT[j][4])/spacing))
        for i in range(1,steps+1):
            t=i/steps
            out.append(smooth_rows(LOFT,j+(t*t if j==0 else t)))
    return out


def relief(x,y,z):
    # The frontal reference has a small asymmetric fold above the eyelids.
    a=abs(x)
    s=1 if x>0 else -1
    def g(h,w,u,d):
        return gauss(y,h,w)*gauss(a,u,d)
    z+=3.8*g(243,27,78,56)+5*g(275,28,0,24)-9.8*g(290,35,72,48)
    # A quiet, continuous cheek plane with no hollow below the zygoma.
    z+=6*g(285,67,117,43)+5*g(347,62,98,57)-2.4*g(287,27,145,27)
    z+=4.5*g(362,59,61,51)+9.5*g(420,85,110,56)
    # Continuous convex eye surface between two individually modelled lid margins.
    u=(a-78)/38
    top=282+.6*s+15.3*u*u+.6*u
    low=305+1.3*s-7.5*u*u+.9*u
    margin=min(y-top,low-y)
    globe=182.5-.349*(a-78)-.0089*(a-78)**2-.009*(y-294)**2
    z=mix(z,globe,.76*ease((margin+22)/22)*ease((1.12-abs(u))/.59))
    lid=ease((1.08-abs(u))/.39)
    z+=lid*(2.5*gauss(y,top-.5,3.8)-1.6*gauss(y,top-10,3.6)
            +1.4*gauss(y,low+1.6,4.0)-.7*gauss(y,low+8,6.1))
    z-=1.9*g(301,9,40,7)
    # Straight bridge with a soft bulb, individual alae and recessed nostrils.
    z+=33*g(341,68,0,25)+26*g(381,32,0,30)+6.5*g(382,20,0,21)
    z+=20*g(393,22,29,17)-2.1*g(399,14,44,8)
    z+=10*g(406,13,0,11)-5.5*g(397,6.2,24,10)-3*g(412,6,26,13)
    z+=2.6*g(433,18,10,7)-2.7*g(437,16,0,7)
    z-=1.8*gauss(a,44+.39*(y-405),9)*gauss(y,431,31)
    # Low cupid's bow, contact at y=468. The corners turn into the cheeks.
    line=468-.00042*a*a+.9*gauss(a,12,8)
    z+=7.6*g(460,11,12,35)+3.3*g(451,24,0,46)+8.7*g(480,13,0,41)
    z-=4.3*gauss(y,line,3.4)*ease((70-a)/20)+5.5*g(467,14,62,11)
    z-=2.3*g(505,16,0,42)
    z+=2.4*g(546,35,0,52)+2*g(504,43,66,34)
    return z


def surface(angle,row):
    r,f,m,b,front,side,back=row
    c=cos(angle)
    x=r*sin(angle)
    y=side+((front-side)*c*c if c>=0 else (back-side)*c*c)
    # Vary the cheek cross-section through the lower face. A continuous
    # derivative at the temple avoids a bright crease during head turns.
    # Interpolate the tangent from both sides of the skull at the temple.
    d=(f-m) if c>=0 else (m-b)
    bulge=.17+.053*gauss(front,409,99)
    slope=(f-m)*(1+bulge)
    z=m+d*c+((slope-d)*c*(1-c*c) if c>=0 else (slope-d)*c*gauss(c,0,.32))
    # A continuous rounded jaw sweeps from the chin to just below the ear.
    jaw=gauss(front,568,48)*ease((z-76)/72)
    x*=1-.063*jaw*gauss(abs(angle),.84,.49)
    y-=6.9*gauss(front,585,32)*gauss(abs(angle),.63,.37)*ease((z-88)/59)
    z+=2.4*gauss(front,530,48)*gauss(abs(angle),.75,.39)
    weight=ease(c*1.6)*ease((615-front)/44)
    if weight:
        z=mix(z,relief(x,y,z),weight)
    # Sit both ears into the temporal bones. Maintain the shirt's neck socket.
    x*=1-.058*gauss(z,5,32)*gauss(y,363,47)*gauss(abs(angle),1.54,.37)
    x*=1-.085*ease((front-640)/93)
    # Smooth the nape in physical space. The head and neck gradually
    # change scale at the collar, so offset the rear outline before sizing.
    if c<0:
        q=ease((y-395)/144)
        neckline=54.6-2.4*gauss(y,570,82)+1.1*ease((y-610)/74)-2.4*ease((y-665)/40)
        neck_scale=mix(.739,.874,ease((1.84-(y-35)*.236/559-1.563)/.059))
        back_target=(.012-neckline*.001/neck_scale)*559/.236
        z+=q*(back_target-b)*c*c
    # Join the jaw to the neck on a single curve, including in profile.
    x*=1-.036*gauss(y,580,59)*gauss(front,612,62)
    z-=8.3*gauss(front,563,53)*ease(c*1.5)
    y+=9.7*gauss(front,592,77)*ease((c+.1)/1.01)
    y+=2.9*gauss(front,470,40)*ease((c+.1)/1.01)
    z+=ease((front-590)/53)*(3*gauss(abs(angle),.24+.006*(751-front),.19)
          *gauss(front,654,63)-6*gauss(x,0,36)*gauss(front,738,20))
    return x,y,z


def detail(mesh,rows):
    # Anchor the follicles in the exact lid surface, with different
    # curvature and lengths across the lash line.
    rng=Random(625011)
    rand=rng.uniform
    def depth(x,y):
        j=next(i for i,row in enumerate(rows) if row[4]>=y)
        p,q=rows[j-1],rows[j]
        t=(y-p[4])/(q[4]-p[4])
        sec=[mix(a,b,t) for a,b in zip(p,q)]
        return surface(asin(x/sec[0]),sec)[2]
    for eyebrow in (False,True):
        vertices=[];faces=[]
        for side in (-1,1):
            count=156 if eyebrow else 71
            for j in range(count):
                t=(j+rand(.1,.94))/count
                if eyebrow:
                    a=36+82*t
                    y=249+6*(2*t-1)**2+rand(-6.3,6.3)
                    length=rand(7,15)
                    dx=length*(.55+.45*t)
                    dy=length*(t-.74)+rand(-2,1.8)
                    radius=rand(.14,.37)
                else:
                    a=49+66*t
                    u=(a-78)/38
                    y=282+.6*side+15.3*u*u+.6*u+rand(-1,.8)
                    length=rand(3.6,10.2)*(.53+.52*sin(2.48*t))
                    dx=length*(.75*t+rand(-.22,.19))
                    dy=length*rand(.10,.43)
                    radius=rand(.14,.34)
                z=depth(side*a,y)
                for k in range(5):
                    f=k/4
                    x=side*(a+dx*f)
                    h=y+dy*f-length*f**2*(.25 if eyebrow else .72)
                    d=(depth(x,h)+.25+.43*sin(f*3.1) if eyebrow else z-.47+length*f)
                    w=radius*(1-f*.94)
                    for m in (-1,1):
                        vertices.append(world(x-m*w*(dy/length-.5*f if eyebrow else .24),h+m*w*(dx/length if eyebrow else .12),d))
                    if k:
                        n=len(vertices)
                        faces.append((n-4,n-3,n-1,n-2))
        mesh('Brows' if eyebrow else 'Lashes','#65412e' if eyebrow else '#432921',
             vertices,faces,rough=.8)


def build(mesh, rebake=False):
    rows=sections()
    v=[];tc=[];faces=[];grid=[]
    count=320
    # Allocate V by length on the skin, not by the number of loops in
    # each region. Concentrate texels on lids, nose and lips.
    length=[0.]
    for p,q in zip(rows,rows[1:]):
        ds=sqrt((p[1]-q[1])**2+(p[4]-q[4])**2)
        dt=sqrt((p[0]-q[0])**2+(p[5]-q[5])**2)
        length.append(length[-1]+(.74*ds+.26*dt)*(.57+.57*ease((q[4]-145)/103)*ease((650-q[4])/136)))
    lengths=[w/length[-1] for w in length]
    for j,row in enumerate(rows):
        line=[]
        for i in range(count+1):
            u=i/count
            a=(u-.5)*tau
            a-=.595*sin(a)
            p=surface(a,row)
            line.append((*p,a))
            v.append(world(*p))
            tc.append((u,.75*lengths[j]))
            if i*j:
                k=len(v)-1
                faces.append((k-count-2,k-1,k,k-count-1) if j>1 else (0,k-1,k))
        grid.append(line)
    # One shared crown vertex. Close the neck in the shirt so no sightline
    # through the garment or scalp can expose a hole.
    v=v[:1]+v[count+1:]
    tc=[(.5,0.)]+tc[count+1:]
    faces=[tuple(i-count if i else 0 for i in f) for f in faces]
    last=len(v)-1-count
    center=len(v)
    v.append(world(0,796,0))
    tc.append((.5,.75))
    faces.extend((center,i+1,i) for i in range(last,last+count))
    mat=HERE/'materials'
    if rebake or not all((mat/(n+'.png')).exists() for n in ('skin','skin_normal','skin_roughness')):
        refs=Path(os.environ.get('SLAVON_PHOTOS',Path.home()/'Desktop'))
        with tempfile.TemporaryDirectory() as tmp:
            decoder=str(Path(tmp)/'sampler')
            subprocess.run(['c++','-std=c++17','-O2',str(mat/'texels.cpp'),'-framework','CoreGraphics',
                            '-framework','CoreFoundation','-framework','ImageIO','-o',decoder],check=True)
            subprocess.run(['node',str(mat/'skin.cjs'),decoder,str(refs/'IMG_6250.jpeg'),str(refs/'IMG_6254 2.jpeg')],
                           input=json.dumps([lengths,grid]),text=True,check=True)
    mesh('Face','#ffffff',v,faces,tc,.78,texture='skin')
    detail(mesh,rows)
    def seated(name,color,points,*args,**kwargs):
        # Recess the tragus and round the lobe into the jaw below the helix.
        from head import U
        result=[]
        for x,y,z in points:
            h=(1.84-y)/U+35
            lateral=(z+.012)/U
            lobe=ease((h-381)/43)
            root=ease((lateral+2)/44)
            # Keep the entire soft edge of the lobe outside the cheek. The
            # tragus sits deeper, with an attachment in front of the fold.
            dx=1.4-5.8*root**2+3.1*lobe
            x+=U*dx*(1 if x>0 else -1)
            y-=U*(6.3+2.6*lobe-1.5*lobe*((lateral-15)/20)**2)
            z+=U*(-1+(lateral-12)*.17*lobe)
            result.append((x,y,z))
        mesh(name,color,result,*args,**kwargs)
    for s in (-1,1):
        auricle.build(seated,s)
