"""Rebuild replacement heads on the original bodies. All measurements in metres at export."""
from pathlib import Path
import sys,struct,json,subprocess,argparse
import numpy as np
from sculpt import HERE, NAMES, sculpt, world, ease, normals
from features import color, globe, strands, teeth
import bake
sys.path.extend([str(HERE.parent/'sus'),str(HERE.parent/'slavon')])
import groom

GAME=HERE.parents[1]/'game/characters'
KEYS={'slavon':'slavon','sus_army':'sus','sus_civil':'sus','soldier':'npc','civilian':'npc'}
SIZES={'slavon':1.50,'sus_army':1.84,'sus_civil':1.865016604641155,'soldier':1.80,'civilian':1.74}

class Source:
    def __init__(self,path):
        self.data=path.read_bytes()
        n=struct.unpack_from('<I',self.data,12)[0]
        self.g=json.loads(self.data[20:20+n])
        self.base=28+n
    def raw(self,b):
        view=self.g['bufferViews'][b]
        i=self.base+view.get('byteOffset',0)
        return self.data[i:i+view['byteLength']]
    def array(self,k):
        a=self.g['accessors'][k]
        dim={'VEC3':3,'VEC4':4,'VEC2':2,'SCALAR':1}[a['type']]
        return np.frombuffer(self.raw(a['bufferView']),{5126:'<f4',5125:'<u4',5123:'<u2'}[a['componentType']]).reshape(-1,dim)

def tangents(p,n,f,t):
    a,b,c=p[f].transpose(1,0,2)
    s,l,r=t[f].transpose(1,0,2)
    u,v=(l-s).T; w,h=(r-s).T
    sign=np.sign(u*h-w*v)[:,None]
    dt=((b-a)*h[:,None]-(c-a)*v[:,None])*sign
    db=((c-a)*u[:,None]-(b-a)*w[:,None])*sign
    tg=np.zeros_like(p);bt=np.zeros_like(p)
    for k in range(3):
        np.add.at(tg,f[:,k],dt);np.add.at(bt,f[:,k],db)
    tg-=(n*tg).sum(1)[:,None]*n
    for axis in [[1,0,0],[0,1,0]]:
        mask=np.linalg.norm(tg,axis=1)<1.e-13
        tg[mask]=np.cross(n[mask],axis)
    tg/=np.linalg.norm(tg,axis=1)[:,None]
    return np.column_stack((tg,np.where((np.cross(n,tg)*bt).sum(1)<0,-1.,1.)))

def reduce(cache,attr,idx,name):
    n=len(idx)
    if n<270 or name in ('Body_Nails','Tattoo'):return attr,idx
    ratio=.49 if name.startswith('Specs') or name in ('Body_ArmsAndHands','Arm') else .24
    payload=struct.pack('<III',n*3,len(attr['POSITION']),int(n*ratio)*3)
    payload+=idx.astype('<u4').tobytes()+attr['POSITION'].astype('<f4').tobytes()
    # Re-run with a protected neighbourhood on any bevel that collapsed or
    # turned inside out. Retain the source primitive if still ambiguous.
    lock=np.zeros(len(attr['POSITION']),np.uint8)
    for attempt in range(5):
        data=subprocess.run([str(cache/'reduce')],input=payload+lock.tobytes(),
                            stdout=subprocess.PIPE,check=True).stdout
        raw=np.frombuffer(data,'<u4',offset=4).reshape(-1,3)
        t=attr['POSITION'][raw]
        c=np.cross(t[:,1]-t[:,0],t[:,2]-t[:,0])
        problem=(c*attr['NORMAL'][raw].sum(1)).sum(1)<=0
        if not problem.any():
            remap,ix=np.unique(raw,return_inverse=True)
            return {k:v[remap] for k,v in attr.items()},ix.reshape(-1,3)
        lock[raw[problem]]=1
        lock[idx[lock[idx].any(1)]]=1
    return attr,idx

def compile_reducer(cache):
    dep=HERE/'vendor/meshopt'
    subprocess.run(['c++','-std=c++17','-O3',str(HERE/'reduce.cpp'),
                    str(dep/'allocator.cpp'),str(dep/'simplifier.cpp'),'-o',str(cache/'reduce')],check=True)

def assemble(key,source,cache,out):
    old=Source(source)
    sl=key=='slavon'
    npc=KEYS[key]=='npc'
    g={k:[] for k in ('nodes','meshes','materials','bufferViews','accessors','images','textures')}
    g.update(asset={'version':'2.0','generator':'SSA / Facial sculpt 1.0','copyright':'Original characters / CC0 hm08 facial topology'},
             scenes=[dict(name=key,nodes=[0])],scene=0,samplers=old.g['samplers'],extensionsUsed=['KHR_materials_specular'])
    root=dict(name=key,children=[],extras=old.g['nodes'][0].get('extras',{}).copy())
    root['extras'].update({'sculpt':1,'height_m':1.84 if key.startswith('sus') else SIZES[key]})
    g['nodes'].append(root)
    buf=bytearray()
    def block(data,target=None):
        buf.extend(bytes(-len(buf)%4))
        v=dict(buffer=0,byteOffset=len(buf),byteLength=len(data))
        if target:v['target']=target
        g['bufferViews'].append(v);buf.extend(data)
        return len(g['bufferViews'])-1
    def array(a,idx=False):
        a=np.asarray(a)
        if idx:a=a.reshape(-1,1)
        kind=5126 if not idx else (5123 if a.max()<65536 else 5125)
        a=a.astype({5123:'<u2',5125:'<u4',5126:'<f4'}[kind])
        assert np.isfinite(a).all()
        desc=dict(bufferView=block(a.tobytes(),34963 if idx else 34962),componentType=kind,
                  count=len(a),type=['','SCALAR','VEC2','VEC3','VEC4'][a.shape[1]])
        if not idx:desc.update(min=a.min(0).tolist(),max=a.max(0).tolist())
        g['accessors'].append(desc)
        return len(g['accessors'])-1
    for img in old.g['images']:
        label=img['name']
        if label.startswith('skin'):
            content=(cache/bake.shared(key)/(label+'.png')).read_bytes()
        else:content=old.raw(img['bufferView'])
        g['images'].append(dict(name=label,mimeType='image/png',bufferView=block(content)))
    g['textures']=old.g['textures']
    tex={g['images'][t['source']]['name']:i for i,t in enumerate(g['textures'])}
    def material(name,hexcolor='#ffffff',rough=.64,spec=None,sheet=None):
        pbr=dict(baseColorFactor=[*color(hexcolor).tolist(),1],metallicFactor=0,roughnessFactor=rough)
        m=dict(name=name,pbrMetallicRoughness=pbr,doubleSided=True)
        if sheet:pbr.update(baseColorTexture=dict(index=tex[sheet]))
        if spec is not None:m.update(extensions={'KHR_materials_specular':dict(specularFactor=spec)})
        if name=='Face':
            m.update(normalTexture=dict(index=tex['skin_normal'],scale=.49),
                     extras={'subsurface':{'radius_mm':[1.0,.42,.24],'strength':.28}})
            pbr.update(metallicRoughnessTexture=dict(index=tex['skin_roughness']))
        g['materials'].append(m)
        return len(g['materials'])-1
    def node(name,prims,loc=None,channels=None):
        t=dict(name=name,mesh=len(g['meshes']))
        if loc is not None:t.update(translation=loc.tolist())
        root['children'].append(len(g['nodes']))
        g['nodes'].append(t)
        m=dict(name=name,primitives=prims)
        if channels:m.update(weights=[0.]*len(channels),extras=dict(targetNames=channels))
        g['meshes'].append(m)
    def primitive(mi,attrs,indices):
        return dict(material=mi,attributes={k:array(v) for k,v in attrs.items()},indices=array(indices,True))
    # Uniformly scaled eyeballs keep their own origin for tracking. The
    # height of the dressed civilian includes the approved extra hair volume.
    pose,ix,uv,ft,field,eyes,cage,quads=sculpt(key)
    hair=[]
    def record(name,color,verts,faces,uv=None,rough=.8,texture=None,colors=None):
        a=np.asarray(verts)
        if not len(a):return
        idx=np.array([(f[0],f[i],f[i+1]) for f in faces for i in range(1,len(f)-1)])
        if key=='civilian':color='#9a5029'
        if key=='soldier':color='#4c352a'
        hair.append((name,color,a,idx,uv,rough,texture,colors))
    cut={'soldier':'sus_army','civilian':'sus_civil'}.get(key,key)
    groom.build(record,cut,(world(pose[0]).tolist(),ix.tolist()))
    crown=max(v[:,1].max() for _,_,v,*_ in hair)
    scale={'slavon':1,'soldier':1.7984644364048525/1.84,'civilian':1.7137087494953076/1.84}.get(key,1.)
    def fit(p):
        x,y,z=p.T
        if sl:
            t=ease((y-1.563)/.059)
            return np.stack((x*(.739+.110*t),1.244+(y-1.555)*.256/(crown-1.555),z*(.739+.135*t)),1)
        p=p*scale
        p[:,1]-=.00088*ease((p[:,1]/scale-1.73)/.09)
        return p
    def facial(name,v,f,mi,channels,colors=None):
        v=np.array([fit(world(points)) for points in v])
        ns=np.array([normals(points,f) for points in v])
        if name=='Head':
            # UV seams are split after smooth normals and all deformations.
            ids=np.zeros(len(uv),np.int32)
            ids[ft]=f
            v=v[:,ids];ns=ns[:,ids];f=ft
            attrs={'TEXCOORD_0':uv,'TANGENT':tangents(v[0],ns[0],f,uv),
                   'COLOR_0':np.ones_like(v[0])}
        else:attrs={'COLOR_0':colors}
        attrs.update(POSITION=v[0],NORMAL=ns[0])
        prim=primitive(mi,attrs,f)
        targets=[]
        for ch in channels:
            j=1+NAMES.index(ch)
            targets.append(dict(POSITION=array(v[j]-v[0]),NORMAL=array(ns[j]-ns[0])))
        prim.update(targets=targets)
        node(name,[prim],channels=channels)
    facial('Head',pose,ix,material('Face',rough=.85,spec=.37,sheet='skin'),NAMES)
    eye_mat=material('Cornea',rough=.29,spec=.62)
    for label,center in zip(('Eye_L','Eye_R'),eyes):
        points,faces,colors=globe(key)
        eye=fit(world(center[None]))[0]
        v=fit(world(points+center))-eye
        node(label,[primitive(eye_mat,{'POSITION':v,'NORMAL':normals(v,faces),'COLOR_0':colors},faces)],eye)
    for b in (True,False):
        label='Brows' if b else 'Lashes'
        v,f,c=strands(pose,ix,key,b)
        channels=['BrowUp','JawOpen','Smile'] if key.startswith('sus') else ['BrowUp']
        facial(label,v,f,material(label,rough=.82),channels if b else NAMES[:2],c)
    v,f,c=teeth(key)
    facial('Mouth',v,f,material('Enamel',rough=.4),['JawOpen'],c)
    parts=[]
    for label,col,v,idx,t,rough,sheet,colors in hair:
        p=fit(v)
        p[:,1]+=(SIZES[key]-crown*scale+.00088)*ease((p[:,1]/scale-1.73)/.095) if not sl else 0
        attrs={'POSITION':p,'NORMAL':normals(p,idx)}
        if t is not None:attrs['TEXCOORD_0']=np.array(t)
        if colors is not None:attrs['COLOR_0']=np.array(colors)
        parts.append(primitive(material(label,col,rough,.37,sheet),attrs,idx))
    node('Hair',parts)
    # Preserve all original garments, watch, tattoo, frames, arms and shoes.
    # Never resimplify when rebuilding from an installed character.
    reduced=bool(old.g['nodes'][0].get('extras',{}).get('sculpt'))
    mid={}
    for m in old.g['meshes']:
        if m['name'] in ('Head','Lashes','Brows','Mouth','Hair','Eye_L','Eye_R'):continue
        parts=[]
        for pr in m['primitives']:
            j=pr['material'];mat=old.g['materials'][j]
            if j not in mid:
                mid[j]=len(g['materials']);g['materials'].append(mat)
            attrs={k:old.array(i) for k,i in pr['attributes'].items()}
            face=old.array(pr['indices']).reshape(-1,3)
            if not reduced:attrs,face=reduce(cache,attrs,face,mat['name'])
            parts.append(primitive(mid[j],attrs,face))
        node(m['name'],parts)
    buf.extend(bytes(-len(buf)%4));g['buffers']=[dict(byteLength=len(buf))]
    meta=json.dumps(g,separators=(',',':'),allow_nan=False).encode()
    meta+=b' '*(-len(meta)%4)
    data=struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(buf),len(meta),b'JSON')+meta+struct.pack('<I4s',len(buf),b'BIN\0')+buf
    out.mkdir(parents=True,exist_ok=True)
    (out/(key+'.glb')).write_bytes(data)
    # Editable base cage, before triangulation and Catmull-Clark smoothing.
    with (out/(key+'-cage.obj')).open('w') as stream:
        stream.write('# SSA. Control cage / hm08, metres, +Z forward\no '+key+'\n')
        for p in fit(world(cage)):stream.write('v %.8f %.8f %.8f\n'%tuple(p))
        for q in quads:stream.write('f %d %d %d %d\n'%tuple(q+1))
    print(key,len(data),[(m['name'],sum(g['accessors'][p['indices']]['count']//3 for p in m['primitives'])) for m in g['meshes']],flush=True)
if __name__=='__main__':
    parser=argparse.ArgumentParser()
    parser.add_argument('--cache',type=Path,required=True)
    parser.add_argument('--source',type=Path)
    parser.add_argument('--out',type=Path)
    parser.add_argument('--reuse',action='store_true')
    parser.add_argument('keys',nargs='*')
    args=parser.parse_args()
    cache=args.cache
    if not args.reuse:
        bake.compile_shader(cache)
        compile_reducer(cache)
    done=set()
    for key in args.keys or KEYS:
        if not args.reuse and bake.shared(key) not in done:
            bake.bake(key,cache)
            done.add(bake.shared(key))
        original=(args.source or GAME/KEYS[key])/(key+'.glb')
        assemble(key,original,cache,args.out or cache)
