"""Small steel watch from the fourth photo, fitted to the left wrist."""
from math import cos, sin, tau
import hands
import lower


def build(mesh):
    def point(depth, y, z):
        x0=288-.043*y
        q=hands.relax(1,x0+depth,910+y,z+28-.18*y)
        return lower.stance(*(v*.001 for v in q))

    # Polished edges, satin centre links, unbranded charcoal dial.
    bright=('#e2e4e6',.23,.57)
    satin=('#a4a9b0',.38,.48)
    dark=('#2a3238',.36,.16)
    light=('#fdf4d7',.32,.08)
    def turn(style, rings, position, steps=48):
        points=[];faces=[]
        for j,r in enumerate(rings):
            for i in range(steps):
                points.append(point(*position(r,tau*i/steps)))
                if j:
                    k=len(points)-1
                    h=k+1 if i+1<steps else k+1-steps
                    faces.append((k-steps,h-steps,h,k))
        mesh('Watch',style[0],points,faces,rough=style[1],metal=style[2])

    def plate(style,rings):
        turn(style,rings,lambda r,a:(r[0],r[1]*cos(a)*.87,r[1]*sin(a)),72)

    def bar(style,fn):
        # A rounded bevel makes adjacent links catch the light separately.
        edge=[(-1,-.82),(-.83,-1),(.83,-1),(1,-.82),(1,.82),(.83,1),(-.83,1),(-1,.82)]
        pts=[];faces=[]
        for j,(d,k) in enumerate([(-1,.84),(-.62,1),(.64,1),(1,.87)]):
            for i,(u,v) in enumerate(edge):
                pts.append(point(*fn(d,u*k,v*k)))
                if j:
                    a=j*8+i; b=j*8+(i+1)%8
                    faces.append((a-8,b-8,b,a))
        faces.extend([tuple(range(7,-1,-1)),tuple(range(24,32))])
        mesh('Watch',style[0],pts,faces,rough=style[1],metal=style[2])

    segments=19
    arc=(tau-1.11)/segments
    for i in range(segments):
        for lane in (-1,0,1):
            def link(d,u,v):
                a=.555+arc*(i+.5+.498*v)
                return ((26.7+1.85*d)*cos(a),7.2*lane+(3.05 if lane else 4.18)*u,
                        (34.55+1.85*d)*sin(a))
            bar(bright if lane==0 else satin,link)
    for sign in (-1,1):
        for lug in (-1,1):
            bar(satin,lambda d,u,v:(24.8-2.65*v+2.35*d,lug*11+1.97*u,sign*(18.1+6*v)))
    plate(satin,[(22,.05),(22,18),(23,20.8),(25,21.8),(30,21.8),(31,20.8),(31,17)])
    plate(bright,[(29,21.8),(31,22.4),(32.4,21.7),(33,20.5),(33,18.55),(32,17.8)])
    plate(dark,[(32.1,18),(32.25,.04)])
    for i in range(60):
        a=tau*i/60
        major=i%5==0
        length=1.6 if major else .55
        width=.65 if major else .18
        bar(light if major else satin,lambda d,u,v:(32.52+.22*d,
             .87*((17-length+length*u)*cos(a)-width*v*sin(a)),
             (17-length+length*u)*sin(a)+width*v*cos(a)))
    for a,l,w,h in [(-.98,9,.92,32.95),(1,13,.67,33.36),(3.48,15,.25,33.76)]:
        bar(light if w>.3 else bright,lambda d,u,v:(h+.15*d,
            .87*((u+1)*l*.5*cos(a)-v*w*sin(a)),(u+1)*l*.5*sin(a)+v*w*cos(a)))
    plate(bright,[(32,1.3),(34,1.3),(34.25,.05)])
