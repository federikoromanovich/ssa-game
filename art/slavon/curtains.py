"""Slavon's side-swept curtain cut. Lengths in the shared head design space."""
from math import acos, atan2, cos, exp, hypot, pi, sin, sqrt, tau
from random import Random
from head import world, profile, skull, smooth_rows


def fade(t):
    t = min(1., max(0., t))
    return t*t*(3-2*t)


def unit(p):
    scale = sqrt(sum(x*x for x in p)) or 1
    return tuple(x/scale for x in p)


def comb(path):
    """Fair the centreline and smoothly transport each strand's width."""
    # Avoid a tight hook where a swept temple curl changes direction. Cut
    # back the turnaround until the last two tangents agree.
    for j in range(len(path)-3,int(len(path)*.70),-1):
        a = path[j-1][0]
        b = path[j][0]
        c = path[j+1][0]
        d = unit(tuple(y-x for x,y in zip(a,b)))
        e = unit(tuple(y-x for x,y in zip(b,c)))
        if sum(x*y for x,y in zip(d,e))<.42:
            path = path[:j+1]
    for _ in range(2):
        middle = [(tuple((a+2*b+c)*.25 for a,b,c in zip(p,q,r)),n)
                  for (p,_),(q,n),(r,_) in zip(path,path[1:],path[2:])]
        path = [path[0],*middle,path[-1]]
    previous = None
    for j,(p,normal) in enumerate(path):
        before = path[max(j-1,0)][0]
        after = path[min(j+1,len(path)-1)][0]
        tangent = unit(tuple(b-a for a,b in zip(before,after)))
        x,y,z = tangent
        i,k,l = normal
        across = unit((y*l-z*k,z*i-x*l,x*k-y*i))
        if previous is not None:
            dot = sum(a*b for a,b in zip(previous,tangent))
            transported = unit(tuple(a-dot*b for a,b in zip(previous,tangent)))
            across = unit(tuple(.59*a+.41*b for a,b in zip(transported,across)))
        previous = across
        # A strip wider than its local bend radius folds across itself.
        dx = tuple(b-a for a,b in zip(before,p))
        dz = tuple(b-a for a,b in zip(p,after))
        turn = sum(abs(a-b) for a,b in zip(unit(dx),unit(dz)))
        limit = .63*sqrt(sum((a+b)**2 for a,b in zip(dx,dz)))/max(.001,turn)
        yield p,normal,across,limit


def rim(a):
    # The gap above the bridge is offset. On the left a wave almost
    # reaches the eyebrow. At the temples the cut lifts off the ears.
    u = abs(a)
    if a < 0:
        fringe = 100+147*fade(u/.33)+15*fade((u-.35)/.4)
    else:
        fringe = 77+127*fade(u/.39)+73*fade((u-.44)/.41)
    h = fringe+(339-fringe)*fade((u-.61)/.68)
    h += 58*fade((u-1.76)/.98)
    h += (9*sin(7*a+.6)+7*cos(12*a)+4*sin(5*a))*fade((pi-u)/.26)*fade(u/.6)
    return acos((231-h)/196)


def surface(u,v):
    # Polar coordinates about the crown avoid a seam along the part.
    a,b = atan2(u,v), hypot(u,v)
    f = b / rim(a)
    y = 35+196*(1-cos(b))
    # Continue smoothly past the frontal hairline, bridging over the brows.
    x,_,z = skull(a,y,profile(y))
    w = fade(cos(a))
    side = sin(a)**2
    n = unit((sin(a)*sin(b), -cos(b), .87*cos(a)*sin(b)))
    crown = exp(-1.16*b*b)
    wave = exp(-((v-.85)/.67)**2)
    part = exp(-(u/(.103+.04*wave))**2 - ((v-.52)/1.19)**4)
    volume = 19 + 5*crown + 4*wave + side*11*fade(b)
    volume += 7*w*fade(b/.96)
    volume -= 4*part
    volume += (2.6*sin(6*u-2*v)+2*cos(8*v+2*u))*fade(b/.6)
    volume *= 1-.35*fade((f-.79)/.32)
    flare = side*fade((1+cos(a))/.72)*fade((f-.65)/.4)
    # Part falls to the wearer's left and gradually fans out. Curl the
    # tips in the lateral direction where each temple meets the sideburn.
    x += (37*wave + 14*exp(-v*v))*(1-side*fade(b))**2
    x += sin(a)*(9*fade((f-.54)/.49)*w + 26*flare)
    x += 7*fade((f-.28)/.56)*sin(a*4+v) + 5*sin(3*v+u)*wave
    x += sin(a)*5*sin(6*a+3*b)*fade(b)
    z += 10*w*fade((f-.43)/.48)
    return (x+n[0]*volume,y+n[1]*volume,z+n[2]*volume),n


def build(mesh):
    rng = Random(410782)
    rand = rng.uniform
    # Distinct albedos retain variation when a viewer ignores vertex colors.
    swatches = ['#785739','#946c47','#a77c51','#b68b5c']
    batches = [([],[],[],[]) for _ in swatches]

    def add(batch,p,shade,warm=1.):
        batch[0].append(world(*p))
        batch[2].append(tuple(min(1.,max(.004,k*shade)) for k in (warm,1.,1./warm)))

    # The underside of the fringe curls into the scalp. It turns back at
    # the outer boundary and tucks in above the natural hairline.
    base = ([],[],[])
    n,m = 132,43
    add(base,surface(0,0)[0],.65)
    for j in range(1,m+10):
        for i in range(n):
            a = tau*i/n-pi
            t = min(1,j/m)
            h = max(0,(j-m)/9)
            b = (t-.23*h)*rim(a)*(1-(.11+.111*sin(a)**2)*fade((t-.36)/.64))
            p,normal = surface(b*sin(a),b*cos(a))
            pos = tuple(x-q*(83*h+12*t+18*t**3) for x,q in zip(p,normal))
            add(base,pos,(.74+.061*sin(a*22+5*t)*t-.11*t*t)*(1-.65*h))
            k = 1+(j-1)*n+i
            l = 1+(j-1)*n+(i+1)%n
            base[1].append((0,k,l) if j==1 else (k-n,k,l,l-n))
    mesh('Lock_Underlayer','#5f4534',base[0],base[1],rough=.87,colors=base[2])

    def lock(a, layer):
        s = 1 if a>0 else -1
        frontal = fade((cos(a)+.11)/1.11)
        end = rim(a)
        u0 = rand(-.069,.069)+s*.008
        v0 = .82 - 1.65*abs(a)/pi + rand(-.12,.12)
        if layer == 1:
            u0 += s*rand(.12,.33)
            v0 += .035
        w = rand(12,21)*(1-.29*fade((1.1-abs(a))/.65))
        bulge = rand(6,14) + 2.3*layer + 2*frontal
        sweep = rand(.06,.22)
        phase = rand(-pi,pi)
        # One broad lock, narrower ridges and separate tapered fibres.
        flutter = rand(-17,21) + 12*sin(9*a+1)
        flip = rand(16,49) if layer else rand(2,34)
        flight = rand(-12,13)
        for m in range(10):
            if m==0:
                width,lift,count,cols,tone,extra = w,bulge,26,5,1,0
            elif m<3:
                width,lift,count,cols = rand(3,8),bulge+rand(1,4),20,3
                tone,extra = rng.choice([1,1,2]),rand(-3,6)
            else:
                width,lift,count,cols = rand(.25,.97),bulge+rand(1,9),19,1
                tone,extra = rng.choice([0,1,1,2,2,3]),rand(-7,10)
            shift = rand(-.054,.054) if m else 0
            tip = a+shift
            span = rand(-.045,.136) if m else .028
            if layer:
                span += .032
            b = end + span
            u3,v3 = b*sin(tip),b*cos(tip)
            # Delay the lateral sweep until the lower half of the fringe.
            ctrl = (
                (u0+.46*shift,v0+shift),
                (u0+s*(.28+frontal*.024)+shift,v0+.11*frontal-.17+shift),
                (.80*u3+.20*u0+s*(sweep-.41*frontal),.76*v3+.24*v0+.15*frontal+shift),
                (u3,v3))
            # Shape each brow with its own guide. The broad left-hand wave
            # turns sideways above the lid, the right tucks into the temple.
            r = fade((abs(tip)-.04)/.89)
            roll = flutter*.40 + span*126
            if s<0:
                guide = [(29+shift*90,19,53), (24-63*r,37,146-27*r),
                         (8-97*r,91,215-42*r), (1-129*r,149,244-65*r),
                         (-22-141*r,205-11*r,250-69*r),
                         (-63-141*r,243-12*r+roll*.54,236-79*r),
                         (-104-133*r+flight,251-33*r+roll,220-110*r)]
                guide_weight = fade((1.21-abs(a))/.33)
            else:
                guide = [(30+shift*90,22,55), (65+39*r,40,130-20*r),
                         (74+62*r,81,192-34*r), (70+92*r,129,220-61*r),
                         (81+97*r,180+34*r,224-68*r),
                         (103+69*r,213+75*r+roll*.52,212-54*r),
                         (121+19*r+flight*.5,231+85*r+roll,174-31*r)]
                guide_weight = fade((1.18-a)/.38)
            if layer == 3:
                # Shorter temple layers fill the space under the two
                # curtains, stopping on the upper edge of the ear.
                r=fade((abs(a)-.74)/1.01)
                end_x=175+57*r+11*sin(a*13)+extra
                guide=[(36,24,52),(s*(90+r*32),79,143-111*r),
                       (s*(137+56*r),146,179-143*r),(s*(150+59*r),207,168-169*r),
                       (s*(154+61*r),256,155-184*r),
                       (s*(168+55*r),298+roll*.41,125-170*r),
                       (s*end_x,315+roll*.76+10*sin(7*a),100-163*r)]
                guide_weight=1.
            path = []
            for j in range(count+1):
                t = j/count
                blend = ((1-t)**3,3*t*(1-t)**2,3*t*t*(1-t),t**3)
                u,v = (sum(c[k]*f for c,f in zip(ctrl,blend)) for k in (0,1))
                p,normal = surface(u,v)
                out = sin(pi*t)**.75
                d = lift*out + 2.4*sin(3*pi*t+phase)*out
                d += extra*fade((t-.75)/.25) - (1 if layer==2 else 4)*(1-fade(t/.21))
                edge = fade((t-.55)/.45)
                tip_t = fade((t-.71)/.29)
                side = fade((abs(a)-.45)/.7)*fade((2.58-abs(a))/.82)
                curl = s*side*(flip+extra+14)*fade((t-.58)/.44)
                pos = [x+q*d for x,q in zip(p,normal)]
                pos[0] += curl + (7+flight*.62)*sin(2*pi*t+phase*.3)*out
                # The wider left curtain slides across the brow. The shorter
                # right curtain bends back inward, opening up the temple.
                turn = fade((abs(a)-.24)/.28)*fade((1.32-abs(a))/.6)
                sweep_x = -42 if s<0 else -12
                pos[0] += edge*turn*(sweep_x + flutter*.46)
                pos[0] += (15 if s<0 else -8)*sin(t*pi)**2*turn
                pos[1] += edge*(1-frontal**3)*(5+flutter+3*layer) - abs(curl)*.65
                pos[1] -= side*tip_t**3*(14+flip*.58+6*sin(9*a))
                pos[2] += side*(flight*1.3-15)*edge
                pos[1] -= edge*(10*fade((abs(a)-2.01)/.62)+6*frontal)
                pos[2] += -edge*(1-frontal)*(16+flutter*.72) + flight*out
                pos[2] += edge*fade((abs(a)-2.12)/.5)*27
                pos[2] -= edge*turn*(22 if s<0 else -5)
                pos[2] += frontal*tip_t*(extra+9)
                if layer == 2:
                    pos[0] -= s*15*(1-t)**2
                    pos[2] += 10*fade(t/.28)
                if guide_weight > 0:
                    gx,gy,gz = smooth_rows(guide,t*6)
                    gx += flight*out+shift*156+8*sin(2.6*pi*t+phase)*out
                    gy += .7*flight*edge + sin(t*7+phase)*out*6
                    gz += (lift+flight*.6)*out + extra*edge + layer*3
                    if m>=3 and layer!=3:
                        gz += (8+5*sin(phase+m))*out
                        gx += 7*sin(t*9+phase+m)*out
                    if s<0 and layer!=3:
                        gz += 5*fade((t-.42)/.26)*(1.-r)
                    gnormal = unit((gx/206,(gy-217)/213,gz/238))
                    normal = unit(tuple(c+(g-c)*guide_weight for c,g in zip(normal,gnormal)))
                    pos = [c+(g-c)*guide_weight for c,g in zip(pos,(gx,gy,gz))]
                if s>0:
                    pos[0] += 8*frontal*edge*fade((.78-a)/.38)
                pos[0] += s*side*12*fade((t-.47)/.49)*(1-tip_t*.3)
                if layer==3:
                    pos[0] += s*edge*(roll*.44+extra*.65)
                    pos[1] += flight*edge*.66
                    pos[2] -= edge*(19+13*sin(a*8))
                elif abs(a)>1.24:
                    breeze = fade((abs(a)-1.24)/.28)*fade((2.72-abs(a))/.46)
                    pos[2] += breeze*(22*sin(8*a+.6)*out-(38+flight)*t**3)
                    pos[1] += breeze*(sin(7*a+1)*14-6)*edge
                if layer!=3 and s<0:
                    pos[2] -= 18*fade((pos[2]-183)/49)*fade((pos[1]-111)/107)
                if m>=3:
                    # Individual tips turn through the surface of each lock.
                    pos[0]+=6.4*edge*sin(phase+2.36*m+t*2.7)
                    pos[1]+=9.4*edge*sin(phase+1.93*m+t*4.1)
                    pos[2]+=6.1*out*sin(phase+3*m+t*3.1)
                brow = fade((144-abs(pos[0]))/21)*fade((pos[2]-114)/35)
                pos[1] -= brow * max(0., pos[1]-282)*.93
                path.append((pos,normal))
            batch = batches[tone]
            warm = rand(.97,1.04)
            depth = rand(.78,.97)
            width_uv = min(1.,width/17)
            origin = rand(0.,1.-width_uv)
            if rand(0,1)<.5:
                origin += width_uv
                width_uv *= -1
            strip = list(comb(path))
            count = len(strip)-1
            for j,(p,normal,across,limit) in enumerate(strip):
                t = j/count
                radius = width*(.22+.86*sin(pi*t)**.72)*(1-.22*t)*(1-.97*fade((t-.65)/.35))
                radius = min(radius,limit*.64)
                sheen = depth*(.64+.36*fade(t/.43)+.05*sin(t*8+phase))
                sheen *= 1-.09*fade((t-.73)/.27)
                if layer==3:
                    sheen *= .62+.24*fade(t)
                for col in range(cols+1):
                    h = 2*col/cols-1
                    bulge_h = radius*(.08-.16*h*h)
                    x,y,z = (a+radius*h*b+bulge_h*c for a,b,c in zip(p,across,normal))
                    # Preserve the measured crown after smoothing the guides.
                    pos = (x,y-2.142*fade((74-y)/64),z)
                    shade = 1-.08*h*h+.093*sin(1.63*col+phase+t*2) if cols>1 else 1.
                    add(batch,pos,sheen*shade,warm)
                    batch[3].append((origin+width_uv*col/cols,t))
                    if j and col:
                        index = len(batch[0])-1
                        batch[1].append((index-cols-2,index-1,index,index-cols-1))

    for sign in (-1,1):
        for j in range(52):
            lock(sign*(.13+(j+rand(.1,.8))/52*3.01),0)
        for j in range(26):
            lock(sign*(.32+(j+rand(.04,.89))/26*2.7),1)
        for j in range(9):
            lock(sign*(.055+(j+rand(.04,.89))/9*.64),2)
    for sign in (-1,1):
        for j in range(19):
            lock(sign*(.72+(j+rand(.1,.8))/19*1.11),3)

    def wisps(guide,number,width,tint,spread):
        # Loosely staggered lengths wrap the underlying volume. A normal
        # based on the head, not the camera, keeps these visible in profile.
        for _ in range(number):
            batch=batches[rng.choice(tint)]
            lateral,high,depth=[rand(-spread,spread) for _ in range(3)]
            phase=rand(0,tau)
            end=rand(.93,1) if width>5 else rand(.77,1)
            path=[]
            for j in range(21):
                t=j/20
                x,y,z=smooth_rows(guide,t*(len(guide)-1)*end)
                x+=lateral*(.36+t)+3.6*sin(t*8+phase)
                y+=high*t+4.5*sin(t*6+phase)
                z+=depth+5*sin(t*7+phase)
                if z>120 and y>276:
                    x+=(1 if x>0 else -1)*max(0.,132-abs(x))*fade((y-276)/9)
                path.append(((x,y,z),unit((x,(y-210)*.88,z))))
            strip=list(comb(path))
            scale=rand(.56,1.30)*width
            cols=3 if width>5 else 1
            origin=rand(0,.5)
            for j,(p,normal,across,limit) in enumerate(strip):
                t=j/(len(strip)-1)
                radius=min(limit*.58,scale*(.44+.56*sin(t*pi))*(1-.965*t**4))
                for col in range(cols+1):
                    h=col*2/cols-1
                    q=tuple(x+radius*(h*b-.16*h*h*c) for x,b,c in zip(p,across,normal))
                    add(batch,q,.68+.23*sin(t*pi)+.08*sin(t*5+phase))
                    batch[3].append((origin+min(.5,width*.065)*col/cols,t))
                    if j and col:
                        k=len(batch[0])-1
                        batch[1].append((k-cols-2,k-1,k,k-cols-1))

    # The nape grows down behind the ear, underneath the turned-out layers.
    for s in (-1,1):
        for j in range(21):
            q=j/20
            a=1.77+.90*q
            end=346+100*fade(q/.78)+8*sin(11*a)
            side=[]
            for i in range(6):
                t=i/5
                y=188+(end-188)*t
                x,_,z=skull(a+.065*t,y,profile(y))
                d=10+16*sin(t*pi)+6*t
                side.append((s*(x+d*sin(a)),y,z+d*cos(a)))
            wisps(side,1,13,[0,1,1],5)
            wisps(side,2,.56,[0,1,2],8)
    # Cross the meridian at the back. A shallow oblique fan conceals the
    # seam between the curtains even when viewed slightly from below.
    for j in range(40):
        x=4.8*(j-19.5)
        bow=12*sin(.1*x)
        guide=[(17+.13*x,13,-75),(23+.45*x,56,-170),
               (11+.74*x,124,-234+.003*x*x),
               (-8+x,208,-265+.003*x*x),(x+bow,301,-253+.0026*x*x),
               (x+10,373,-223+.002*x*x),
               (.95*x+2+bow,431+14*sin(.14*x),-175+.0019*x*x)]
        wisps(guide,1,14,[0,1,1,2],9)
        wisps(guide,2,.47,[0,1,2],15)
    roots=[0,1,1,2,2,3]
    wisps([(32,12,70),(21,33,157),(21,70,202),(35,114,221),(31,159,236),
           (19,209,225)],32,.48,roots,11)
    wisps([(34,13,67),(80,48,171),(92,95,214),(83,146,238),(104,199,237),
           (152,255,190)],43,.59,roots,21)
    wisps([(38,13,58),(8,46,153),(-23,93,225),(-27,174,257),(-74,234,242),
           (-143,265,215)],42,.51,roots,23)
    wisps([(18,20,90),(-44,51,172),(-84,100,203),(-138,171,210),
           (-193,216,180),(-238,208,127)],48,.61,roots,22)
    wisps([(61,24,46),(110,50,123),(147,118,166),(143,192,201),
           (159,273,190),(132,328,167)],34,.47,roots,15)
    # Fine, ungrouped hairs break up the part and the wide swept fringe.
    for guide,num in [
        ([(39,18,87),(9,45,177),(-9,113,247),(-43,201,253),(-94,260,234),(-155,266,197)],19),
        ([(32,19,77),(47,50,157),(42,94,206),(30,155,227),(15,202,223),(4,245,219)],5),
        ([(36,23,104),(69,49,188),(90,127,226),(96,182,214),(116,228,203),(143,265,185)],13)]:
        for _ in range(num):
            batch=batches[rng.choice([0,1,1,2])]
            dx,dy,dz=rand(-23,23),rand(-19,16),rand(-5,12)
            end=rand(.80,1.)
            for j in range(24):
                t=j/23
                x,y,z=smooth_rows(guide,t*5*end)
                x+=dx*t+3*sin(6*t+dy)
                y+=dy*t+4*sin(5*t+dx)
                z+=dz+4*sin(t*4+dy)
                radius=.37*(1.-.88*t**4)
                for d in [-1,1]:
                    add(batch,(x+d*radius,y+d*radius,z),.94)
                    batch[3].append((.5+.015*d,t))
                if j:
                    n=len(batch[0])
                    batch[1].append((n-4,n-3,n-1,n-2))
    for i, (vertices,faces,shades,uv) in enumerate(batches):
        mesh('Lock_Curtains_%d'%i,swatches[i],vertices,faces,rough=.79,colors=shades,
             uv=uv,texture='strands')
