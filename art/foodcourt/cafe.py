"""Public side of the food court. All dimensions in metres."""
import json
from math import cos,sin,pi,tau
from random import Random
from mesh import cross,unit,sub,add,mul

KIOSKS=(.10,2.2)
POTS=[(-7.38,1.92),(4.36,-2.62),(7.36,.41),(7.36,3.83),(-4.45,6.45),(3.72,6.45)]


def palette(g):
    g.material('Porcelain','#fff9ec',.32,texture='tile')
    g.material('Metal','#ecdac2',.27,.66,texture='metal')
    g.material('Brass','#f3ab53',.295,.58)
    g.material('Frame','#302923',.46,.21)
    g.material('Black','#1d1d1e',.39)
    g.material('Shadow','#513224',.62)
    g.material('Paper','#fff8e4',.55)
    g.material('Pine','#115947',.48)
    g.material('Oak','#db9d63',.46,texture='wood')
    g.material('Beech','#f3c68f',.42,texture='wood')
    g.material('Walnut','#975b34',.5,texture='wood')
    g.material('Plaster','#fff5dc',.83,texture='tile')
    g.material('Clay','#cc6644',.55,texture='tile')
    g.material('Tile','#f7eee3',.48,texture='terrazzo')
    g.material('Honey','#f6b746',.48,texture='terrazzo')
    g.material('Rose','#da7455',.48,texture='terrazzo')
    g.material('Floor','#ffffff',1,texture='oak')
    g.material('Gasket','#43322b',.64)
    g.material('Wax','#ebe9dc',.31)
    g.material('Backlit','#fff7e6',.345,light=.80)
    g.material('Bulb','#ffdc9a',.27,light=1)
    g.material('Status','#43ff9a',.36,light=.7)
    g.material('Neon','#ff3315',.28,light=.675)
    g.material('Scarlet','#ef102b',.28,light=.58)
    for name,color in zip(('Ruby','Jade','Pearl','Coral'),('#e7252d','#048543','#fff8df','#fb4824')):
        g.material(name,color,.193,.04)
    for k in ('label0','label1','label2','label3','label4','queue','kiosk','order','poster','coffee','summer'):
        g.material(k,'#ffffff',.49,texture=k,light=.59)
    for i,c in enumerate(('#1e5940','#397643','#679141','#b1bc58')):
        g.material('Palm'+str(i),c,.56)
    g.material('Exterior','#ffffff',1,texture='campus',light=.92)


def print_panel(g,mat,x,y,z,w,h,direction=1):
    g.face(mat,(x,y,z),(direction*w,0,0),(0,h,0),uv=(0,0,1,1))


def fascia(g,dest):
    g.group('Fascia')
    g.box('Shadow',(-1.5,3.756,-3.55),(11.6,1.144,.9),.012,step=.24)
    g.box('Walnut',(-1.5,4.35,-3.53),(11.65,.16,.96),.01)
    for j in range(147):
        x=-7.26+j*.079
        g.box(('Oak','Beech','Oak','Oak')[j%4],(x,3.771,-3.071),(.066,1.083,.062),.004)
    g.box('Brass',(-1.50,3.209,-3.04),(11.63,.045,.086),.007)
    g.box('Bulb',(-1.50,3.181,-3.064),(11.54,.013,.024))
    g.box('Plaster',(-1.5,3.228,-5.51),(10.8,.093,2.998),step=.2)
    for j in range(9):
        x=-6.33+j*1.21
        g.rod('Frame',(x,3.174,-3.603),(x,3.193,-3.603),.094,16)
        g.rod('Bulb',(x,3.166,-3.603),(x,3.177,-3.603),.075,16)

    # Extrude proper type outlines with counters. Fill horizontal strips with
    # non-zero winding rule to preserve counters and overlapping Cyrillic glyphs.
    g.group('Sign')
    lines=json.loads((dest/'type.json').read_text())
    max_x=max(x for line in lines for x,y in line)
    paths=[[(-4.865+8.20*x/max_x,3.394+.602*y/179.2) for x,y in line] for line in lines]
    segments=[(a,b) for line in paths for a,b in zip(line,line[1:]+line[:1]) if a!=b]
    levels=sorted({y for line in paths for x,y in line})
    front,back=-2.847,-3.047
    for a,b in segments:
        x=(a[0]+b[0])/2
        y=(a[1]+b[1])/2
        g.face('Wax',(x,y,(front+back)/2),(0,0,front-back),(b[0]-a[0],b[1]-a[1],0))
    p,n,uv,f=g.batch('Backlit')
    for lo,hi in zip(levels,levels[1:]):
        if hi-lo<1e-7:
            continue
        def ix(a,b,y):
            return a[0]+(b[0]-a[0])*(y-a[1])/(b[1]-a[1])
        spans=sorted((ix(a,b,(lo+hi)*.5),ix(a,b,lo),ix(a,b,hi),1 if b[1]>a[1] else -1) for a,b in segments
                     if min(a[1],b[1])<=(lo+hi)*.5<max(a[1],b[1]))
        assert len(spans)%2==0
        winding=0
        for _,r1,r2,step in spans:
            if winding==0:
                l1,l2=r1,r2
            winding+=step
            if winding!=0:
                continue
            v=[(l1,lo,front),(r1,lo,front),(r2,hi,front),(l2,hi,front)]
            for a,b,c in ((0,1,2),(0,2,3)):
                if (b==1 and r1-l1<1e-7) or (b==2 and r2-l2<1e-7):
                    continue
                m=len(p)
                p.extend([v[a],v[b],v[c]])
                n.extend([(0,0,1)]*3)
                uv.extend([(0,0)]*3)
                f.append((m,m+1,m+2))
    g.group('Emblem')
    g.rod('Scarlet',(-6.44,3.625,-3.07),(-6.44,3.625,-2.833),.216,48)
    for x in (-5.987,-5.531):
        a,b=(x-.155,3.959,-2.959),(x+.155,3.528,-2.959)
        g.rod('Neon',a,b,.132,24)
        for endpoint in (a,b):
            g.ball('Neon',endpoint,.132,20,10)
    # Positional order display and register labels are suspended below the canopy.
    g.group('Registers')
    for i,x in enumerate((-5.23,-3.17,2.79)):
        y=2.015 if i==0 else 1.818
        z=-3.922 if i==0 else -4.772
        g.box('Frame',(x,y,z),(.946,.204,.044),.009)
        for dx in (-.424,.424):
            if i==0:
                g.rod('Frame',(x+dx,1.85,z),(x+dx,1.928,z),.009,6)
            else:
                g.rod('Frame',(x+dx,1.897,z),(x+dx,1.974,z-.11),.009,6)
        print_panel(g,'label'+str(i),x,y,z+.024,.92,.19)
    g.box('Black',(-6.105,2.75,-3.176),(1.134,.656,.082),.014)
    print_panel(g,'queue',-6.105,2.75,-3.129,1.071,.602)
    g.rod('Black',(-6.105,3.051,-3.17),(-6.105,3.21,-3.17),.025,10)


def garland(g):
    g.group('Balloons')
    r=Random(81)
    colors=['Pearl','Ruby','Pearl','Jade','Coral','Pearl','Jade','Ruby']
    for i in range(67):
        x=-7.34+i*.18
        y=4.35+.069*cos(1.69*x)
        for j in range(2):
            rad=r.uniform(.121,.191)
            g.ball(colors[(i//2+j)%8],(x+.035*j,y+.103*j+r.uniform(-.041,.04),
                   -2.937+j*.175+r.uniform(-.023,.022)),rad,14,9)
        if i%2==0:
            g.ball(colors[(i+2)%8],(x+.095,y-.089,-2.70),r.uniform(.072,.115),10,7)
    for x in (-7.15,4.106):
        g.rod('Metal',(x,.023,-3.0),(x,4.28,-3.0),.017,8)
        g.rod('Metal',(x,0,-3.0),(x,.048,-3.0),.308,16)
        for j in range(19):
            for i in range(3):
                a=tau*i/3+j*.63
                g.ball(colors[(i+j//2)%8],(x+.138*cos(a),.229+j*.218,-2.978+.138*sin(a)),
                       r.uniform(.145,.195),14,9)


def round_panel(g,mat,x,y,z,w,h,d,r):
    pts=[]
    for i,(dx,dy) in enumerate(((1,1),(-1,1),(-1,-1),(1,-1))):
        for j in range(8):
            a=pi*.5*(i+j/7)
            pts.append((x+dx*(w*.5-r)+r*cos(a),y+dy*(h*.5-r)+r*sin(a)))
    for a,b in zip(pts,pts[1:]+pts[:1]):
        g.face(mat,((a[0]+b[0])/2,(a[1]+b[1])/2,z),(b[0]-a[0],b[1]-a[1],0),(0,0,d))
    p,n,uv,f=g.batch(mat)
    for side in (-1,1):
        m=len(p)
        p.extend((u,v,z+side*d/2) for u,v in pts)
        uv.extend((0,0) for _ in pts)
        n.extend([(0,0,side)]*len(pts))
        for i in range(1,len(pts)-1):
            f.append((m,m+i,m+i+1) if side==1 else (m,m+i+1,m+i))


def kiosk(g,i,x):
    g.group('Terminal%02d'%i)
    z=-1.52
    g.box('Metal',(x,.036,z),(.68,.069,.535),.02)
    for dx in (-.114,.114):
        g.box('Metal',(x+dx,.396,z),(.067,.745,.12),.009)
        for dz in (-.18,.18):
            g.rod('Frame',(x+dx,.07,z+dz),(x+dx,.078,z+dz),.014,8)
    round_panel(g,'Wax',x,1.348,z,.75,1.437,.211,.09)
    round_panel(g,'Metal',x,1.348,z-.023,.761,1.446,.064,.097)
    round_panel(g,'Black',x,1.468,z+.11,.561,.961,.026,.023)
    print_panel(g,('kiosk','order')[i-1],x,1.468,z+.124,.516,.915)
    round_panel(g,'Ruby',x,1.984,z+.111,.399,.046,.023,.018)
    round_panel(g,'Status',x,1.984,z+.125,.278,.011,.002,.005)
    for dx in (-.322,.322):
        for j in range(12):
            g.rod('Frame',(x+dx,1.445+j*.009,z+.104),(x+dx,1.445+j*.009,z+.108),.0025,6)
    g.box('Metal',(x-.15,.86,z+.117),(.241,.137,.054),.013)
    g.box('Black',(x-.15,.887,z+.146),(.186,.018,.012))
    g.box('Paper',(x-.15,.839,z+.154),(.147,.091,.004))
    for j in range(6):
        g.box('Frame',(x-.16,.86-.008*j,z+.1565),(.1-j*.007,.0016,.001))
    g.box('Black',(x+.16,.835,z+.164),(.159,.216,.122),.017)
    g.box('Pine',(x+.16,.896,z+.226),(.122,.061,.003))
    for k in range(3):
        for j in range(4):
            mat='Metal' if j<3 else ('Ruby','Honey','Jade')[k]
            g.box(mat,(x+.125+k*.035,.839-j*.026,z+.228),(.029,.017,.007),.002)
    g.box('Black',(x-.148,.709,z+.121),(.132,.043,.039),.006)
    g.box('Neon',(x-.148,.707,z+.142),(.087,.004,.002))
    print_panel(g,'poster',x,1.34,z-.107,.686,1.032,-1)


def floor(g):
    g.group('Parquet')
    g.face('Floor',(-1.5,0,-1.4),(11.,0,0),(0,0,-3.6),step=.113,uv=(0,0,2.75,.9))
    g.group('Terrazzo')
    g.box('Gasket',(0,-.091,0),(16,.17,14))
    for j in range(14):
        z=-6.5+j
        for i in range(16):
            x=-7.5+i
            lo,hi=z-.5,z+.5
            if -7<x<4 and hi> -3.2 and lo<.4:
                if lo < -3.2: hi=-3.2
                elif hi >.4: lo=.4
                else: continue
            mat='Tile'
            if j in (7,8) and i not in (0,15) and i%3!=0:
                mat='Honey' if j==7 else 'Rose'
            g.face(mat,(x,0,(lo+hi)/2),(.995,0,0),(0,0,-(hi-lo-.005)),step=.13)
    for x in (-7.005,4.005):
        g.box('Brass',(x,.001,-1.4),(.021,.004,3.6))
    for z in (.4,-3.2):
        g.box('Brass',(-1.5,.001,z),(11.04,.004,.021))


def shell(g):
    g.group('Shell')
    g.box('Plaster',(0,2.34,-7.10),(16.4,4.84,.20),step=.46)
    g.box('Plaster',(-8.1,2.32,0),(.20,4.68,14),step=.46)
    g.box('Plaster',(0,4.74,0),(16,.18,14),step=.39)
    for x in (-7.192,4.192):
        g.box('Walnut',(x,1.601,-5.052),(.57,3.202,3.883),.007,step=.37)
        g.box('Metal',(x,.088,-5.044),(.595,.176,3.92))
    g.box('Walnut',(-7.661,2.19,-5.09),(.70,4.38,3.82),step=.38)
    g.box('Pine',(6.28,1.731,-6.79),(3.623,3.461,.36),step=.25)
    for q in range(31):
        g.box('Oak',(4.49+.116*q,3.96,-6.77),(.068,1.36,.42))
    g.box('Frame',(6.21,.087,-6.582),(3.7,.175,.057))
    for a,x in enumerate((5.65,6.675)):
        g.box('Frame',(x,1.22,-6.56),(1.04,2.44,.134))
        g.box('Walnut',(x,1.18,-6.461),(.946,2.337,.076),.009)
        g.box('Black',(x,1.61,-6.424),(.288,.774,.025),.012)
        g.box('Metal',(x,1.61,-6.41),(.233,.702,.01))
        g.rod('Metal',(x+(.36 if not a else -.36),.79,-6.37),
                       (x+(.36 if not a else -.36),1.31,-6.37),.02,10)
    print_panel(g,'label3',6.16,2.704,-6.534,1.04,.26)

    g.group('BoothWall')
    g.box('Pine',(-7.965,2.53,1.84),(.105,4.35,10.22),step=.32)
    for j in range(10):
        z=-2.69+j*1.01
        g.box('Walnut',(-7.918,.74,z),(.136,1.47,.996),.005)
        for k in range(10):
            g.box('Oak',(-7.803,.79,z-.45+k*.1),(.1,1.312,.077))
    for y in (.075,1.44):
        g.box('Frame',(-7.8,y,1.86),(.215,.15,10.12))
    g.box('Bulb',(-7.802,1.508,1.86),(.117,.025,10.12))
    for j,z in enumerate((-1.63,1.89,5.46)):
        g.box('Brass',(-7.87,2.73,z),(.163,1.694,1.189),.01)
        g.box('Black',(-7.775,2.73,z),(.037,1.636,1.134))
        g.face(('poster','summer','coffee')[j],(-7.746,2.73,z),(0,0,-1.06),(0,1.59,0),uv=(0,0,1,1))
    # A glazed wall looking towards the treetops and the upper storeys of the campus.
    g.group('Windows')
    for y,h in ((.22,.44),(4.36,.58)):
        g.box('Plaster',(8.08,y,0),(.20,h,14.2),step=.32)
    for y in (.45,3.49,4.06):
        g.box('Frame',(7.973,y,0),(.154,.069,14.11),.008)
    g.box('Oak',(7.83,.488,0),(.49,.093,14.10),.011)
    for j in range(9):
        z=-7+1.75*j
        g.box('Frame',(7.991,2.25,z),(.144,3.61,.083),.008)
        g.box('Metal',(7.916,2.25,z),(.012,3.54,.034))
    g.group('Exterior')
    # Two perpendicular cards share the same texture along the corner.
    g.face('Exterior',(18.,4.18,-1.),(0,0,48),(0,16,0),uv=(0,0,1,1))
    g.face('Exterior',(6.,4.18,19.),(-32,0,0),(0,16,0),uv=(.81,0,.17,1))
    g.face('Exterior',(6.,4.18,-19.),(32,0,0),(0,16,0),uv=(.82,0,.18,1))
    g.face('Exterior',(12.,-5.,0),(0,0,48),(12,0,0),uv=(0,.7,1,1))
    g.group('Entry')
    for s in (-1,1):
        g.box('Oak',(s*5.01,2.32,7.088),(6,4.64,.18),step=.33)
        g.box('Walnut',(s*5.01,.677,6.951),(6,1.35,.116))
        g.box('Brass',(s*5.01,1.363,6.888),(6,.037,.038))
        for k in range(52):
            g.box('Beech',(s*(2.047+k*.115),3.0,6.938),(.047,3.19,.107))
        for radius,mat in ((.824,'Pine'),(.744,'Brass'),(.714,'Pine')):
            g.rod(mat,(s*5.,2.72,6.76+radius*.12),(s*5.,2.72,6.927),radius,44)
        cx=s*5
        g.rod('Scarlet',(cx+.358,2.568,6.801),(cx+.358,2.568,6.865),.209,24)
        for dx in (.036,-.338):
            g.tube('Neon',[(cx+dx-.138,2.477,6.806),(cx+dx+.138,3.041,6.806)],.118,16)
    g.box('Pine',(0,3.815,7.02),(4.08,1.66,.25),step=.26)
    print_panel(g,'label4',0,3.637,6.877,3.33,.69,-1)
    g.box('Frame',(0,2.981,6.968),(4.23,.175,.275))
    for x in (-2.,-1.,0.,1.,2.):
        g.box('Frame',(x,1.49,6.97),(.084,2.98,.148))
    for h in (.08,1.145):
        g.box('Frame',(0,h,6.966),(4.08,.085,.11))
    for x in (-.156,.156):
        g.rod('Metal',(x,.792,6.824),(x,1.509,6.824),.024,14)
    # Visible continuation of the shopping gallery through the entrance.
    g.box('Tile',(0,-.11,9.94),(16,.21,6))
    g.box('Plaster',(0,4.14,10.),(16,.25,6.))
    for j in range(9):
        x=-7.28+1.82*j
        g.box('Frame',(x,2.015,12.72),(.13,4.03,.22))
        g.box('Metal',(x,.46,12.7),(1.82,.92,.19))
        g.box('Bulb',(x,3.97,10.01),(1.23,.09,.09))
    for x in (-7.9,7.9):
        g.box('Clay',(x,2.12,9.96),(.28,4.24,5.99))


def ceiling(g):
    g.group('Ceiling')
    for row in range(10):
        z=-2.81+row*.995
        for k in range(6):
            g.box('Beech' if k%3 else 'Oak',(0,4.534,z+.156*k),(16,.189,.083))
        if row%3==0:
            g.box('Frame',(0,4.408,z),(16,.057,.091))
            for x in range(-7,8,2):
                g.rod('Frame',(x,4.22,z),(x,4.402,z),.075,12)
                g.rod('Bulb',(x,4.219,z),(x,4.227,z),.055,12)
    for i in range(5):
        x=-5.92+i*2.965
        for z in (-1.56,4.44):
            g.box('Black',(x,4.439,z),(.783,.023,.47))
            for j in range(11):
                g.box('Metal',(x-.34+j*.068,4.422,z),(.04,.023,.43))
    g.group('Pendants')
    from dining import TABLES
    for i,(x,z,_,_) in enumerate(TABLES):
        y=2.527+.148*(i%3)
        g.rod('Frame',(x,y,z),(x,4.637,z),.012,8)
        g.rod('Black',(x,y+.19,z),(x,y+.39,z),.079,12)
        g.rod('Brass',(x,y+.238,z),(x,y+.302,z),.083,12)
        for j in range(12):
            radius=.322*(1.-(j/13)**2)**.5
            g.rod('Pine' if i%2 else 'Clay',(x,y+j*.021,z),(x,y+(j+1)*.021,z),radius,24)
        g.rod('Brass',(x,y-.014,z),(x,y+.012,z),.326,32)
        g.rod('Bulb',(x,y-.019,z),(x,y,z),.303,28)
        g.ball('Bulb',(x,y+.008,z),.084,14,8)


def plants(g):
    g.group('Planters')
    rng=Random(55)
    for i,(x,z) in enumerate(POTS):
        for y,r,t,mat in ((0,.248,.082,'Frame'),(.08,.255,.409,'Clay'),
                          (.461,.273,.069,'Brass'),(.527,.247,.009,'Shadow')):
            g.rod(mat,(x,y,z),(x,y+t,z),r,20)
        for j in range(39):
            a=2.399*j
            length=rng.uniform(.31,1.19)
            width=rng.uniform(.034,.083)
            span=rng.uniform(.11,.47)
            p,n,uv,f=g.batch('Palm'+str(rng.randrange(4)))
            for k in range(7):
                t=k/6
                r=.08+span*t**1.67
                h=.51+length*(1.71*t-.94*t*t*t)
                u=(.09+sin(pi*t)**.54)*width
                for l in (-1,0,1):
                    p.append((x+r*cos(a)-l*u*sin(a),h-abs(l)*u*.42,z+r*sin(a)+l*u*cos(a)))
                    n.append(unit((-.68*cos(a)+l*.26*sin(a),.62+t,-.68*sin(a)-l*.26*cos(a))))
                    uv.append((l*.5+.5,t))
                    if k and l>-1:
                        h0=len(p)-1
                        f.extend(((h0-4,h0-3,h0),(h0-4,h0,h0-1)))


def make(g,dest):
    palette(g)
    floor(g)
    shell(g)
    fascia(g,dest)
    garland(g)
    for i,x in enumerate(KIOSKS):
        kiosk(g,i+1,x)
    ceiling(g)
    plants(g)
