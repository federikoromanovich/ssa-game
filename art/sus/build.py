"""Rebuild both static GLBs from art/sus. Run npm ci in materials before the first build."""
from pathlib import Path
from math import sqrt, exp
import json
import struct
import sys
import subprocess
import tempfile
from array import array
import head

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "game/characters/sus"


def normals(v, idx):
    n = [[0.,0.,0.] for _ in v]
    for i, j, k in idx:
        a,b,c = v[i],v[j],v[k]
        x,y,z = [r-s for r,s in zip(b,a)]
        u,w,t = [r-s for r,s in zip(c,a)]
        q = y*t-z*w, z*u-x*t, x*w-y*u
        for h in (i,j,k):
            for m in range(3):
                n[h][m] += q[m]
    # Join normals of coincident UV seams and poles.
    buckets={}
    for i,point in enumerate(v):
        key=tuple(round(k*1e7) for k in point)
        if key in buckets:
            row=buckets[key]
            for j in range(3):row[j]+=n[i][j]
            n[i]=row
        else:buckets[key]=n[i]
    return [tuple(x/d for x in p) if (d:=sqrt(sum(x*x for x in p))) else (0,1,0) for p in n]


def tangents(positions, indices, coords, directions):
    """Generate an orthogonal local frame, preserving mirrored UV islands."""
    summed=[[0.,0.,0.,0.,0.,0.] for _ in positions]
    for i,j,k in indices:
        a,b,c=positions[i],positions[j],positions[k]
        v,w,t=coords[i],coords[j],coords[k]
        su,sv=w[0]-v[0],w[1]-v[1]
        tu,tv=t[0]-v[0],t[1]-v[1]
        det=su*tv-tu*sv
        if abs(det)<1.e-14: continue
        sign=1 if det>0 else -1
        for axis in range(3):
            x=b[axis]-a[axis]
            y=c[axis]-a[axis]
            du=sign*(tv*x-sv*y)
            dv=sign*(su*y-tu*x)
            for vertex in (i,j,k):
                summed[vertex][axis]+=du
                summed[vertex][axis+3]+=dv
    result=[]
    for (x,y,z,u,v,w),(a,b,c) in zip(summed,directions):
        xy=x*a+y*b+z*c
        x,y,z=x-a*xy,y-b*xy,z-c*xy
        length=sqrt(x*x+y*y+z*z)
        if length<1.e-14:
            x,y,z=(-c,0,a) if abs(b)<.9 else (0,c,-b)
            length=sqrt(x*x+y*y+z*z)
        orientation=(b*z-c*y)*u+(c*x-a*z)*v+(a*y-b*x)*w
        result.append((x/length,y/length,z/length,-1 if orientation<0 else 1))
    return result


def export(army, bust=False):
    key = "sus_army" if army else "sus_civil"
    def assemble(mesh):
        head.build(mesh,army)
        if not bust:
            import body
            body.build(mesh,army)
    path = (Path('/tmp') if bust else OUT) / (key+'.glb')
    export_static(path, assemble, "SSA / Sus v3.2", sus_suit=army)


def export_static(path, assemble, generator, skin_dir=None, sus_suit=None):
    """Pack a character with its own skin maps and the shared fabric library."""
    key = path.stem
    raw = bytearray()
    g = {k:[] for k in ('nodes','meshes','materials','bufferViews','accessors')}
    g.update(asset=dict(version="2.0",generator=generator),scene=0,
             scenes=[dict(name=key,nodes=[0])])
    g['nodes'].append(dict(name=key,children=[]))
    def block(b):
        raw.extend(bytes(-len(raw)%4))
        g['bufferViews'].append(dict(buffer=0,byteOffset=len(raw),byteLength=len(b)))
        raw.extend(b)
        return len(g['bufferViews'])-1
    def acc(data,d=3,idx=False):
        vals=[x for row in data for x in row]
        fmt,ty=('H',5123) if idx and max(vals)<65536 else ('I',5125) if idx else ('f',5126)
        b=block(struct.pack('<%d%s'%(len(vals),fmt),*vals))
        g["bufferViews"][b]["target"]=34963 if idx else 34962
        spec=dict(bufferView=b,componentType=ty,count=len(vals)//d,type={1:'SCALAR',2:'VEC2',3:'VEC3',4:'VEC4'}[d])
        if not idx:
            spec.update(min=[min(a) for a in zip(*data)],max=[max(a) for a in zip(*data)])
        g['accessors'].append(spec)
        return len(g['accessors'])-1
    g.update(images=[],textures=[],samplers=[
        dict(magFilter=9729,minFilter=filter_mode,wrapS=mode,wrapT=mode)
        for mode,filter_mode in [(33071,9987),(10497,9987),(33071,9729)]])
    maps={}
    def texid(kind):
        if kind not in maps:
            filename={'camo':'materials/camo_hi.png','portrait':'concept.png',
                      'cotton':'materials/cotton_hi.png'}.get(kind,f'materials/{kind}.png')
            n=len(g['images'])
            source = skin_dir / (kind+'.png') if skin_dir and kind.startswith('skin') else HERE/filename
            g['images'].append(dict(bufferView=block(source.read_bytes()),mimeType="image/png",name=kind))
            g['textures'].append(dict(source=n,sampler=2 if kind=='skin' else int(kind in ['camo','cotton','weave'])))
            maps[kind]=n
        return maps[kind]
    materials={}
    groups={}
    def mesh(name,color,verts,faces,uv=None,rough=.84,texture=None,colors=None):
        if not verts or not faces: return
        if uv is not None and not texture: texture='portrait'
        matkey=(color,texture,rough)
        if matkey not in materials:
            c=[(int(color[i:i+2],16)/255)**2.2 for i in [1,3,5]]
            pbr=dict(baseColorFactor=c+[1],roughnessFactor=rough,metallicFactor=0.)
            if name=='SpecsLens':
                pbr['baseColorFactor'][3]=.035
            if uv is not None: pbr['baseColorTexture']=dict(index=texid(texture))
            materials[matkey]=len(g['materials'])
            material=dict(name=name,pbrMetallicRoughness=pbr,doubleSided=True)
            if name=='SpecsLens': material['alphaMode']='BLEND'
            if texture=='skin':
                material['normalTexture']=dict(index=texid('skin_normal'),scale=.50)
                pbr['metallicRoughnessTexture']=dict(index=texid('skin_roughness'))
                pbr['roughnessFactor']=.88
            elif texture in ('camo','cotton'):
                material['normalTexture']=dict(index=texid('weave'),scale=.68 if texture=='camo' else .43)
            g['materials'].append(material)
        ix=[(f[0],f[j],f[j+1]) for f in faces for j in range(1,len(f)-1)]
        assert all(0<=i<len(verts) for f in ix for i in f),name
        obj='Head' if name in ('Face','Ear_L','Ear_R','ChinHair') else 'Frames' if name.startswith('Specs') else 'Hair' if name.startswith('Lock') else 'Body'
        if obj not in groups: groups[obj]={}
        v,ind,tc,shade=groups[obj].setdefault(materials[matkey],([],[],[],[]))
        if colors is not None:
            assert len(colors)==len(verts)
            shade.extend(colors)
        else:
            for x,y,z in verts:
                f=1.
                if name=='Face' and sus_suit is False:
                    f-=.19*exp(-((y-1.78)/.027)**2)+.085*exp(-((y-1.732)/.006)**2)
                if name=='Face' and sus_suit is not None:
                    f-=.16*exp(-((y-(1.592 if sus_suit else 1.544))/.018)**2)
                shade.append((f,)*3)
        offset=len(v)
        ind.extend(tuple(i+offset for i in tri) for tri in ix)
        v.extend(verts)
        if uv is not None:
            assert len(uv)==len(verts)
            tc.extend(uv)
    assemble(mesh)
    batches_flat=[(m,batch) for batches in groups.values() for m,batch in batches.items()]
    positions=array('f')
    directions=array('f')
    indices=array('I')
    for mat,(v,idx,uv,shade) in batches_flat:
        offset=len(positions)//3
        positions.extend(k for p in v for k in p)
        directions.extend(k for p in normals(v,idx) for k in p)
        if g['materials'][mat].get('alphaMode') != 'BLEND':
            indices.extend(k+offset for tri in idx for k in tri)
    payload=struct.pack('<II',len(positions)//3,len(indices)//3)+positions.tobytes()+directions.tobytes()+indices.tobytes()
    with tempfile.TemporaryDirectory() as tmp:
        binary=str(Path(tmp)/'contact')
        subprocess.run(['c++','-std=c++17','-O3',str(HERE/'materials/contact.cpp'),'-o',binary],check=True)
        ao=array('f',subprocess.run([binary],input=payload,capture_output=True,check=True).stdout)
    assert len(ao)*3==len(positions)
    base=0
    total=0
    for name,batches in groups.items():
        prim=[]
        for m,(v,idx,uv,shade) in batches.items():
            factor={'Head':.63,'Hair':.44,'Body':.96,'Frames':.6}[name]
            shade=[tuple(c*max(.25,1-factor*ao[base+i]) for c in col) for i,col in enumerate(shade)]
            nv=[tuple(directions[j:j+3]) for j in range(base*3,(base+len(v))*3,3)]
            base+=len(v)
            a=dict(POSITION=acc(v),NORMAL=acc(nv))
            if any(c!=(1.,1.,1.) for c in shade): a["COLOR_0"]=acc(shade)
            if uv: a["TEXCOORD_0"]=acc(uv,2)
            if 'normalTexture' in g['materials'][m]:
                a["TANGENT"]=acc(tangents(v,idx,uv,nv),4)
            prim.append(dict(attributes=a,indices=acc(idx,1,True),material=m))
            total+=len(idx)
        g['nodes'][0]['children'].append(len(g['nodes']))
        g['nodes'].append(dict(name=name,mesh=len(g['meshes'])))
        g['meshes'].append(dict(name=name,primitives=prim))
    raw.extend(bytes(-len(raw)%4))
    g['buffers']=[dict(byteLength=len(raw))]
    meta=json.dumps(g,separators=(',',':'),allow_nan=False).encode()
    meta+=b' '*(-len(meta)%4)
    data=struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(raw),len(meta),b'JSON')+meta+struct.pack('<I4s',len(raw),b'BIN\0')+raw
    path.write_bytes(data)
    print(path, total, 'triangles',len(data),'bytes')


if __name__=="__main__":
    if '--head' not in sys.argv:
        subprocess.run(['node',str(HERE/'materials'/'fabric.cjs')],check=True)
    for a in [True,False]: export(a,'--head' in sys.argv)
