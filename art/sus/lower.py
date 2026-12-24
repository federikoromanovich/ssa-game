"""Tailored lower garments for Sus. Pattern dimensions and seams in millimetres."""
from math import sin, cos, pi, exp, sqrt, copysign
from bisect import bisect_right

# Height above the floor, lateral and sagittal centres, transverse and depth radii.
SECTIONS = [
    (135,130, 0,48,54), (170,130, 1,53,58), (192,129, 1,57,62),
    (208,129, 1,57,60), (222,129, 1,53,60), (246,129, 0,56,60),
    (277,128,-1,50,57), (310,127,-2,49,56), (359,125,-6,53,62),
    (401,124,-4,57,66), (452,121, 3,56,63), (480,118,11,54,60),
    (511,116,17,56,62), (532,115,19,58,66), (563,114,17,58,67),
    (598,111,12,60,70), (651,107, 6,65,78), (717,100, 2,73,86),
    (772, 94,-2,77,91), (812, 89,-5,83,98), (830, 86,-6,86,101),
    (860, 84,-8,86,105), (884, 81,-8,85,106), (923, 80,-6,82,106),
    (954, 78,-5,81,106), (997, 77,-4,75,102),
]
HEIGHTS = [r[0] for r in SECTIONS]

def smooth(t):
    t = min(1., max(0., t))
    return t*t*(3-2*t)

def blend(a,b,t):
    return a+(b-a)*t

def stance(x,y,z):
    """Relaxed stance in metres. Shift the pelvis over the supporting leg."""
    pelvis=smooth((y-.24)/.63)*(1-smooth((y-.91)/.57))
    ribs=smooth((y-1.02)/.30)*(1-smooth((y-1.32)/.16))
    turn=.038*pelvis-.035*ribs
    return (x*cos(turn)-z*sin(turn)+.015*pelvis-.004*ribs,
            y+x*(.022*pelvis-.020*ribs),
            z*cos(turn)+x*sin(turn))

def power(x, k):
    return copysign(abs(x)**k, x)

def cut(y):
    i=max(0,min(len(SECTIONS)-2,bisect_right(HEIGHTS,y)-1))
    a,b,c,d=SECTIONS[max(0,i-1)],SECTIONS[i],SECTIONS[i+1],SECTIONS[min(len(SECTIONS)-1,i+2)]
    h=c[0]-b[0]
    t=(y-b[0])/h
    return tuple(blend(b[k],c[k],smooth(t))+t*(1-t)*h*((1-t)*(c[k]-a[k])/(c[0]-a[0])
                 -t*(d[k]-b[k])/(d[0]-b[0])) for k in (1,2,3,4))

def build(mesh, army):
    groups={}
    fabric='camo' if army else 'cotton'
    cloth='#ffffff' if army else '#3a3b42'
    trim='#e6e1d7' if army else '#2f3035'
    thread='#625e45' if army else '#525051'
    steel='#8a7960' if army else '#605951'
    leather,rubber,red='#342f2b','#1b191a','#b42630'

    def add(part,color,verts,faces,uv=None,rough=.84):
        texture=fabric if uv is not None else None
        v,f,t=groups.setdefault((part,color,texture,rough),([],[],[]))
        start=len(v)
        # Stagger the boots just enough to unload one knee. Deform all
        # garment pieces together so the seams stay on their panels.
        for x,y,z in verts:
            side=1 if x>0 else -1
            stride=1-smooth((y-226)/530)
            advance=(36 if side<0 else -35)*stride
            if side<0:
                advance+=17*exp(-((y-505)/132)**2)*smooth((y-230)/125)*(1-smooth((y-620)/132))
            v.append((x*.001,y*.001,(z+advance)*.001))
        f.extend(tuple(start+i for i in face) for face in faces)
        if uv is not None:
            t.extend(uv)

    def skin_rings(part,col,rings):
        n=len(rings[0])
        verts=[p for ring in rings for p in ring]
        f=[]
        for j in range(len(rings)-1):
            for i in range(n):
                a, b = j*n+i, j*n+(i+1) % n
                f.append((a,b,b+n,a+n))
        for ring,start,flip in [(rings[0],0,True),(rings[-1],len(verts)-n,False)]:
            p=len(verts)
            verts.append(tuple(sum(x)/n for x in zip(*ring)))
            for i in range(n):
                a,b=start+i,start+(i+1)%n
                f.append((b,a,p) if flip else (a,b,p))
        add(part,col,verts,f,rough=.55 if part in ('Upper','Toe','Eyelets','Cuff') else .84)
    def unit(v):
        size = sqrt(sum(x*x for x in v))
        return tuple(x/size for x in v)

    def cross(a, b):
        return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])

    def cord(part, col, pts, r=1.5, n=6):
        rings = []
        ref = (0., 0., 1.)
        for j, p in enumerate(pts):
            tangent = unit(tuple(b-a for a,b in zip(pts[max(0,j-1)],pts[min(len(pts)-1,j+1)])))
            if abs(sum(x*y for x,y in zip(tangent, ref))) > .96:
                ref = (1., 0., 0.) if abs(tangent[0]) < .8 else (0., 1., 0.)
            right = unit(cross(tangent,ref))
            ref = unit(cross(right,tangent))
            ring = []
            for i in range(n):
                a = 2*pi*i/n
                ring.append(tuple(x+r*(sin(a)*u+cos(a)*v) for x,u,v in zip(p,right,ref)))
            rings.append(ring)
        skin_rings(part, col, rings)

    # Deform each textile piece in its own local coordinates. The two legs
    # become left/right halves of a single seat above the inseam junction.
    for s in (-1, 1):
        def leg(y,a,off=0):
            cx,cz,w,d=cut(y)
            p=smooth((y-830)/64)
            if army:
                q=(1-smooth((y-685)/145))*smooth((y-205)/38)
                w+=11*q
                d+=9*q
            c,b=cos(a),sin(a)
            # Directional creasing at the ankle and behind the knee.
            def hill(y0,width):
                u=(y-y0)/width
                return exp(-u*u) if abs(u)<3 else 0
            fold=0
            for line,tilt,skew,amp,scale in (
                (203,13,-24,5,8),(233,19,8,7.4,11),(256,-22,11,6.6,10),
                (283,14,9,4.7,9),(321,-21,-19,3.8,11),(452,22,18,4,11),
                (480,-14, 6,5,12),(512,25,-20,4,9),(553,-25,-14,6,9),
                (583,22,19,5.5,13),(629,19,-6,3,11),(760,-17,9,3,10),
                (804,26,8,4,10),(833,30,-15,3.4,11),(878,-21,23,3,14)):
                if abs(line-y)>100: continue
                centre=line+tilt*b+skew*c+5*sin(2*a+.021*y+s)+3*s
                factor=1-.71*max(0,c) if 477<line<562 else 1
                fold+=amp*factor*(hill(centre,scale)-.62*hill(centre+scale*1.35,scale*.86))
            fold+=(1.2*sin(8*a+.009*y+s)+.85*cos(5*a-.021*y)+.72*sin(11*a+.02*y))
            fold*=1-.66*smooth((y-780)/68)
            fold*=.33+.67*smooth((y-(208 if army else 160))/30)
            fold*=1-smooth((y-789)/41)*smooth((-b-.7)/.3)
            fold+=off
            x=cx+(w+fold)*power(b,.95)
            z=cz+(d+fold)*power(c,.94)
            # At the fork the two inner edges share exactly one point.
            half=(a+pi*.5)*.5
            edge=smooth((y-776)/54)*smooth((-b-.4)/.6)
            x-=edge*(cx-w-fold)
            x=blend(x,(cx+w+fold)*power(sin(half),.92),p)
            z=blend(z,cz+(d+fold+3)*power(cos(half),.81),p)
            waist=1-.042*smooth((y-778)/77)
            tuck=1-.055*(1-smooth((y-(212 if army else 165))/20))
            return s*(cx+(x-cx)*tuck)*waist,y,z*waist*tuck

        def patch(name,color,n,m,fn,tile):
            v=[];tc=[];f=[]
            for j in range(m+1):
                for i in range(n+1):
                    u=i/n;t=j/m
                    v.append(fn(u,t))
                    tc.append(tile(u,t))
                    if i*j:
                        k=len(v)-1
                        q=(k-n-2,k-n-1,k,k-1)
                        f.append(q if s>0 else q[::-1])
            add(name,color,v,f,tc)

        # The cut is opened on the inside, never down the front of a thigh.
        ys=sorted(set(range(135,941,6))|set(range(161,299,6))|set(range(449,594,6))|{830,860,912,954,974,997})
        def mapping(a,y):
            return ((a*77+s*83)/620, (985-y)/620)
        def panel_point(u,t):
            return leg(ys[round(t*(len(ys)-1))],(u*2-.5)*pi)
        patch('Legs',cloth,52,len(ys)-1,panel_point,
              lambda u,t:mapping((u*2-.5)*pi,ys[round(t*(len(ys)-1))]))
        for a in (1.60,1.66):
            cord('Outseam',thread,[leg(y,a,.38) for y in range(188,930,6)],.82,5)

        def applique(name,color,a0,span,y0,h,raise_by,bevel,offset,pleat=False):
            # A folded fabric patch conforms to the silhouette including its
            # seam allowance. Its edges turn back under the parent surface.
            def surface(u,t):
                k=min(1.,min(u,1-u)*18)
                l=min(1.,min(t,1-t)*h/6)
                a=a0+span*(u-.5)*(1-bevel*(abs(t-.5)*2)**8)
                y=y0+h*t+2.7*sin(a*2+s)
                edge=smooth(k)*smooth(l)
                extra=0
                if pleat:
                    extra=4.8*exp(-((u-.53)/.12)**4)-3*exp(-((u-.44)/.04)**2)
                if name=='Flaps':
                    y+=7.5*(2*u-1)**2*(1-t)
                    extra=2.2*sin(u*4*pi+.4)*(1-t)
                return leg(y,a,-1.7+(1.7+raise_by+extra)*edge)
            def tex(u,t):
                return ((u*span*78+offset)/620,(h*(1-t)+offset*.41)/620)
            patch(name,color,32,max(12,round(h/5)),surface,tex)
            def seam(u,t):
                x,y,z=surface(u,t)
                a=a0+span*(u-.5)
                return x+s*.6*sin(a),y,z+.6*cos(a)
            for u in (.072,.928):
                cord('Stitch',thread,[seam(u,.14+.72*j/16) for j in range(17)],.72,5)
            for t in (max(.085,7/h),min(.91,1-7/h)):
                cord('Stitch',thread,[seam(.072+.856*j/25,t) for j in range(26)],.7,5)
            if pleat:
                cord('Stitch',thread,[seam(.48,.085+.82*j/22) for j in range(23)],.8,5)

        if army:
            applique('Knee',trim,0,1.81,446,133,4,.21,73)
            applique('Pocket',cloth,1.24,1.38,625,148,17,.14,146,True)
            applique('Flaps',trim,1.24,1.55,731,54,24,.08,278)
        else:
            # Fine welt over the curved pocket opening, plus a brass rivet.
            points=[leg(919-75*t, .01+1.24*t,1) for t in [i/28 for i in range(29)]]
            cord('Piping',thread,points,1.5)
            x,y,z=points[-1]
            cord('Eyelets',steel,[(x,y,z),(x+3*s,y,z+1)],3.3,9)
            # Tapered rear pocket
            applique('Rear',trim,2.95,1.14,774,130,4,.22,132)
        # Work boots and two-tone civilian sneakers.
        def foot(x,y,z):
            yaw=.13+.028*s
            return s*(130+x*cos(yaw)+z*sin(yaw)),y,z*cos(yaw)-x*sin(yaw)

        def shoe(part,col,rows,k=.67):
            rings=[]
            for y,z,w,d in rows:
                ring=[]
                for i in range(44):
                    a=2*pi*i/44*s
                    t=power(cos(a),k)
                    dx=power(sin(a),k)
                    # Slightly narrower heel with a concave instep.
                    breadth=1-.12*smooth((.15-t)/.8)-.065*exp(-((t+.08)/.25)**2)
                    lift=max(0,t)**6*7*(1-smooth((y-36)/34))
                    ring.append(foot(w*dx*breadth,y+lift,z+d*t))
                rings.append(ring)
            skin_rings(part,col,rings)

        shoe('Sole',rubber,[(4,54,54,134),(6,54,58,139),(14,54,60,141),(20,54,59,141)])
        for k in range(11):
            z=-68+k*24
            if army and k==3:continue
            w=(48 if k<5 else 55)-max(0,k-8)*4-(6 if k==0 else 0)
            rise=6*max(0,(k-7)/3)**3
            rings=[]
            for y,wf in [(0,.94),(2,1.),(9,1.),(11,.94)]:
                ring=[]
                for i in range(12):
                    a=2*pi*i/12*s
                    ring.append(foot(w*wf*power(sin(a),.31),rise+y,z+8*power(cos(a),.43)))
                rings.append(ring)
            skin_rings('Sole',rubber,rings)
        shoe('Midsole',leather if army else '#ded8cc',
             [(16,54,59,141),(18,54,60,142),(30,54,60,142),(34,54,57,140)])
        shoe('Welt', '#493f34' if army else '#c3b9ab',
             [(30,54,60,141),(31,54,61,142),(34,54,61,142),(36,54,57,139)])
        shoe('Upper',leather,[(31,54,58,140),(42,54,58,140),(60,52,57,139),
                              (73,45,56,132),(85,33,54,122),(103,14,54,102),
                              (134,2,54,86),(154,0,56,78),(175,0,59,74),(180,0,56,72)])
        shoe('Toe','#413c35' if army else red,
            [(34,145,57,49),(39,146,58,50),(56,144,57,49),
             (69,140,53,46),(76,135,47,43),(80,127,39,39)],.74)
        if army:
            shoe('Cuff',leather,[(154,1,57,75),(181,0,60,75),
                (201,0,62,74),(217,0,65,74),(223,0,64,73)])
            shoe('Band',rubber,[(196,0,63,75),(204,0,64,76),
                (219,0,66,76),(223,0,64,75)])
        else:
            shoe('Band',red,[(135,1,53,86),(144,1,56,85),
                (158,0,58,79),(162,0,56,76)])
            shoe('Cuff',rubber,[(160,1,57,77),(167,1,59,77),
                (178,0,59,76),(181,0,56,74)])
        # Laces rise over the curved tongue. Alternate over/under at crosses.
        rows = [(85,158,32),(93,140,32),(101,123,31),(111,112,30),
                (123,101,29),(137,91,29),(150,84,29),(165,80,29)]
        if army:
            rows.extend([(181,79,29),(195,79,29),(208,79,29)])
        for j,(y,z,w) in enumerate(rows):
            for edge in (-1,1):
                u=edge*w
                cord('Eyelets',steel,[foot(u,y,z-15),foot(u,y,z-5)],4.7,10)
                cord('EyeletHole',rubber,[foot(u,y,z-6),foot(u,y,z-4.6)],3.3,9)
            if j:
                py,pz,pw=rows[j-1]
                for edge in (-1,1):
                    lace=[]
                    for q in range(7):
                        t=q/6
                        x=blend(edge*pw,-edge*w,t)
                        h=blend(py,y,t)+2.5*sin(t*pi)
                        depth=blend(pz,z,t)-5+(9+edge*2)*sin(t*pi)
                        lace.append(foot(x,h,depth))
                    cord('Laces','#746555' if army else '#e43536',lace,2.4,7)
        for side in (-1,1):
            cord('Welt', '#493f34' if army else '#c3b9ab',
                 [foot(side*x,y,z) for x,y,z in [(51,36,128),(52,54,120),
                  (49,72,109),(47,85,96),(44,104,75),(47,109,38),(46,111,12),
                  (45,119,-12),(41,132,-48)]],1.6,6)
            cord('Stitch',thread if army else red,
                 [foot(side*x,y,z) for x,y,z in [(45,36,-38),(46,63,-29),
                  (44,88,-22),(45,118,-19),(44,145,-15),(46,168,-3)]],2.,7)
    for (part,col,texture,rough),(v,f,t) in groups.items():
        mesh('Body_'+part,col,v,f,uv=t or None,rough=rough,texture=texture)
