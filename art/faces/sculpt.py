"""Head in design space. The surface and expression displacements share a welded cage."""
from pathlib import Path
import numpy as np
from scipy.interpolate import RBFInterpolator
from scipy.sparse import coo_matrix

HERE=Path(__file__).resolve().parent
DATA=dict(np.load(HERE/'cage.npz'))
NAMES=['Blink_L','Blink_R','JawOpen','Smile','BrowUp']
U=.236/559
def ease(t):
    t=np.clip(t,0.,1.)
    return t*t*(3-2*t)
def gauss(t,w):return np.exp(-np.square(t/w))
def world(p):return p*[U,-U,U]+[0,1.84+35*U,-.012]
def tris(q):return np.column_stack((q[:,[0,1,2]],q[:,[0,2,3]])).reshape(-1,3)
def normals(p,ix):
    n=np.zeros_like(p)
    a,b,c=p[ix].transpose(1,0,2)
    cross=np.cross(b-a,c-a)
    for k in range(3):np.add.at(n,ix[:,k],cross)
    return n/np.maximum(np.linalg.norm(n,axis=1,keepdims=True),1.e-19)

def refine(n,q):
    # Catmull-Clark stencil shared by the rest pose and all morph targets.
    edges,eid,counts=np.unique(np.sort(np.stack((q,np.roll(q,-1,1)),axis=2).reshape(-1,2),1),
                               axis=0,return_inverse=True,return_counts=True)
    assert counts.max()==2
    ne=len(edges)
    face=np.arange(len(q))
    def matrix(r,c,w,shape):
        return coo_matrix((np.broadcast_to(w,r.size),(r.ravel(),c.ravel())),shape=shape).tocsr()
    F=matrix(face.repeat(4),q,.25,(len(q),n))
    E=matrix(np.arange(ne).repeat(2),edges,.5,(ne,n))
    C=matrix(eid,face.repeat(4),1.,(ne,len(q)))
    A=matrix(q,face.repeat(4),1.,(n,len(q)))
    B=matrix(edges,np.arange(ne).repeat(2),1.,(n,ne))
    degree=np.array(B.sum(1)).reshape(-1,1)
    bound=(counts==1).astype(float)[:,None]
    outer=(B@bound)>0
    def apply(x):
        f=F@x
        mid=E@x
        edge=np.where(bound,mid,.5*mid+.25*(C@f))
        stem=(A@f+2*(B@mid))/degree**2+(1-3/degree)*x
        return np.concatenate([np.where(outer,.5*x+.25*(B@(mid*bound)),stem),edge,f])
    e=eid.reshape(-1,4)+n
    qq=np.stack((q,e,np.broadcast_to((n+ne+face)[:,None],q.shape),np.roll(e,1,1)),2).reshape(-1,4)
    return apply,qq

def weights(key):
    # Neutral hand-placed landmarks. Keep the naturally rounded jaw on Slavon.
    slav=key=='slavon'
    src=DATA['p']
    loc=dict(zip(DATA['ids'],src))
    anchors=[];dest=[]
    def anchor(i,sl,sus=None):
        target=sl if slav or sus is None else sus
        p=loc[i] if isinstance(i,int) else np.array(i,dtype=float)
        for side in ([1,-1] if abs(p[0])>.01 else [1]):
            anchors.append(np.array([abs(p[0])*side,*p[1:]]))
            dest.append(np.array([target[0]*side,*target[1:]]))
    # Forehead, temporal line, occiput. Different cranial depth/width.
    anchor(881,(0,34,-18))
    anchor(882,(0,43,52))
    anchor(1013,(0,68,109))
    anchor(1015,(0,100,151))
    anchor(983,(0,126,171))
    anchor(251,(0,168,193))
    anchor(3750,(0,204,201),(0,206,207))
    anchor(237,(0,231,204),(0,239,210))
    anchor(971,(120,76,-2))
    anchor(977,(165,150,-30),(169,149,-29))
    anchor(1008,(179,217,-10),(185,216,-8))
    anchor(860,(176,253,-33),(183,252,-32))
    anchor(5368,(0,62,-141))
    anchor(969,(0,112,-192),(0,112,-187))
    anchor(5379,(0,155,-218),(0,156,-208))
    anchor(962,(0,208,-234),(0,207,-225))
    anchor(5389,(0,253,-238),(0,253,-231))
    anchor(948,(0,323,-226),(0,323,-221))
    anchor(5266,(19,388,-190),(19,390,-184))
    anchor(934,(0,424,-160),(0,425,-154))
    anchor(1019,(17,475,-143),(17,474,-138))
    # Recessed orbital bowl, supraorbital ridge and glabella.
    anchor(227,(0,256,207),(0,267,213))
    anchor(222,(85,240,191),(87,251,198))
    anchor(204,(84,250,194),(86,263,202))
    anchor(207,(122,259,168),(127,271,173))
    anchor(171,(71,265,186),(73,278,192))
    anchor(155,(62,272,185),(66,285,188))
    anchor(193,(136,294,149),(141,304,152))
    anchor(264,(163,269,82),(170,278,82))
    anchor(151,(92,271,179),(99,282,181))
    anchor(1,(78,281,190),(82,292,190))
    anchor(63,(43,296,182),(46,307,183))
    anchor(21,(115,296,169),(121,304,166))
    anchor(44,(78,307,189),(82,316,189))
    anchor(36,(101,305,182),(107,313,180))
    anchor(50,(59,305,184),(62,315,184))
    anchor(9,(106,286,180),(111,295,178))
    anchor(139,(90,325,179),(96,334,178))
    # Nose root, bone, lateral cartilages, alar edges and columella.
    anchor(133,(0,286,205),(0,296,210))
    anchor(131,(0,320,219),(0,332,226))
    anchor(164,(0,344,236),(0,354,244))
    anchor(294,(0,377,263),(0,387,268))
    anchor(297,(0,386,261),(0,397,268))
    anchor(307,(0,398,251),(0,410,253))
    anchor(317,(0,409,226),(0,420,236))
    anchor(285,(17,406,218),(18,418,222))
    anchor(319,(41,390,219),(46,400,221))
    anchor(287,(33,386,236),(38,397,235))
    anchor(329,(15,398,238),(17,410,238))
    anchor(336,(42,385,216),(47,394,218))
    anchor(203,(46,371,201),(50,382,199))
    anchor(110,(24,300,192),(27,312,197))
    anchor(192,(104,348,182),(108,356,181))
    anchor(5180,(158,371,110),(160,376,108))
    anchor(5304,(104,382,185),(106,387,182))
    anchor(5152,(140,393,150),(138,399,145))
    anchor(900,(73,432,201),(71,445,199))
    # Distinct vermilion rolls and a small recessed contact line.
    anchor(5342,(0,438,225),(0,451,232))
    anchor(455,(0,452,230),(0,467,236))
    anchor(450,(13,449,231),(12,464,237))
    anchor(409,(30,451,227),(27,465,232))
    anchor(474,(0,468,222),(0,483.8,228))
    anchor(493,(0,468.7,222),(0,484.3,228))
    anchor(470,(27,467,216),(27,482,220))
    anchor(432,(64,468,197),(60,479,198))
    anchor(402,(69,468,196),(66,480,196))
    anchor(495,(0,480,227),(0,495,231))
    anchor(484,(35,482,216),(33,495,219))
    anchor(491,(0,502,214),(0,514,219))
    anchor(733,(0,526,219),(0,535,225))
    anchor(5162,(0,543,218),(0,550,230))
    anchor(5211,(0,560,216),(0,563,226))
    anchor(732,(0,583,198),(0,583,212))
    anchor(747,(0,587,184),(0,589,199))
    anchor(921,(54,575,164),(49,574,166))
    anchor(5172,(85,524,167),(78,536,161))
    anchor(737,(128,502,105),(120,508,100))
    anchor(5241,(152,466,68),(143,467,64))
    anchor(912,(161,445,39),(156,444,40))
    anchor(745,(134,496,9),(130,496,5))
    # Integrated pinna, concha, lobule.
    anchor(5413,(194,291,4),(199,289,6))
    anchor(5439,(208,321,-16),(214,315,-16))
    anchor(5473,(192,406,9),(195,406,11))
    anchor(5752,(172,413,39),(173,417,41))
    anchor(5433,(170,351,49),(171,354,49))
    anchor(5656,(173,351,13),(176,355,13))
    # Neck support. Final rings meet the original T-shirt / uniform socket.
    anchor(787,(0,600,128),(0,603,136))
    anchor(791,(0,611,111),(0,616,126))
    anchor(797,(0,644,108),(0,643,121))
    anchor(768,(127,585,26),(115,585,26))
    anchor(753,(129,565,5),(115,567,6))
    anchor(825,(92,548,-104),(86,548,-103))
    anchor(855,(0,525,-143))
    anchor(924,(61,581,114),(59,581,115))
    a=np.array(anchors)
    rb=RBFInterpolator(a,np.array(dest)-a,smoothing=23.)
    p=src+rb(src)
    # Shape the mandibular angle and zygomatic arch with broad smooth fields.
    x,y,z=p.T
    a=np.abs(x)
    front=ease((z-20)/85)
    if key=='soldier':
        x*=1+.105*gauss(y-515,83)+.025*gauss(y-371,46)
        z+=front*(6*gauss(x,41)*gauss(y-392,55)+8*gauss(y-513,77)+3*gauss(a-80,60)*gauss(y-259,30))
        y+=front*(3*gauss(a-58,30)*gauss(y-481,18)+2*gauss(y-262,27))
    if key=='civilian':
        x*=1-.09*gauss(y-515,76)+.016*gauss(y-370,46)
        z+=front*(-9*gauss(x,42)*gauss(y-397,51)+4*gauss(y-375,65))
        y-=front*5*gauss(a-60,27)*gauss(y-483,19)
    z+=front*(1.15*gauss(a-10,6)-.9*gauss(x,6))*gauss(y-(434 if slav else 444),13)
    # Full malar fat pads with a soft transition to the jaw, gently rolled
    # lower vermilion, and the paired mental tubercles below the mouth.
    if slav:
        x*=1+.017*gauss(a-125,40)*gauss(y-439,70)*front
        z+=7.8*gauss(a-101,53)*gauss(y-426,68)*front
        z-=2.2*gauss(a,39)*gauss(y-490,10)*front
        z+=1.65*gauss(a-20,21)*gauss(y-552,31)*front
        y-=1.4*gauss(a-93,29)*gauss(y-285,18)*front
        z+=1.8*gauss(a-72,49)*gauss(y-320,24)*front
    else:
        z+=2.6*gauss(a-79,41)*gauss(y-266,14)*front
        z+=3.8*gauss(a-33,30)*gauss(y-554,25)*front
        x*=1+.032*gauss(y-523,44)*gauss(a-90,44)*front
        z-=1.7*gauss(a,33)*gauss(y-465,16)*front
    # Pitch the rim of the nostril slightly upward. Keep a distinct septum.
    nose=ease((z-188)/31)*gauss(a-(25 if slav else 28),12)
    y-=nose*gauss(y-(393 if slav else 403),8)*3.25
    z+=nose*gauss(y-(402 if slav else 413),12)*2.1
    # Living asymmetry, shared by every pose. Preserve the eye line.
    y+=front*(x/110)*(.91*gauss(y-310,67)-1.0*gauss(y-461,34))
    x+=front*(.83*gauss(y-398,41)-.71*gauss(y-461,40))*gauss(x,58)
    neck=np.searchsorted(DATA['ids'],DATA['neck'])
    # Use arclength spacing to avoid bunching at the front of the throat.
    w=src[neck]
    dist=np.linalg.norm(np.diff(w,axis=0),axis=1)
    t=np.r_[0,np.cumsum(dist)]/(dist.sum()+np.linalg.norm(w[0]-w[-1]))*np.pi*2
    t=.62*t+.38*np.arange(len(t))*2*np.pi/len(t)
    def ring(r,f,b,y,tilt):
        return np.column_stack((-r*np.sin(t),y+tilt*np.cos(t),.5*(f+b)+.5*(f-b)*np.cos(t)))
    p[neck]=ring(137 if slav else 121,112 if slav else 124,-149,621,46)
    delta=DATA['d'].copy()
    corner,width=(67,17) if key.startswith('sus') else (72,15)
    seal=gauss(y-(468 if slav else 483),10)*ease((corner-np.abs(x))/width)*ease((z-169)/21)
    # Opposing lips meet at rest. The jaw displacement separates them.
    y+=seal*np.clip((24-delta[2,:,1])/17,-1,1)*1.69
    # Deepen the nasal vestibule on both sides, retaining the alar rim.
    ids=DATA['ids']
    # Use mirrored locations in the original cage for the paired nostril.
    from scipy.spatial import cKDTree
    inner=np.isin(ids,np.arange(7141,7159))
    inner[cKDTree(src).query(src[inner]*[-1,1,1])[1]]=True
    y[inner]-=7.5
    z[inner]-=4.2
    delta[:2]*=[1.06,1.09 if slav else 1.0,.76]
    delta[2]*=[.52,.47,.36]
    delta[3]*=[.72,.70,.64]
    delta[4]*=.83
    poses=np.concatenate((p[None],p[None]+delta))
    return poses,neck,[ring(*r) for r in [
        (142 if slav else 128,120 if slav else 128,-151,659,39),
        (150 if slav else 144,133,-153,703,33),
        (175,143,-155,751,27),(184,145,-154,779,24)]]

def sculpt(key):
    pose,ring,extras=weights(key)
    n=len(pose[0])
    faces=[DATA['faces']]
    uv=DATA['uv'];ft=[DATA['ft']]
    # Connect the cut at the throat with four new continuous quad rings.
    # Extend the neck chart independently along its UV seam.
    for j in range(len(ring)):
        if ring[j] in DATA['faces'][(DATA['faces']==ring[j-1]).any(1)]:continue
        raise ValueError('bad throat cut')
    first_face=faces[0][(faces[0]==ring[0]).any(1)&(faces[0]==ring[1]).any(1)][0]
    flip=bool(np.roll(first_face,-1)[np.where(first_face==ring[0])[0][0]]==ring[1])
    seam=np.roll(np.arange(len(ring)),len(ring)//2)
    for j,r in enumerate(extras):
        u=np.linspace(.32,.75,len(ring)+1)
        if j==0:
            previous=len(uv)+np.arange(len(u))
            uv=np.vstack((uv,np.column_stack([u,np.full_like(u,.945)])))
        current=len(uv)+np.arange(len(u))
        uv=np.vstack((uv,np.column_stack([u,np.full_like(u,.945+(j+1)*.012)])))
        new=len(pose[0])+np.arange(len(ring))
        pose=np.concatenate((pose,np.broadcast_to(r,(len(pose),*r.shape))),1)
        q=np.stack([ring,np.roll(ring,-1),np.roll(new,-1),new],1)[seam]
        tex=np.stack([previous[:-1],previous[1:],current[1:],current[:-1]],1)
        faces.append(q[:,::-1] if flip else q)
        ft.append(tex[:,::-1] if flip else tex)
        previous=current
        ring=new
    q=np.concatenate(faces)
    ft=np.concatenate(ft)
    # Welded geometry and split UVs have independent stencils.
    step,q2=refine(len(pose[0]),q)
    stepUV,ft2=refine(len(uv),ft)
    lip=np.pad(DATA['lip'],(0,len(pose[0])-n))
    cavity=np.pad((DATA['areas']==1).astype(float),(0,len(pose[0])-n))
    # The nasal lining and wet margin of the lids have their own pigment.
    mucosa=np.zeros(len(pose[0]))
    from scipy.spatial import cKDTree
    tree=cKDTree(DATA['p'])
    for lo,hi,value in [(7105,7116,.66),(7141,7159,1.)]:
        idx=np.flatnonzero((DATA['ids']>=lo)&(DATA['ids']<hi))
        mucosa[idx]=value
        mucosa[tree.query(DATA['p'][idx]*[-1,1,1])[1]]=value
    for ring_ids in DATA['lids']:
        mucosa[np.searchsorted(DATA['ids'],ring_ids)]=.37
    cavity=np.maximum(cavity,mucosa)
    field=step(np.stack((lip,cavity),1))

    uv2=stepUV(uv)
    pose2=np.array([step(v) for v in pose])
    # Surface fairing is confined to the temporal bone, behind the jaw and
    # under the hairline, away from the contour loops of the eyes and mouth.
    adj=coo_matrix((np.ones(q2.size),(q2.ravel(),np.roll(q2,1,1).ravel())),
                   shape=(pose2.shape[1],)*2).tocsr()
    adj=adj.multiply(1/np.asarray(adj.sum(1))).tocsr()
    x,y,z=pose2[0].T
    w=np.maximum(ease((216-y)/65),ease((y-455)/90)*ease((129-z)/55))
    w=np.maximum(w,ease((np.abs(x)-103)/44)*ease((z-30)/50)*ease((441-y)/72))
    w*=ease((y-78)/90)*ease((730-y)/60)*.52
    for _ in range(5):
        d=(adj@pose2[0]-pose2[0])*w[:,None]
        pose2+=d
    # Rounding of the lid with a clear tarsal crease.
    x,y,z=pose2[0].T
    a=np.abs(x)
    u=(a-(78 if key=='slavon' else 82))/37
    crease=(270 if key=='slavon' else 281)+11*u*u-1.6*u
    bulge=gauss(u,.95)*ease((z-157)/20)
    pose2[:,:,2]+=bulge*(-2.15*gauss(y-crease,3.8)+1.2*gauss(y-crease-6,4.2))
    # Shape the corners of the visible nostrils and alar cartilage.
    j=398 if key=='slavon' else 409
    pose2[:,:,2]+=ease((z-188)/28)*(-2*gauss(a-25,9)*gauss(y-j,4.5)+
                     1.8*gauss(a-36,10)*gauss(y-j+9,9))
    slav=key=="slavon"
    x,y,z=pose2[0].T
    relax=2.7*gauss(np.abs(x)-(78 if slav else 82),27)*gauss(y-(282 if slav else 292),10)*ease((z-165)/12)
    pose2[:,:,1]+=relax
    # Round the lower lid; leave the central corneal dome exposed.
    bottom=(308 if slav else 318)-7*u*u+1.4*u
    dome=gauss(u,.95)*ease((z-147)/29)
    pose2[:,:,2]+=dome*(2.45*gauss(y-bottom-5,5.4)-1.9*gauss(y-bottom-12,5.8))
    pose2[:,:,1]+=dome*gauss(y-bottom,8)*1.48
    pose2[:,:,2]+=dome*(-1.9*gauss(y-crease,4.6)+1.85*gauss(y-crease-7,5.1))
    pose2[:,:,1]+=ease((z-145)/22)*gauss(y-(294 if slav else 304),19)*(
        1.65*gauss(a-48,12)-.8*gauss(a-106,12))
    # Weld in a small polar closure under the collar, invisible in all poses.
    edges=np.stack((q2,np.roll(q2,-1,1)),axis=2).reshape(-1,2)
    _,idx,count=np.unique(np.sort(edges,1),axis=0,return_index=True,return_counts=True)
    boundary=edges[idx[count==1]]
    assert len(boundary)==len(ring)*2
    vlen=pose2.shape[1]
    uvlen=len(uv2)
    pose2=np.concatenate([pose2,pose2[:,boundary[:,0]].mean(1,keepdims=True)],1)
    field=np.vstack([field,[[0.,0.]]])
    uv2=np.vstack([uv2,[[.5,.987]]])
    # Keep triangles for export, full original quad cage for authoring.
    def close(ix,tx):
        edges_uv=np.stack((tx,np.roll(tx,-1,1)),axis=2).reshape(-1,2)[idx[count==1]]
        return (np.vstack([tris(ix),np.column_stack([boundary[:,::-1],np.full(len(boundary),vlen)])]),
                np.vstack([tris(tx),np.column_stack([edges_uv[:,::-1],np.full(len(boundary),uvlen)])]))
    ix,ti=close(q2,ft2)
    eyes=[]
    for i,side in enumerate((1,-1)):
        slav=key=='slavon'
        eye=np.array([side*(78 if slav else 82),(294 if slav else 304)+side*.70,151.6])
        eyes.append(eye)
    return pose2,ix,uv2,ti,field,np.array(eyes),pose[0],q
if __name__=='__main__':
    import sys
    for name in sys.argv[1:] or ('slavon','sus_army'):
        p,q,uv,ft,w,eyes,cage,cq=sculpt(name)
        ix=q
        v=world(p[0])
        print(name,v.min(0),v.max(0),len(v),len(ix))
        np.savez('/tmp/ssa-faces/'+name+'.npz',v=v,ix=ix,pose=p,uv=uv,ft=ft,eyes=eyes)
