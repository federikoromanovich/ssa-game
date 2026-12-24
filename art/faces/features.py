"""Articulated globes, tear line, tapered hair shafts and dental arches."""
import numpy as np
from scipy.interpolate import CubicSpline, LinearNDInterpolator
from sculpt import DATA, gauss, ease, NAMES

def color(h):
    return np.power(np.array(list(bytes.fromhex(h.lstrip('#'))))/255.,2.2)

def globe(key):
    # Optical axis is local +Z, the pivot is the centre of the globe.
    rng=np.random.default_rng(746)
    iris={'slavon':'2b333b','soldier':'66442a','civilian':'657767'}.get(key,'394448')
    iris=color(iris)
    sclera=color('b3a5a3')
    # Polar rings share a smooth corneal dome. Colour is locked to the
    # eye vertices so even a sideways glance never slides over an eyelid.
    angles=[0, .068,.119,.135,.145,.159,.18,.205,.25,.30,.335,.37,.38,.397,.407,.421,.45,.56,.71,.88,1.08,1.31,1.58,1.91,2.25,2.62,2.9,np.pi]
    vertices=[];faces=[];tint=[];n=80
    streaks=rng.uniform(-.24,.24,n)
    for j,t in enumerate(angles):
        r=np.sin(t)
        start=len(vertices)
        for k in range(n if j not in (0,len(angles)-1) else 1):
            a=2*np.pi*k/n
            x=40.2*np.cos(a)*r;y=35.1*np.sin(a)*r-1.1*gauss(t,.72)
            z=35.55*np.cos(t)+1.2*gauss(t,.36)
            vertices.append([x,y,z])
            if t<.185: c=color('151114')
            elif t<.425:
                c=iris*(.93+streaks[k]+.095*np.sin(23*a+7*t)+rng.normal(0,.068))
                c+=color('8a632a')*.105*gauss(t-.205,.052)
                c*=1-.76*gauss(t-.401,.035)
                c+=sclera*ease((t-.404)/.042)*.52
            else:
                c=sclera*(.69+.29*ease((t-.41)/.22))
                c+=np.array([.027,-.048,-.042])*ease((t-.53)/.58)
            tint.append(c)
            l=(k+1)%n
            if j==1:faces.append((0,start+k,start+l))
            elif j==len(angles)-1:
                for k in range(n):faces.append((start,start-n+(k+1)%n,start-n+k))
            elif j:
                faces.extend(((start-n+k,start+k,start+l),(start-n+k,start+l,start-n+l)))
    return np.array(vertices),np.array(faces)[:,::-1],np.clip(tint,0,1)

def strands(pose,ix,key,brow):
    rng=np.random.default_rng(326 if brow else 624)
    rand=rng.uniform
    s=key=='slavon'
    pos=[];fac=[];shade=[];idx=0
    base=color(({'slavon':'684737','civilian':'874824','soldier':'472d20'}.get(key,'503729')) if brow else '402720')
    def fibre(curves,radii,tone,wide):
        nonlocal idx
        # A triangular cross-section with a continuous parallel frame.
        tangent=np.gradient(curves,axis=1)
        def unit(v):return v/np.maximum(np.linalg.norm(v,axis=2,keepdims=True),1.e-10)
        right=unit(np.cross(tangent,[0,0,1] if wide else [0,1,0]))
        up=unit(np.cross(tangent,right))
        for j,r in enumerate(radii):
            for m in range(3):
                a=m*2*np.pi/3
                pos.append(curves[:,j]+r*(np.cos(a)*right[:,j]+np.sin(a)*up[:,j]))
                shade.append(tone)
                if j:
                    i=idx+m;l=idx+(m+1)%3
                    fac.extend(((i-3,l-3,i),(i,l-3,l)))
            idx+=3
    if brow:
        x,y,z=pose[0].T
        use=(y>199)&(y<300)&(z>90)
        front=LinearNDInterpolator(pose[0,use,:2],pose[:,use,2].T)
        for side in (-1,1):
            arcs=[]
            for j in range(280 if s else 320):
                u=rand(.01,.985)
                a=34+(91 if s else 96)*u
                wid=(7 if s else 9)*(1-.67*u**2)
                h=(247 if s else 256)+9*(u-.48)**2+11*u**4-3*np.sin(u*np.pi)+rand(-wid,wid)
                length=rand(7,17)
                d=length*min(1,.25+1.3*u)
                e=length*(1.13*u-.71)+rand(-1.3,1.6)
                f=np.linspace(0,1,4)
                arcs.append(np.column_stack([side*(a+d*f),h+e*f-1.6*np.sin(f*np.pi)]))
            xy=np.array(arcs)
            roots=front(xy)
            for path,ends in zip(arcs,roots):
                if not np.isfinite(ends).all(): continue
                curves=np.tile(np.column_stack([path,ends[:,0]+[-.45,.8,1.18,.56]]),(6,1,1))
                curves[5,:,2]+=ends[:,5]-ends[:,0]
                curves[5,:,1]-=8.2
                fibre(curves,np.array([.46,.82,.7,.07])*rand(.77,1.26),base*rand(.55,1.41),True)
        if key.startswith("sus"):
            # The seven fine chin hairs share the same draw call and morph
            # weights as the brows. Barycentric roots follow the jaw.
            use=(y>510)&(y<585)&(z>175)&(np.abs(x)<60)
            surface=LinearNDInterpolator(pose[0,use,:2],pose[:,use,:].transpose(1,0,2))
            for a in [-26,-19,-10,-3,6,16,24]:
                root=surface([[a,rand(562,570)]])[0]
                dr=np.array([rand(-3,3),rand(21,31),rand(1,5)])
                curves=root[:,None,:]+np.linspace(0,1,4)[None,:,None]*dr
                curves[:,0,2]-=.9
                fibre(curves,[.38,.42,.3,.04],base*rand(.6,1.3),True)
    else:
        for i,side in enumerate((1,-1)):
            rim=pose[:,np.searchsorted(DATA['ids'],DATA['lids'][i])]
            for top in [True,False]:
                ids=[4,3,2,1,0,27,26,25,24,23,22] if top else list(range(9,21))
                guide=CubicSpline(np.linspace(0,1,len(ids)),rim[:,ids],axis=1)
                for j in range(68 if top else 28):
                    t=(j+rand(.1,.9))/(68 if top else 28)
                    p=guide(t)
                    span=rand(7.5,14.7) if top else rand(3,8)
                    span*=.42+.58*np.sin(2.5*t)
                    r=np.linspace(0,1,4)[None,:]
                    curves=np.repeat(p[:,None,:],4,axis=1)
                    curves[:,:,0]+=side*(t*.72+rand(-.18,.16))*span*r
                    curves[:,:,1]+=span*((.26*r-.75*r*r) if top else (.72*r-.12*r*r))
                    if top:curves[i+1,:,1]+=.8*span*r[0]
                    curves[:,:,2]+=(span*r-.72)
                    fibre(curves,[.39,.42,.265,.035],base*rand(.61,1.21),False)
    return np.transpose(pos,(1,0,2)),np.array(fac)[:,::-1],np.array(shade)

def teeth(key):
    # Closed, individually rounded incisors, canines and premolars on an arch.
    v=[];faces=[];tint=[];lower=[]
    y0=468 if key=='slavon' else 483
    for bottom in [False,True]:
        for side in [-1,1]:
            for tooth,(center,w) in enumerate([(9,9.1),(25.5,7.3),(39,6.1),(51,6.1),(62,5.1)]):
                x=center*side
                z=202-.013*x*x+(0 if key=='slavon' else 5)-(4 if bottom else 0)
                offset=len(v);n=10
                for j,(f,t) in enumerate([(0,.60),(.05,.96),(.22,1),(.89,.94),(1,.58)]):
                    for i in range(n):
                        a=i*2*np.pi/n
                        dx=np.sign(np.cos(a))*abs(np.cos(a))**.61*w*t
                        dz=np.sign(np.sin(a))*abs(np.sin(a))**.75*5*t
                        v.append((x+dx,y0+(5+25*f if bottom else 3-27*f),z+dz-.026*x*dx))
                        lower.append(float(bottom))
                        tint.append(color('e9dfcf')*(1-.38*f))
                        k=offset+n*j+i;l=offset+n*j+(i+1)%n
                        if j:
                            faces.extend(((k-n,k,l),(k-n,l,l-n)) if bottom else ((k-n,l,k),(k-n,l-n,l)))
                for j in (0,4):
                    k=offset+n*j
                    for i in range(1,n-1):
                        f=(k,k+i,k+i+1)
                        faces.append(f if (j==0)==bottom else f[::-1])
    pose=np.tile(np.array(v,dtype=float),(6,1,1))
    pose[3]+=np.array(lower)[:,None]*[0,32,-14]
    return pose,np.array(faces)[:,::-1],np.array(tint)
