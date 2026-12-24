"""Far-bank ferry landing and covered bridge terminus, all dimensions in metres."""
from math import cos, sin, tau
from random import Random

from bridge import _quad, PATINA, GILT, LAMP, LIT, GLASS, ROCK, ASH, SLATE, TRIM

ROOM = "LandingRoom"
CROWN = "LandingCrown"


def _loft(g, mat, bottom, top):
    for i, p in enumerate(bottom):
        _quad(g,mat,[bottom[i-1],top[i-1],top[i],p],
              [(0,0),(0,1),(1,1),(1,0)])


def _houses(g, rng):
    # The eaves descend into the painted skyline at either end of the inlet.
    for x,z,w,n,roof in [(-76,-62,8,2,1.3),(-78,-53,9,3,1.8),(-76,-43.4,8.7,2,2.1),
                         (-75,-22,9.3,3,1.6),(-77,-12.1,10.2,2,2.4),
                         (-79,-2,9,3,1.2),(-84,6.6,7.8,2,1.9),(-95,11,7,1,1.2)]:
        h = n*2.7+.91
        g.box(rng.choice((ROCK,"Slate","Facade")),(x,(h-1.42)/2,z),(7,h+1.42,w))
        g.box(ASH,(x,h,z),(7.36,.21,w+.3))
        base = [(x+dx*3.68,h+.094,z+dz*(w*.5+.14)) for dx,dz in ((1,1),(-1,1),(-1,-1),(1,-1))]
        ridge = [(x+dx*2.42,h+roof,z+dz*(w*.5-1.11)) for dx,dz in ((1,1),(-1,1),(-1,-1),(1,-1))]
        _loft(g,SLATE,base,ridge)
        g.box("Dark",(x,h+roof,z),(4.87,.136,w-2.16))
        for sign in (-1,1):
            g.box(ROCK,(x+sign,h+roof+.49,z+sign*1.53),(.54,1.26,.62))
            g.box(ASH,(x+sign,h+roof+1.12,z+sign*1.53),(.71,.176,.77))
            g.box(SLATE,(x+3.03,h+.53,z+sign*2.06),(.84,1.22,1.33))
            g.box(rng.choice(("Pane",ROOM)),(x+3.47,h+.51,z+sign*2.06),(.09,.77,.71))
        for j in range(n):
            y = j*2.7+1.82
            for k in range(5):
                pz = z+(k-2)*w*.19
                mat = rng.choice(("Pane","Pane","Pane",ROOM,ROOM,LIT))
                g.face(mat,(x+3.526,y,pz),(0,0,-.851),(0,1.48,0))
                g.box("Dark",(x+3.587,y,pz),(.075,1.51,.074))
                g.box(ASH,(x+3.614,y-.773,pz),(.269,.102,1.097))
            for sign in (-1,1):
                for k in (-2,0,2):
                    g.face(rng.choice(("Pane","Pane",ROOM)),(x+k,y,z+sign*(w*.5+.026)),
                           (sign*.91,0,0),(0,1.51,0))


def _terminal(g):
    x,z = -71.5,-33
    for y,h,dx,dz,mat in ((4.31,7.97,7.2,10.86,ROCK),(.53,.49,7.67,11.47,ASH),
                          (4.39,.31,7.67,11.55,TRIM),(8.2,.37,7.78,11.6,ASH),
                          (8.47,.224,7.94,11.72,SLATE),(9.46,2.04,5.87,6.23,PATINA),
                          (10.53,.237,6.31,6.57,GILT)):
        g.box(mat,(x,y,z),(dx,h,dz))
    for side in (-1,1):
        for i in range(-2,3):
            sx,sz = x+i*1.32,z+side*5.49
            for h in (2.42,6.48):
                g.box(ROOM if i%2 else LIT,(sx,h,sz),(.784,2.24,.153))
                g.box("Iron",(sx,h+.59,sz+side*.09),(.812,.091,.069))
                g.box(GILT,(sx,h,sz+side*.09),(.068,2.27,.064))
                g.box(TRIM,(sx,h-1.164,sz),(.95,.133,.28))
        for q in (-1,1):
            g.box(ASH,(x+3.45*q,4.418,z+side*5.349),(.385,7.42,.489))
            g.box(TRIM,(x+3.45*q,8.003,z+side*5.349),(.634,.446,.66))
        g.box(ROOM,(x+3.62,6.465,z+side*4.17),(.11,2.17,1.04))
        # Recesses in the solid abutment that joins the arcade to the hall.
        for i in range(3):
            sx,sz = -67.026+i*2.03,z+side*2.71
            g.box(ASH,(sx,2.391,sz),(1.686,2.806,.216))
            g.box("Iron",(sx,2.391,sz+side*.137),(1.344,2.51,.132))
            for dx in (-.292,.292):
                g.box(ROOM,(sx+dx,2.476,sz+side*.225),(.467,1.98,.081))
            g.box(TRIM,(sx,1.081,sz+side*.216),(1.831,.194,.373))
            g.box(PATINA,(sx,3.813,sz+side*.216),(1.827,.229,.513))
    # Each clock has a recessed brass bezel, hour markers and two hands.
    for side in (0,1):
        def p(a,b,d):
            return (x+a if side else x+2.94+d,9.57+b,z+3.13+d if side else z+a)
        for mat,base,radius in (("Iron",0,1.024),(GILT,.068,.984),(LIT,.139,.867)):
            g.rod(mat,p(0,0,base),p(0,0,base+.076),radius,24)
        for i in range(12):
            a = tau*i/12
            g.rod("Iron",p(.709*cos(a),.709*sin(a),.227),p(.83*cos(a),.83*sin(a),.227),.034,5)
        for a,b in ((-.454,.238),(.228,.589)):
            g.rod("Dark",p(0,0,.249),p(a,b,.249),.054,6)
    def ring(r,y):
        return [(x+cos(i*tau/16)*r,y,z+sin(i*tau/16)*r) for i in range(16)]
    shape = [ring(3.21,10.63),ring(2.82,11.37),ring(1.63,12.31),ring(.49,12.75)]
    for a,b in zip(shape,shape[1:]):
        _loft(g,SLATE,a,b)
    for i in range(16):
        g.tube(PATINA,[r[i] for r in shape],.044,5)
    g.rod(GILT,(x,12.72,z),(x,13.07,z),.536,12)
    g.rod("Iron",(x,13.04,z),(x,14.18,z),.062,8)
    g.ball(LIT,(x,13.38,z),.252,8,5)


def _launch(g):
    # Passenger launch moored in the recessed part of the quay.
    x,z = -63.64,-15.8
    outline = ((1.24,2.57),(.89,3.8),(.11,4.86),(-.11,4.86),(-.89,3.8),
               (-1.24,2.57),(-1.24,-3.63),(-.99,-4.23),(.99,-4.23),(1.24,-3.63))
    def ring(s,y):
        return [(x+s*a,y,z+s*b) for a,b in outline]
    _loft(g,SLATE,ring(.76,-1.22),ring(1,-.078))
    _loft(g,TRIM,ring(1,-.078),ring(1.016,.134))
    _loft(g,"Iron",ring(1.016,.134),ring(.049,.163))
    g.box(TRIM,(x,.374,z-.63),(2.035,.467,6.14))
    g.box("Iron",(x,1.192,z-.63),(1.965,1.226,5.972))
    g.box(PATINA,(x,1.851,z-.63),(2.23,.155,6.32))
    for s in (-1,1):
        for j in range(7):
            g.box(ROOM if j<5 else GLASS,(x+s*.997,1.196,z-3.171+j*.838),(.052,.956,.716))
        for dz in (-3.86,3.04):
            g.rod(TRIM,(x+s*.86,.128,z+dz),(x+s*.86,.788,z+dz),.028,6)
        g.rod(TRIM,(x+s*.86,.79,z-3.86),(x+s*.86,.79,z+3.04),.028,6)
        g.box(GLASS,(x+s*.46,1.219,z+2.377),(.771,.893,.08))
    g.rod("Iron",(x,1.897,z+.95),(x,3.589,z+.95),.038,6)
    g.rod(TRIM,(x-.51,2.985,z+.95),(x+.51,2.985,z+.95),.063,6)
    g.ball(LAMP,(x,3.567,z+.95),.093,6,4)
    for dz in (-2.32,2.67):
        g.rod("Dark",(x-1,.239,z+dz),(x-2.69,.494,z+dz*1.331),.027,6)


def _riverfront(g,rng):
    # The bank recedes and steps down towards both ends of the skyline cylinder.
    front = [(-80,-75.9,-.675),(-72,-65,-.263),(-65,-53,.126),(-62.25,-44,.35),
             (-62.25,-27,.35),(-66.23,-23,.35),(-66.23,-8,.35),
             (-70,2,.225),(-81,11,.016),(-94,16,-.436),(-107,17.86,-.812)]
    for (x,z,h),(u,v,k) in zip(front,front[1:]):
        _quad(g,ROCK,[(x,-1.42,z),(x,h,z),(u,k,v),(u,-1.42,v)],[(0,1),(0,0),(6,0),(6,1)])
        _quad(g,"Slate",[(x,h,z),(-109,h,z),(-109,k,v),(u,k,v)],[(0,0),(8,0),(8,4),(0,4)])
        g.rod(ASH,(x,h,z),(u,k,v),.121,8)
        for j in range(3):
            t = (j+.5)/3
            a,b,c = x+t*(u-x),h+t*(k-h),z+t*(v-z)
            g.box("Iron",(a,b-.629,c),(.214,1.44,.224))
            if -63<c<12:
                g.box(ROOM,(a+.121,b-.28,c),(.074,.131,.253))
        if z < -65 or z > 11:
            continue
        x -= .84
        for y,r,t,mat in ((0,.164,.57,"Iron"),(.5,.071,2.11,"Iron"),
                          (2.53,.258,.167,GILT),(2.68,.189,.418,LAMP),(3.1,.263,.173,"Iron")):
            g.rod(mat,(x,h+y,z),(x,h+y+t,z),r,8)
    for x,z,s in [(-72,-56,.77),(-70,-49,.94),(-67,-41,1.06),(-67,-26,.77),
                  (-70.2,-19,.98),(-70.1,-13,.83),(-71,-6,1.09),(-75,2,.86),
                  (-81,8,.81),(-89,13,.64),(-98,16,.47)]:
        g.rod("Dark",(x,-.85,z),(x,4*s,z),.169,7)
        for j in range(8):
            a = j*2.4
            p = (x+s*1.06*cos(a),s*rng.uniform(3.36,5.63),z+s*1.13*sin(a))
            g.ball(CROWN,p,s*rng.uniform(1,1.54),7,5)


def landing(g):
    g.material(ROOM,"#ffb25c",.36,light=.38)
    g.material(CROWN,"#234452",.91,light=.027)
    g.group("WestLanding")
    rng = Random(324)
    _riverfront(g,rng)
    _houses(g,rng)
    _terminal(g)
    _launch(g)
