"""Three original food-court patrons. Local measurements in mm, facing +Z."""
from math import cos, sin, tau, pi, sqrt, exp
from mesh import add, sub, mul, unit, cross, length, perpendicular

SIDES = (-1, 1)
EYES = (1544, 1675, 1581)
SKIN = ('NPCPeach', 'NPCTan', 'NPCIvory')
HAIR = ('NPCEspresso', 'NPCWalnut', 'NPCCinnamon')
LOCK = ('NPCCocoa', 'NPCHoney', 'NPCGinger')
PANTS = ('NPCCoal', 'NPCDenim', 'NPCForest')
TOP = ('NPCPolo', 'NPCJacket', 'NPCCoat')
TRIM = ('NPCForest', 'NPCNavy', 'NPCBrick')
BLACK, WHITE, GOLD = 'NPCInk', 'NPCWhite', 'NPCGold'


def _colors(g):
    for name, code in {
        'Peach':'ecb089', 'Tan':'cf8963', 'Ivory':'ffceac', 'Ear':'b46954',
        'Lip':'b35c51', 'Wine':'822f37', 'Rose':'ca5456', 'Ink':'231c29',
        'Espresso':'321e25', 'Cocoa':'5c352c', 'Walnut':'6b412d', 'Honey':'965c38',
        'Cinnamon':'762f25', 'Ginger':'a94d2d', 'Iris':'3b7166', 'Hazel':'8e532b',
        'Red':'f53729', 'Orange':'ff8625', 'Plastic':'e7dece', 'Sole':'c1b19b',
    }.items():
        g.material('NPC'+name, '#'+code, .52)
    for name, code in {
        'Coal':'383444', 'Denim':'31507b', 'Forest':'103c36', 'Polo':'147259',
        'Jacket':'f5ead1', 'Coat':'c35a38', 'Brick':'893632', 'Apron':'173e39',
        'Navy':'192d50', 'Knit':'f4d0a6', 'Stitch':'d49a66', 'Green':'3f9984',
    }.items():
        g.material('NPC'+name, '#'+code, .84, texture='cloth')
    for name, code in [('Boot','372633'), ('Bag','4a2d2b'), ('Lace','e5e1da')]:
        g.material('NPC'+name, '#'+code, .46, texture='leather')
    g.material(GOLD, '#eab16a', .32, .64)
    g.material(WHITE, '#fff4e8', .28, light=.125)
    g.material('NPCSpark', '#fffdf8', .24, light=.62)


def _body(g, mat, rows, closed=True, cap=False):
    """Sweep a strip of rings, with smooth normals across its seam."""
    p,n,uv,f = g.batch(mat)
    last = len(rows)-1
    count = len(rows[0])
    width = count-1+int(closed)
    base = len(p)
    v = 0.
    for j,row in enumerate(rows):
        if j:
            v += length(sub(row[0],rows[j-1][0]))/430
        for i in range(width+1):
            k = i%count
            l,r = (k-1,(k+1)%count) if closed else (max(0,k-1),min(k+1,count-1))
            side = sub(row[r],row[l])
            along = sub(rows[min(j+1,last)][k],rows[max(j-1,0)][k])
            p.append(mul(row[k],.001))
            n.append(unit(cross(side,along)))
            uv.append((i/width,1-v))
            if i<width and j<last:
                a = len(p)-1
                b = a+width+1
                f.extend(((a,a+1,b+1),(a,b+1,b)))
    if cap and closed:
        for index in (0,last):
            a = base+index*(width+1)
            for i in range(1,width-1):
                f.append((a,a+i,a+i+1) if index==0 else (a,a+i+1,a+i))


def _loft(g,mat,points,res=22,fold=0):
    """Stack horizontal elliptical sections specified by x, y, z, width and depth radii."""
    rows = []
    for x,y,z,w,d in points:
        row=[]
        for i in range(res):
            a = tau*i/res
            ridge = fold*(sin(7*a+.021*y)+.45*sin(13*a-.037*y))
            row.append((x+(w+ridge)*sin(a), y+fold*sin(3*a+.015*y), z+(d+ridge)*cos(a)))
        rows.append(row)
    _body(g,mat,rows,cap=True)


def _oval(g,mat,center,radii,res=12,lat=7):
    _loft(g,mat,[(center[0],center[1]+radii[1]*sin(t),center[2],
                  radii[0]*cos(t),radii[2]*cos(t))
                 for t in ((i/lat-.5)*(pi-.035) for i in range(lat+1))],res)


def _tube(g,mat,path,sides=8):
    """A variable-radius tube with parallel-transported cross-sections."""
    rows=[]
    for i,(*p,r) in enumerate(path):
        axis = unit(sub(path[min(i+1,len(path)-1)],path[max(0,i-1)]))
        if not i:
            u = perpendicular(axis)
        v = unit(cross(axis,u))
        u = cross(v,axis)
        rows.append([add(p,add(mul(u,r*cos(tau*j/sides)),mul(v,r*sin(tau*j/sides))))
                     for j in range(sides)])
    _body(g,mat,rows,cap=True)


def _line(g,m,path,r=1.5,sides=6):
    g.tube(m,[mul(p,.001) for p in path],r*.001,sides)


def _box(g,m,p,d,b=1):
    g.box(m,mul(p,.001),mul(d,.001),b*.001)


def _dot(g,m,p,r):
    g.ball(m,mul(p,.001),r*.001,8,5)


def _profile(y, data):
    for a,b in zip(data,data[1:]):
        if y<=b[0]:
            t = (y-a[0])/(b[0]-a[0])
            return tuple(l+(r-l)*t for l,r in zip(a[1:],b[1:]))
    return data[-1][1:]


def _face(g,who):
    skin,hair = SKIN[who],HAIR[who]
    male = who==1
    width = (1.01,1.076,.97)[who]
    sections = [(-108,4,83,74,68), (-104,19,89,67,57),(-96,33,90,54,30),
                (-82,46 if not male else 53,91,36,-8),(-67,57 if not male else 62,93,19,-37),
                (-49,65,91,9,-62),(-31,71,91,2,-81),(-17,74,91,-2,-91),
                (4,75,90,-5,-99),(29,77,94,-8,-101),(53,76,90,-8,-96),
                (69,73,83,-8,-86),(88,62,69,-7,-75),(104,43,47,-7,-59),
                (113,24,23,-7,-37),(116,3,-4,-7,-10)]

    def relief(x,y):
        def bump(cx,cy,w,h):
            return exp(-((abs(x)-cx)/w)**2-((y-cy)/h)**2)
        return (3.4*bump(30,18,23,10)-4.5*bump(32,0,21,11)+4*bump(42,-21,18,18)
                +(15 if male else 12)*bump(0,-19,10,26)+13*bump(0,-35,11,9)
                +7.6*bump(11,-38,6,6)+2.4*bump(0,-63,21,11)-2*bump(1,-80,24,5))

    def front(x,y,lift=0):
        w,f,m,_ = _profile(y,sections)
        c = sqrt(max(0,1-(x/(w*width))**2))
        return x,y,m+(f-m)*c**.7 + relief(x,y)*min(1,c*1.9)+lift

    rows=[]
    heights=sorted({y[0] for y in sections}|set(range(-102,113,5))|{-38,-36,-34,-32,-44})
    for y in heights:
        w,f,m,b = _profile(y,sections)
        row=[]
        for j in range(56):
            a = tau*j/56
            x,c = w*width*sin(a), cos(a)
            row.append(front(x,y) if c>=0 else (x,y,m+(m-b)*c))
        rows.append(row)
    _body(g,skin,rows,cap=True)

    for side in SIDES:
        # Almond-shaped whites follow the curvature of the orbital socket.
        cx = side*(32.5 if male else 32)
        scale = .84 if male else 1
        def eye(t,h):
            x = cx+17*t
            y = side*1.5*t + (.9+h*7.0)*scale*(1-.97*t*t)
            return front(x,y,1.6+3*(1-t*t)*(1-h*h))
        _body(g,WHITE,[[eye(i/10-1,j/3-1) for i in range(21)]
                       for j in range(7)],False)
        pupil = front(cx,-.2,5.1)
        _oval(g,BLACK,pupil,(6.6*scale,6.9*scale,1.8),14)
        _oval(g,'NPCIris' if who==2 else 'NPCHazel',add(pupil,(0,-.8,1.2)),
              (5.4*scale,5.6*scale,1.4))
        _oval(g,BLACK,add(pupil,(0,.6,2)),(3.65*scale,4.35*scale,1.1))
        _dot(g,'NPCSpark',add(pupil,(-1.9,2,3.1)),1.54)
        _dot(g,'NPCSpark',add(pupil,(2,-2.4,2.7)),.72)
        _tube(g,BLACK,[(*eye(t*side,1),r) for t,r in
                       [(-1,.35),(-.7,.96),(-.3,1.26),(0,1.42),(.48,1.64),(.8,1.28),(1,.58)]],6)
        _line(g,'NPCEar',[eye(t*side,-1) for t in (.05,.39,.66,.9,1)],.59)
        if not male:
            _tube(g,BLACK,[(*eye(side*.68,1),1.25),(*eye(side*.91,1),1.52),
                           (*front(side*54,4,1.4),.15)],6)
        tilt = (1, -3, 0)[who]
        _tube(g,hair,[(*front(side*x,y+tilt,1.2),r*(1.34 if male else 1))
                      for x,y,r in [(14,18,1.05),(22,20,2.55),(34,22,2.6),(42,22,1.93),(53,16,.47)]])
        _tube(g,'NPCEar',[(*front(side*x,y,.9),r) for x,y,r in
                         [(6,-41,.3),(9,-41,1.25),(12,-40,.75),(13,-39,.28)]],6)
        ex = side*75*width
        _oval(g,skin,(ex,-15,2),(12,23,18))
        _oval(g,'NPCEar',(ex+side*7,-12,7),(6,15,12))
        _line(g,skin,[(ex+side*9,-19,12),(ex+side*13,-11,11),
                      (ex+side*12,-4,9),(ex+side*9,-1,-1)],2.3)
        if not male:
            _dot(g,GOLD,(ex+side*4,-32,13),3.7)
            if who==2:
                _line(g,GOLD,[(ex+8*cos(tau*k/15),-43+11*sin(tau*k/15),14)
                              for k in range(16)],1.26)
    # The upper and lower lips meet on a shallow smile.
    def mouth(u,v):
        x = u*(24 if male else 22)
        arch = (2.1 if male else 4.1)*u*u
        seam = -62 + arch
        lift = (5.-1.7*exp(-(u/.2)**2)) if v>0 else 5.7
        return front(x,seam+v*lift*(1.-.96*u*u),1.12+(1-u*u)*(1.3+1.6*sin(abs(v)*pi)))
    _body(g,'NPCLip' if who!=2 else 'NPCRose',[[mouth(i/12-1,j/3-1) for i in range(25)]
                                               for j in range(7)],False)
    _line(g,'NPCWine',[mouth(i/8-1,0) for i in range(17)],.97)
    if male:
        for side in SIDES:
            rim=[]
            for j in range(29):
                t = tau*j/28
                dx = cos(t)
                dy = sin(t)
                x = side*34 + 22*dx*(1+.18*dy)
                rim.append((x,15.7*dy-.9,104-.0038*x*x))
            _line(g,BLACK,rim,1.45)
            _line(g,BLACK,[(side*56,5,92),(side*70,5,69),(side*81,4,12),(side*84,-4,-11)],1.68)
        _line(g,BLACK,[(-13,4,103),(-6,7,104),(6,7,104),(13,4,103)],1.5)


def _logo(g,x,y,z,size):
    _oval(g,'NPCRed',(x-.35*size,y-.13*size,z),(.15*size,.15*size,2))
    for offset in (-.11,.20):
        _line(g,'NPCOrange',[(x+size*(offset-.1),y+.24*size,z),
                             (x+size*(offset+.095),y-.24*size,z)],.089*size,10)


def _hair(g,who):
    color, strand = HAIR[who],LOCK[who]
    # The hairline climbs at the temples. The bob continues below the jaw.
    rows=[]
    for j in range(15):
        row=[]
        for i in range(44):
            a = tau*i/44
            c = cos(a)
            lo = -1.02+1.57*max(0,min(1,(c+.08)/1.08)) if who==2 else -.71+.49*exp(-((c-.06)/.43)**2)+1.08*max(0,c)
            t = lo+(pi*.5-.012-lo)*j/14
            r = cos(t)**.72 if t>=0 else (1-.17*t if who==2 else 1+.08*t)
            x = (87+who*2+1.5*sin(18*a))*r*sin(a)
            y = 10+(118 if who==1 else 112)*sin(t)
            z = -6+116*cos(a)*r
            row.append((x,y,z))
        rows.append(row)
    # Turn the hairline into the scalp at the temples.
    edge = [(x*.64,y+11,z*.57) for x,y,z in rows[0]]
    _body(g,color,[edge]+rows,cap=True)
    if who==0:
        _oval(g,color,(0,53,-106),(56,60,54),18,10)
        _oval(g,'NPCForest',(0,47,-98),(53,44,31),18)
        for k in range(-2,3):
            _tube(g,strand,[(k*13,12,-133,2),(k*15,45,-155,5),
                            (k*14,81,-149,6),(k*10,107,-111,2)])
        for s in SIDES:
            for i in range(4):
                _tube(g,strand if i==1 else color,
                      [(0,107-i*4,50,5),(s*58,79-i*5,66,8),
                       (s*(76+i),50-i*7,33,8),(s*81,42-i*10,-24,7),
                       (s*42,50-i*7,-94,4)])
            _tube(g,color,[(s*58,61,73,11),(s*68,35,57,9),(s*74,8,39,4),(s*72,-15,33,.6)])
        # Soft canvas visor with a pitched bill and contrast-bound edge.
        _loft(g,'NPCForest',[(0,28,-1,94,115),(0,34,-1,96,118),
                              (0,59,-1,96,118),(0,65,-1,93,115)],36)
        _loft(g,'NPCPolo',[(0,32,-1,97,119),(0,61,-1,97,119)],36)
        _oval(g,'NPCForest',(0,29,100),(93,5.5,73),30,6)
        _line(g,'NPCGreen',[(88*sin(i*pi/26),30,100+72*cos(i*pi/26))
                             for i in range(-13,14)],1.26)
        _logo(g,0,47,118,33)
    elif who==1:
        for i in range(12):
            q = i/11
            start = -44+89*q
            crest = 113+6*sin(pi*q*1.35)
            end = (start*.92+18, 30+abs(q-.2)*39, 104-31*q*q)
            _tube(g,strand if i%4==0 else color,
                  [(start*.76,94,-64,8),(start*.98,crest,-19,16),
                   (start*1.14,109,47,19),(start*1.16-4,88,79-20*q,17),
                   (start*.92+5,57+16*q,103-27*q*q,12),(*end,.7)],10)
        for s in SIDES:
            for i in range(6):
                _tube(g,strand if i==3 else color,
                      [(s*43,92,48-i*16,9),(s*(71+i),66,52-i*18,16),
                       (s*84,42,38-i*16,7),(s*81,13+i*3,32-i*17,.7)])
    else:
        for s in SIDES:
            for j in range(9):
                a = .71+j*.27
                x = s*93*sin(a)
                z = 116*cos(a)-4
                _tube(g,strand if j in (2,6) else color,
                      [(-19,99,-29,10),(x*.4-17,113,z*.46,14),
                       (x*.79-6,80,z*.83,18),(x*.91,38,z*.93,16),
                       (x,2,z,12),(x*1.04,-56,z-5,15),(x*.95,-101+7*cos(j),z+3,10),
                       (x*1.1,-124+12*sin(j*2.7),z+14,.9)],9)
            _tube(g,color,[(-16,102,39,9),(-18+s*19,87,71,16),(s*47,55,80,17),
                           (s*61,24,71,10),(s*66,-13,61,6),(s*61,-46,68,.4)])
        for i in range(3):
            _tube(g,strand if i==2 else color,[(-15,102,52,10),(-23+i*6,79,85,11),
                  (9+i*9,62+i*7,100-i*4,11),(45+i*6,42+i*4,83-i*5,6),(61+i*4,25,61-i*9,1)])


def _head(g,k):
    _face(g,k)
    _hair(g,k)
    yaw = (.05,-.18,.18)[k]
    nod = (.046,.21,.045)[k]
    def pose(p):
        x,y,z = p
        y,z = y*cos(nod)-z*sin(nod),z*cos(nod)+y*sin(nod)
        return x*cos(yaw)+z*sin(yaw),y,z*cos(yaw)-x*sin(yaw)
    for p,n,uv,f in g.groups[g.name].values():
        center = (0,EYES[k]*.001,(.012,.045,.009)[k])
        p[:] = [add(pose(q),center) for q in p]
        n[:] = [pose(q) for q in n]


def _neck(g,k):
    h = EYES[k]
    w = 62 if k==1 else 54
    _loft(g,SKIN[k],[(0,h-183,0,w*1.27,w*1.22),(0,h-129,0,w,w),
                      (0,h-97,9,w*.95,w),(0,h-51,18,w*1.05,w*1.03)])


def _leg(g,k,s):
    pants = PANTS[k]
    trim = ('NPCBoot','NPCNavy','NPCBoot')[k]
    shoe = ('NPCBoot','NPCLace','NPCBoot')[k]
    hip = (859,924,896)[k]
    px = (107,128,95)[k]*s
    pz = (21,-57,46)[k]*s
    w = (54,62,49)[k]
    leg = [(px,104,pz,w-3,w-7),(px,117,pz,w+2,w),
           (px+s*2,139,pz+4,w-2,w),(px,161,pz+3,w+4,w+6),(px,188,pz,w,w),
           (px,270,pz*.9-12,w+6,w+10),(px,346,pz*.84-6,w+10,w+14),
           (px,hip*.44,pz*.78+10,w+6,w+6),(px,hip*.47,pz*.66+16,w+5,w+13),
           (px*.87+s*13,hip*.5,pz*.61+15,w+10,w+13),(px*.62+s*38,hip*.53,pz*.56+18,w+6,w+15),
           (px*.22+s*76,hip*.63,pz*.45+9,w+8,w+17),(s*76,hip*.76,pz*.21,70,88),
           (s*69,hip*.9,pz*.17,75,90),(s*65,hip+42,0,74,90)]
    _loft(g,pants,leg,20,2.1)
    _line(g,'NPCStitch' if k==1 else trim,[(x+s*w,y,z-4) for x,y,z,w,d in leg],1.2)
    _loft(g,trim,[(px,104,pz,w+1,w+1),(px,121,pz,w+3,w+1)],18)
    # Built-up heel, curved toe, stitched vamp and five pairs of eyelets.
    def foot(q):
        x,y,z = q
        return px+x+s*z*.13,y,pz+z
    start = {m:len(batch[0]) for m,batch in g.groups[g.name].items()}
    _loft(g,'NPCSole' if k!=2 else BLACK,[(0,0,42,50,133),(0,7,42,57,139),
                                          (0,24,42,58,139)],24)
    _loft(g,shoe,[(0,22,42,56,138),(0,38,44,57,136),(0,51,43,54,132),
                  (0,62,27,51,113),(0,79,7,48,90),(0,102,-5,48,73),(0,130,-6,51,65)],24)
    if k==2:
        _loft(g,trim,[(0,97,-4,52,72),(0,164,-6,54,68)],18)
        _loft(g,'NPCBag',[(0,126,-6,55,71),(0,144,-6,55,71)],18)
        _box(g,GOLD,(s*56,135,-6),(4,16,24),2)
    else:
        for j in range(5):
            y = 64+j*7.7
            z = 134-j*11.7
            _line(g,'NPCLace', [(-26,y-3,z-11),(0,y+1,z),(26,y+1,z-19)],2.8)
        _line(g,trim,[(-43,40,111),(-7,48,160),(42,45,115)],2.1)
        _line(g,trim,[(s*57,35,51),(s*53,51,7),(s*45,68,-31)],6)
    for m,(p,n,uv,f) in g.groups[g.name].items():
        first = start.get(m,0)
        p[first:] = [mul(foot(mul(q,1000)),.001) for q in p[first:]]
        n[first:] = [unit((x,y,z-.13*s*x)) for x,y,z in n[first:]]


def _torso(g,k):
    top,trim = TOP[k], TRIM[k]
    # Shoulder y, fitted chest radius, fabric ease at the waist, jacket hem.
    h = EYES[k]-168
    bumps = (
        [(765,155,108),(780,168,122),(850,171,126),(901,163,118),
         (923,166,121),(951,152,112),(965,156,117),(996,147,107),
         (1060,138,101),(1130,149,109),(1186,160,119),(1232,164,124),(1279,169,114)],
        [(877,159,113),(896,177,119),(947,182,121),(965,194,139),
         (979,186,133),(991,186,137),(1030,198,134),(1065,190,130),
         (1100,188,135),(1150,177,125),(1230,178,132),(1300,196,141),
         (1362,202,137),(1404,201,131)],
        [(652,208,156),(673,210,157),(750,201,148),(840,195,139),
         (910,182,127),(990,156,115),(1020,159,121),(1040,159,118),
         (1080,152,109),(1170,161,123),(1242,170,134),(1310,175,125)]
    )[k]
    profile = bumps+[(h-57,209 if k==1 else 185,108),
                     (h-25,210 if k==1 else 181,91),(h-10,149,76),
                     (h,96,72),(h+7,68,65)]
    _loft(g,top,[(0,y,0,w,d) for y,w,d in profile],36,2.1)
    def cloth(x,y,offset=5):
        w,d = _profile(y,profile)
        return (x,y,offset+d*sqrt(max(.02,1-(x/w)**2)))

    for s in SIDES:
        _tube(g,trim,[(*cloth(s*x,y),r) for x,y,r in
                      [(101,1017,3),(121,996,7),(151,955,7),(157,944,3)]])
        _line(g,'NPCStitch', [cloth(s*x,y,9) for x,y in [(96,1018),(120,988),(151,947)]],1.)
    # Narrow bonded facings, cuffs and a knit inset collar.
    if k==0:
        _loft(g,trim,[(0,h-4,2,86,79),(0,h+28,2,72,76)])
        _line(g,'NPCGreen',[(82*sin(a*.25),h+9,76*cos(a*.25)) for a in range(27)],2.8)
        _loft(g,'NPCApron',[(0,699,4,185,139),(0,718,4,183,138),(0,843,0,180,136),
                             (0,916,0,175,132),(0,985,0,155,127)],28)
        _loft(g,trim,[(0,954,0,161,132),(0,987,0,158,129)])
        _body(g,'NPCApron',[[cloth(i*w/8,y,10) for i in range(-8,9)]
                             for y,w in [(963,126),(991,126),(1060,114),(1130,106),
                                          (1186,99),(1232,94),(1267,89)]],False)
        _line(g,'NPCGreen',[cloth(11*i,1266,11) for i in range(-8,9)],2.2)
        for s in SIDES:
            _line(g,'NPCApron',[cloth(s*77,y,5) for y in (1264,1305,h-25,h-10)]
                  +[(s*75,h-4,10),(s*78,h-17,-68),(s*62,h-96,-112),(s*32,h-144,-121),(0,h-205,-100)],10,8)
            _dot(g,GOLD,cloth(s*77,1252,11),5)
        _logo(g,-43,1216,132,54)
        _box(g,'NPCApron',(44,1213,124),(67,27,19),2)
        _box(g,WHITE,(44,1213,135),(69,29,6),2)
        for i in range(5):
            _box(g,trim,(24+i*9,1215,138),(6,9,2),0)
        _box(g,'NPCGreen',(43,1205,138),(39,2,2),0)
        _line(g,'NPCGreen',[cloth(0,y) for y in (1269,1303,1348,1372)],4)
        for j in range(2):
            _dot(g,WHITE,cloth(0,1287+34*j,8),3.7)
    if k==1:
        _loft(g,trim,[(0,876,0,182,127),(0,946,0,189,129)],28)
        _loft(g,top,[(0,905,0,188,130),(0,914,0,189,131)],28)
        _loft(g,trim,[(0,h-21,0,98,95),(0,h+26,0,90,81)],24)
        _loft(g,top,[(0,h+9,0,96,89),(0,h+15,0,95,88)],24)
        _body(g,trim,[[cloth(i*(y-860)*.024,y,10) for i in range(-5,6)] for y,w,d in profile],False)
        for s in SIDES:
            _line(g,top,[cloth(s*(y-860)*.12,y,13) for y,w,d in profile],5)
            _line(g,'NPCStitch',[cloth(s*(y-860)*.12,y,18) for y,w,d in profile],1.3)
            _line(g,trim,[cloth(s*x,h+dy,6) for x,dy in [(90,-17),(131,-35),(158,-63),(193,-96)]],5)
        for y in range(999,1439,77):
            _dot(g,GOLD,cloth((y-860)*.12+18,y,6),5.4)
        # Embroidered compass on left chest.
        _oval(g,'NPCNavy',(118,1319,116),(34,35,11))
        _line(g,'NPCStitch',[(118+27*cos(i*tau/24),1319+27*sin(i*tau/24),126)
                              for i in range(25)],2)
        _line(g,WHITE,[(107,1301,126),(118,1336,126),(130,1301,126)],3,7)
        _line(g,WHITE,[(112,1312,127),(126,1312,127)],2,6)
    if k==2:
        _loft(g,'NPCKnit',[(0,h-38,4,87,88),(0,h-9,4,93,90),
                            (0,h+26,4,76,77),(0,h+39,4,81,79),(0,h+44,4,75,72)])
        _loft(g,'NPCBrick',[(0,1017,0,167,128),(0,1051,0,163,125)],24)
        _box(g,GOLD,(0,1035,130),(62,36,9),4)
        _box(g,'NPCBag',(0,1035,134),(50,22,6),2)
        _line(g,'NPCBrick',[cloth(0,y,7) for y,w,d in profile if y<1060],3.7)
        for y in (722,814,906,1109,1197):
            for x in (-53,53):
                _dot(g,GOLD,cloth(x,y,6),7)
        for s in SIDES:
            lapels = [(8,19,1166),(21,85,1242),(43,118,1310),(57,92,1347),
                      (64,112,1361),(64,74,1399)]
            _body(g,'NPCBrick',[[cloth((l+(r-l)*(i if s>0 else 8-i)/8)*s,y,12)
                                 for i in range(9)] for l,r,y in lapels],False)
            _line(g,'NPCStitch',[cloth(s*r,y,13) for l,r,y in lapels],1.65)
            _line(g,'NPCBrick',[cloth(s*l,y,10) for l,r,y in lapels],3.2)
        _line(g,'NPCBag',[(95,h-7,-50),(95,h,5),(100,h-11,64),(84,1346,114),
                           (60,1311,151),(0,1244,151),(-58,1160,141),(-102,1095,111),
                           (-139,1027,85),(-168,953,74),(-186,893,46)],12)
        _line(g,'NPCBag',[(95,h-7,-50),(70,1346,-109),(11,1244,-142),
                           (-64,1140,-128),(-129,1027,-91),(-186,893,-62)],12)
        _box(g,'NPCBag',(-187,854,-14),(91,177,237),17)
        _box(g,'NPCBoot',(-221,890,-14),(36,91,224),11)
        _box(g,GOLD,(-242,856,-14),(10,32,36),4)
        _box(g,'NPCBag',(-247,856,-14),(5,18,16),2)
        _line(g,'NPCStitch',[(-237,917,-120),(-239,858,-119),(-239,851,-104),
                             (-239,851,76),(-239,857,91),(-237,919,93)],1.35)


def _finger(g,k,path):
    _tube(g,SKIN[k],path,8)
    _dot(g,SKIN[k],path[-1][:3],path[-1][3])


def _hands(g,k,s):
    skin = SKIN[k]
    if k==0:
        _oval(g,skin,(s*148,1094,317),(41,22,55))
        for i in range(4):
            x = s*(121+17*i)
            z = (414,422,419,405)[i]
            _finger(g,k,[(x,1097,342,10),(x-s*4,1092,368,9.3),
                         (x-s*9,1084,z-19,8.5),(x-s*16,1072,z,7.5)])
        _finger(g,k,[(s*123,1087,306,14),(s*97,1085,326,12),(s*88,1078,353,9)])
    elif k==1 and s<0:
        _oval(g,skin,(-211,1346,410),(29,48,53))
        _finger(g,k,[(-206,1378,427,12),(-195,1393,470,10),
                     (-185,1411,507,9),(-180,1420,532,8)])
        for i in range(3):
            y = 1356-17*i
            _finger(g,k,[(-214,y,437,11),(-209,y+5,469-4*i,10),
                         (-184,y,462-3*i,9),(-182,y-1,439,8)])
        _finger(g,k,[(-198,1357,393,17),(-170,1361,412,13),(-162,1364,451,10)])
    elif k==2 and s>0:
        x,z=129,271
        _loft(g,WHITE,[(x,1122,z,33,33),(x,1126,z,34,34),(x,1251,z,45,45)],28)
        _loft(g,'NPCForest',[(x,1140,z,37,37),(x,1217,z,43,43)],28)
        _loft(g,'NPCBoot',[(x,1247,z,47,47),(x,1252,z,48,48),
                            (x,1256,z,44,44),(x,1265,z,42,42),(x,1268,z,39,39)],28)
        _oval(g,BLACK,(x-6,1268,z+29),(9,2,4))
        _logo(g,x-5,1183,z+43,47)
        _oval(g,skin,(177,1185,249),(28,44,50))
        _finger(g,k,[(170,1208,232,13),(145,1214,224,10),(119,1214,222,9)])
        for i in range(4):
            y = 1209-i*17
            _finger(g,k,[(185,y,271,10),(177,y+1,289,9),
                         (159,y+3,308-i,8),(147+2*i,y+4,312-i,7)])
    else:
        x,y,z = (245,940,83) if k==1 else (-303,881,89)
        _oval(g,skin,(x,y,z),(25,55,42))
        for i in range(4):
            offset = z+25-16*i
            h = y-(100,108,104,89)[i]
            _finger(g,k,[(x,y-26,offset,10),(x-s*3,h+37,offset,9.2),
                         (x-s*11,h+14,offset+4,8.2),(x-s*24,h,offset+7,7.)])
        _finger(g,k,[(x,y+10,z+26,14),(x-s*9,y-11,z+48,12),(x-s*16,y-37,z+59,9)])


def _arm(g,k,s):
    h = EYES[k]-231
    a = (s*(182 if k!=1 else 207),h,-2)
    if k==0:
        elbow,wrist = (s*245,1080,35),(s*162,1096,285)
    elif k==1:
        elbow,wrist = ((-271,1216,145),(-214,1324,386)) if s<0 else ((281,1230,-29),(246,978,77))
    else:
        elbow,wrist = ((-269,1136,19),(-302,922,80)) if s<0 else ((251,1125,3),(191,1163,224))
    def lerp(start,end,t):
        return add(start,mul(sub(end,start),t))
    def pt(t):
        return lerp(a,elbow,t) if t<1 else lerp(elbow,wrist,t-1)
    def path(seq):
        return [(*pt(t),r) for t,r in seq]
    shoulder = [(-.193,1),(-.163,33),(-.12,52),(-.05,65),(.07,68),
                (.26,66),(.33,64),(.376,66),(.44,62)]
    if not k:
        _tube(g,TOP[k],path(shoulder+[(.62,61),(.677,59)]),18)
        _tube(g,TRIM[k],path([(.624,63),(.69,62)]),18)
        _tube(g,'NPCGreen',path([(.64,64),(.655,64)]),18)
        _tube(g,SKIN[k],path([(.62,51),(.77,47),(.92,41),(1,41),(1.15,44),
                                (1.33,46),(1.56,39),(1.8,31),(2,25)]),18)
    else:
        bulk = 5 if k==1 else 1
        rest = [(.62,59),(.74,58),(.79,63),(.87,56),(.92,58),
                (1,58),(1.12,61),(1.24,56),(1.42,57),(1.61,52),
                (1.74,46),(1.8,51),(1.85,47),(1.92,44)]
        _tube(g,TOP[k],path([(t,r+bulk) for t,r in shoulder+rest]),18)
        _tube(g,TRIM[k],path([(1.89,47+bulk),(1.97,44+bulk),(2.,42)]),18)
        _tube(g,'NPCStitch',path([(1.932,49+bulk),(1.945,49+bulk)]),18)
        if k==1:
            _tube(g,'NPCNavy',path([(.3,73),(.45,70)]),18)
            _tube(g,'NPCJacket',path([(.35,74),(.393,73)]),18)
        else:
            _dot(g,GOLD,add(pt(1.94),(s*45,0,0)),7)
    _hands(g,k,s)


def diners(g):
    _colors(g)
    for k,name in enumerate(('Cashier','Guest','Visitor')):
        g.group(name+'Face')
        _head(g,k)
        g.group(name)
        _neck(g,k)
        _torso(g,k)
        for side in SIDES:
            _leg(g,k,side)
            _arm(g,k,side)
