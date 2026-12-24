"""Tailored upper-body surfaces, model space Y up, local pattern in mm."""
from math import sin,cos,pi,tau,exp,sqrt,asin,atan2
from head import ease, mix, smooth_rows
import hands, lower


def g(t,w):
    return exp(-(t/w)**2)


def grid(mesh,name,color,fn,n,m,sign=1,texture=None):
    verts=[];uv=[];faces=[];shades=[]
    for j in range(m+1):
        for i in range(n+1):
            p,st,shade=fn(i/n,j/m)
            verts.append(tuple(a*.001 for a in p))
            uv.append((st[0]/620,st[1]/620))
            shades.append((max(.1,min(1.,shade)),)*3)
            if i*j:
                k=len(verts)-1
                face=k-n-2,k-n-1,k,k-1
                faces.append(face if sign==1 else face[::-1])
    mesh('Body_'+name,color,verts,faces,uv if texture else None,texture=texture,colors=shades)


def seam(mesh,pts,color,r=.7,n=5):
    verts=[];q=[]
    def unit(v):
        l=sqrt(sum(k*k for k in v)) or 1
        return [k/l for k in v]
    def cross(a,b):
        return [a[1]*b[2]-a[2]*b[1],a[2]*b[0]-a[0]*b[2],a[0]*b[1]-a[1]*b[0]]
    axis=[0,0,1]
    for j,pos in enumerate(pts):
        d=unit([x-y for x,y in zip(pts[min(j+1,len(pts)-1)],pts[max(j-1,0)])])
        if j==0 and abs(d[2])>.94:axis=[0,1,0]
        u=unit(cross(axis,d))
        axis=unit(cross(d,u))
        for i in range(n):
            t=tau*i/n
            verts.append(tuple(.001*(x+r*(a*cos(t)+b*sin(t))) for x,a,b in zip(pos,u,axis)))
            if j:
                k=j*n+i;b=j*n+(i+1)%n
                q.append((k-n,b-n,b,k))
    mesh('Body_Thread',color,verts,q)


def build(mesh,army):
    # Apply one gentle counter-rotation to all sewn layers and the hands.
    # Leave the neck socket and the collar exactly on the head's axis.
    emit=mesh
    def mesh(name,color,verts,faces,*args,**kwargs):
        emit(name,color,[lower.stance(*p) for p in verts],faces,*args,**kwargs)

    fabric='camo' if army else 'cotton'
    main='#ffffff' if army else '#33353b'
    dark='#58543b' if army else '#202127'
    binding='#e3decc' if army else '#292a31'
    line='#8c805b' if army else '#3f4044'
    hem=914 if army else 949
    axilla=1323
    ease_width=7 if army else 0
    # Pattern for the front/back. Both sleeve heads are sewn directly to
    # the boundary loops shared with the chest and shoulders.
    def panel(a,y,side=1,offset=0):
        u=sin(a)
        D=abs(u)
        t=max(0,(y-axilla)/(1555-axilla))
        taper=ease((y-hem)/149)
        length=ease((y-1070)/249)
        w=mix((176 if army else 170),149+ease_width,taper)+length*17
        w+=17*t+4*sin(pi*t)-2*g(y-1190,65)
        x=w*u
        neck=sqrt(max(0,1-(x/84)**2))
        high=1560-24*side*neck-30*(max(0,(abs(x)-78)/120))**1.5
        yy=y+(high-1555)*ease((t-.58)/.42)
        # Follow the rib cage and let the cloth bridge the hollow under
        # the sternum. There is less ease over the small of the back.
        d=103+ease_width+14*(1-taper)+12*g(y-1340,113)
        if side>0:
            d+=12*g(y-1094,84)+6*g(y-1370,74)*g(D-.45,.33)
        else:
            d+=7*g(y-1400,83)*g(D-.56,.34)-8*g(y-1083,92)
        # A continuous section, broadest across the shoulder blades.
        crest=ease((t-.52)/.48)
        front=d*sqrt(max(0,1-u*u))
        cap=86*sqrt(max(0,1-(2*t-1)**2)) if t else 0
        z=sqrt(((1-crest)*front**2+crest*(68*neck)**2)+cap*cap*D**2)
        h=(y-1000)/100
        # A roll of fabric has a rounded ridge and a tighter valley.
        # Pin the fronts at the placket. Gather excess at the side seams
        # above the hip, with tension radiating from each armhole.
        def crease(centre,width):
            return g(y-centre,width)-.72*g(y-centre-1.22*width,.68*width)
        folds=1.4*sin(9*a+side+1.5*h)+.85*sin(16*a+sin(h))+.6*cos(24*a+.6*h)
        waist=1004+16*u+9*side
        folds+=g(D-.66,.49)*(7*crease(waist+44*D,18)
                             +6*crease(waist+113-59*D,16)
                             +5*crease(waist+159-16*D+17*u,22))
        folds+=g(D-.77,.28)*(7*crease(1134+171*D+14*u,18)
                            +5*crease(1195+94*D-11*u,13)
                            +4*crease(1430-111*D,16))
        folds+=g(y-1205,139)*g(D-.71,.24)*3.2*sin(18*a+.036*y+side)
        folds+=g(y-hem,79)*(2.6*sin(14*a+.013*y)+1.1*cos(23*a-.021*y))
        folds*=min(1,(1555-y)/58)*(1-.76*g(x,38))*(1-D**8)
        # At the side the two pattern pieces share exactly the same fold.
        folds+=D**8*(5*crease(1044+14*u,18)+4*crease(1100-16*u,23)
                     -3*crease(1180+29*u,26))
        fold_y=(7*u+10*D**2+3*sin(a*4+side)*(1-D*D))*g(y-hem,67)
        deep=side*(z+folds*cos(a)+offset)
        bend=-11+13*(1-ease((y-1160)/260))+4*g(y-1100,100)-4*g(y-hem,78)
        shadow=.95-.29*g(y-axilla,78)*D**6-.06*g(y-hem,15)+folds*.022
        if army and side==1:
            shadow-=.22*g(abs(x)-99,67)*g(y-1260,30)+.14*g(abs(x)-26,13)
        # Offset the top panel UVs by the curved travel from chest to spine.
        # Over the shoulder a vertical projection degenerates to a line.
        top=ease((t-.36)/.64)
        tex_x=mix(a*156,x+14*u,top)
        tex_y=mix(1590-yy+z*.09,1555-y+z*.72+32,top)
        return (x+u*folds,yy+fold_y,bend+deep),(tex_x+300,tex_y),shadow

    N,M=88,36
    for side in (-1,1):
        grid(mesh,'Cloth',main,lambda u,v:panel((u-.5)*pi,mix(hem,axilla,v),side),N,76,side,fabric)
        grid(mesh,'Cloth',main,lambda u,v:panel((u-.5)*pi,mix(axilla,1555,.5-.5*cos(v*pi)),side),N,M,side,fabric)
        for k in (3,10):
            seam(mesh,[panel((i/N-.5)*pi,hem+k,side,.65)[0] for i in range(N+1)],line,.72)
        # Fold the lower edge back under the jacket so it has a thickness
        # when seen from below. The outer loop is shared with the panel.
        def turn_under(u,v):
            a=(u-.5)*pi
            (x,y,z),uv,_=panel(a,hem,side)
            inset=2.8*ease(min(1,v*3))+6*v
            return ((x-inset*sin(a),y+9*v*v-1.4*sin(pi*v),z-side*inset*cos(a)),
                    (uv[0],uv[1]+13*v),.72-.34*v)
        grid(mesh,'Hem',main,turn_under,N,5,-side,fabric)
    def radial(a,h,w,d,drop=24):
        return (w*sin(a),h-drop*cos(a),-11+d*cos(a))
    def collar(u,v):
        a=u*tau
        data=([(1545,87,76,23),(1557,85,75,22),(1568,81,73,18),(1587,78,71,12),
               (1594,77,70,10),(1596,75,68,10),(1594,72,65,10),(1573,70,64,13),
               (1550,69,62,18)] if army else
              [(1552,96,81,25),(1559,92,76,25),(1565,84,71,25),(1565,80,68,25),
               (1562,76,64,25),(1557,73,61,24),(1552,71,58,22)])
        y,w,d,drop=smooth_rows(data,v*(len(data)-1))
        # Bring the top of the stand in toward the neck. Seat the lower
        # edge of the ribbed cotton band against the neckline.
        if army:
            w-=5.5*ease(v/.46)
            d-=4.3*ease(v/.46)
            y+=1.2*sin(3*a+.4)*ease(v/.35)
        else:
            d-=5*(1-ease(v/.60))
            w-=5*(1-ease(v/.60))
            y-=1.4*cos(a)
        return radial(a,y,w,d,drop),(a*80+62,1512-y),.95-.4*ease((v-.59)/.35)
    grid(mesh,'Collar',main if army else binding,collar,120,23,1,fabric)
    for h in (.18,.44):
        seam(mesh,[collar(i/120,h)[0] for i in range(121)],line,.85)
    if army:
        # Undershirt inside the standing collar.
        grid(mesh,'Inner','#565438',lambda u,v:(radial(u*tau,1550+v*22,73-8*v,65-6*v,18),(u*465,v*20),.77),80,5,1,'cotton')

    def at_front(x,y,extra=0):
        lo,hi=-1.52,1.52
        for _ in range(12):
            b=.5*(lo+hi)
            if panel(b,y)[0][0]<x:lo=b
            else:hi=b
        pt=panel((lo+hi)*.5,y,1,extra)[0]
        return x,pt[1],pt[2]
    def box(name,p,wm,hm,thick,c,sign=1,count=28,material=fabric):
        def patch(u,v):
            x,y,z=p(u,v,-.95+(thick+.95)*ease(min(u,1-u,v*hm/wm,(1-v)*hm/wm)*wm/4))
            return (x,y,z),(u*wm+71,v*hm+37),.78+.22*ease(min(u,1-u,v,1-v)*16)
        grid(mesh,name,c,patch,count,max(8,round(hm/5)),sign,material)
        for a,b in [((.055,.10),(.945,.10)),((.055,.90),(.945,.90)),((.055,.1),(.055,.9)),((.945,.1),(.945,.9))]:
            seam(mesh,[p(mix(a[0],b[0],i/26),mix(a[1],b[1],i/26),thick+.42) for i in range(27)],line,.72)
    if army:
        def flap(u,v,lift):
            y=mix(hem+2,1555,v)
            x=36*u-16
            # Turn both long edges into the coat rather than leaving a
            # floating strip with daylight behind it in profile.
            seat=ease(min(u,1-u)/.07)*ease(v/.008)
            return at_front(x,y,seat*(5.6-.6*abs(2*u-1)**6)-.65+lift)
        grid(mesh,'Placket',binding,lambda u,v:(flap(u,v,0),(u*35,(1555-hem)*v),.97),16,148,1,fabric)
        for u in (.075,.15,.93):
            seam(mesh,[flap(u,i/148,.52) for i in range(149)],dark if u==.075 else line,.72)
        for s in (-1,1):
            def pocket(u,v,lift):
                x=s*(39+111*u-5*v)
                y=1267+146*v+u*20+max(0,u-.84)*62*(1-v)
                gusset=(2.8*sin(u*pi)+2.6*exp(-((u-.4)/.095)**2))*ease(min(v,1-v)/.09)
                return at_front(x,y,lift+gusset)
            box('Pocket',pocket,110,146,6,main,s)
            def lid(u,v,lift):
                x=s*(31+118*u)
                y=1375+44*v+20*u+abs(u-.48)*11*(1-v)
                return at_front(x,y,lift+9*ease(min(u,1-u,1-v)/.08))
            box('PocketFlap',lid,118,44,5,binding,s)
            def tab(u,v,lift):
                return at_front(s*(36+108*u),1435+24*v+13*u,1+lift)
            box('Velcro',tab,108,24,3,'#69654a',s,22,'cotton')
        # Closure, zip tape and pull follow the stand collar, front and centre.
        def zipline(h,x=0):
            p=collar(0,h)[0]
            return x,p[1],p[2]+.82
        for offset in (-4,4):
            seam(mesh,[zipline(.61*j/35,offset) for j in range(36)],dark,1.35)
        seam(mesh,[zipline(.61*j/35) for j in range(36)],'#494431',3)
        for j in range(15):
            x,y,z=zipline(.20+j*.023)
            seam(mesh,[(-2,y,z+2.5),(2,y,z+2.5)],'#a39973',.82)
        x,y,z=zipline(.49)
        seam(mesh,[(-3,y-3,z+2),(-3,y+1,z+2),(3,y+1,z+2),(3,y-3,z+2)],'#60583f',2.4)
        seam(mesh,[(-2,y,z+5),(0,y+1,z+6),(3,y-1,z+6),(4,y-15,z+12),(-2,y-15,z+12),(-2,y,z+5)],'#8b805b',1.45)
        for sx in (-1,1):
            seam(mesh,[zipline(.09+i/40,sx*11) for i in range(18)],line,.8)



    for s in (-1,1):
        # A sleeve starts on the actual armhole. Each meridian has a
        # different length from the shoulder ridge down to the underarm.
        def armhole(a):
            k=.5+.5*cos(a)
            return panel(s*pi/2,mix(axilla,1555,k),1 if sin(a)>=0 else -1)[0]
        def sleeve(a,y,rise=0):
            k=cos(a)
            elbow=g(y-1140,100)
            wrist=g(y-935,72)
            along=ease((1323-y)/450)
            x=235+53*along+7*elbow+3*sin(pi*along)
            # Cut away the inside of the sleeve just below the armhole.
            x+=(10 if army else 4)*g(y-1277,77)*(.5-.5*k)
            z=-10-9*elbow+44*ease((1140-y)/260)
            cinch=ease((951-y)/45)
            r=59-19*along+elbow+4*wrist-13*cinch
            d=68-21*along+2*elbow+3*wrist-12*cinch
            folds=1.1*sin(a*7+y/43)+.83*sin(13*a-y/62)+.6*sin(17*a+y/26)
            # Compression across the elbow, diagonal pull behind it,
            # with a smaller stack of gathered folds on top of the cuff.
            for h,tilt,depth,power,width in (
                (947,9,-12,5,11),(973,-13,15,4,13),(1008,17,-20,3,14),
                (1087,21,24,4,14),(1133,-13,24,7,13),(1170,18,8,6,16),
                (1205,-15,-19,4,18),(1264,11,-22,3,13)):
                gap=y-h-tilt*k-depth*sin(a)-6*s-3*sin(3*a+s)
                pressure=1+.39*sin(a) if 1090<h<1200 else 1
                folds+=power*pressure*(g(gap,width)-.60*g(gap-1.28*width,.75*width))
            folds*=.86*ease((y-911)/29)
            t=(1323-y)/450
            pt=hands.relax(s,x+k*(r+folds+rise),y+k*(9-6*t),z+sin(a)*(d+folds+rise))
            return pt,((a-pi)*64+s*77,1580-y),.92+.025*folds+.07*k
        def cap(u,v):
            a=(u-.5)*tau
            q=cos(a)
            p=armhole(a)
            end=sleeve(a,1294)[0]
            m=.5+.5*q
            control=(p[0]+s*(58*m+5*(1-m)),p[1]-10-18*m,p[2]+sin(a)*6)
            control2=(end[0]+s*(1-5*m),end[1]+13+142*m,end[2]+sin(a)*7)
            loc=[p[i]*(1-v)**3+3*control[i]*(1-v)**2*v+3*control2[i]*(1-v)*v*v+end[i]*v**3 for i in range(3)]
            bump=(sin(6*a+v*7+s)+.85*sin(12*a-v*4))*1.6*sin(v*pi)
            bump+=4.5*sin(5*a+11*v)*sin(v*pi)*g(q+.37,.51)
            loc[0]+=s*bump*q;loc[2]+=bump*sin(a)
            return loc,((a-pi)*64+s*77,286-(1-v)*(46+205*m)),.93+.055*q-.16*(1-v)*(1-m)+.025*bump
        grid(mesh,'Cloth',main,cap,2*M,32,s,fabric)
        seam(mesh,[armhole(i*pi/M) for i in range(2*M+1)],line,1.05,7)
        seam(mesh,[cap(i/(2*M),.037)[0] for i in range(2*M+1)],line,.64)
        if army:
            for sd in (1,-1):
                def shoulder(t):
                    a=asin(mix(.43,.976,t))*s
                    return panel(a,1549,sd,.7)[0]
                seam(mesh,[shoulder(i/40) for i in range(41)],line,1.)
        if army:
            grid(mesh,'Cloth',main,lambda u,v:sleeve((u-.5)*tau,1294-389*v),2*M,88,s,fabric)
            def cuff(u,v):
                rise=3.8-1.6*v-5.3*(1-ease(v/.12))
                return sleeve((u-.5)*tau,918-43*v,rise)
            grid(mesh,'Cuff',binding,cuff,2*M,10,s,fabric)
            def cuff_edge(u,v):
                p,uv,_=sleeve((u-.5)*tau,875+12*v*v,2.2-12*ease(min(1,v*2)))
                return p,(uv[0],705+v*14),.65-.38*v
            grid(mesh,'Cuff',binding,cuff_edge,2*M,6,s,fabric)
            for y in (881,913):
                rise=4.2-1.6*(918-y)/43
                seam(mesh,[sleeve(i*pi/M,y,rise)[0] for i in range(2*M+1)],dark,.84)
            def wristband(u,v,lift):
                return sleeve((u-.5)*1.66,885+24*v,4+lift)[0]
            box("Adjustment",wristband,74,24,3,binding,-s,18)
            def sleeve_patch(u,v,lift):
                a=(u-.5)*1.46
                loc=cap(.5+a/tau,.90-.46*v)[0]
                return loc[0]+s*(lift+1.4)*cos(a),loc[1]+u*6,loc[2]+(lift+1.4)*sin(a)
            box('SleevePocket',sleeve_patch,99,112,5,main,-s)
            def sleeve_lid(u,v,lift):
                return sleeve_patch(u,.69+.31*v,lift+5)
            box('SleeveLid',sleeve_lid,99,36,4,binding,-s)
        else:
            grid(mesh,'Binding',binding,lambda u,v:sleeve((u-.5)*tau,1299-13*v,1.5),2*M,5,s,fabric)
    hands.build(mesh,army)
    lower.build(mesh,army)
