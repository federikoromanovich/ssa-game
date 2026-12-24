"""Build the stand-alone Slavon GLB with embedded textures and baked contact shadows."""
from pathlib import Path
from math import exp
import json
import struct
import sys
import subprocess
import tempfile
from array import array

HERE = Path(__file__).resolve().parent
SHARED = HERE.parent / "sus"
OUT = HERE.parents[1] / "game/characters/slavon"
sys.path.insert(0,str(SHARED))
from build import normals, tangents
from head import ease, mix
import portrait
import arms
import clothes
import curtains
import watch


def export():
    key="slavon"
    raw = bytearray()
    g = {k:[] for k in ('nodes','meshes','materials','bufferViews','accessors')}
    g.update(asset=dict(version="2.0",generator="SSA / Slavon 1.2"),scene=0,
             extensionsUsed=['KHR_materials_specular'],
             scenes=[dict(name=key,nodes=[0])])
    g['nodes'].append(dict(name=key,children=[],extras=dict(height_m=1.50,weight_kg=42,ink_side="right")))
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
        for mode,filter_mode in [(33071,9987),(10497,9987)]])
    maps={}
    def texid(kind):
        if kind not in maps:
            folder = SHARED if kind in ('cotton','weave') else HERE
            path = folder / 'materials' / (('cotton_hi' if kind=='cotton' else kind)+'.png')
            n=len(g['images'])
            g['images'].append(dict(bufferView=block(path.read_bytes()),mimeType="image/png",name=kind))
            g['textures'].append(dict(source=n,sampler=int(kind in ['cotton','weave'])))
            maps[kind]=n
        return maps[kind]
    materials={}
    groups={}
    def mesh(name,color,verts,faces,uv=None,rough=.84,texture=None,colors=None,metal=0.):
        if not verts or not faces: return
        assert (uv is None)==(texture is None), name
        matkey=(color,texture,rough,metal)
        if matkey not in materials:
            c=[(int(color[i:i+2],16)/255)**2.2 for i in [1,3,5]]
            pbr=dict(baseColorFactor=c+[1],roughnessFactor=rough,metallicFactor=metal)
            if uv is not None: pbr['baseColorTexture']=dict(index=texid(texture))
            materials[matkey]=len(g['materials'])
            material=dict(name=name,pbrMetallicRoughness=pbr,doubleSided=True)
            if texture=='skin':
                material['extensions']={'KHR_materials_specular':dict(specularFactor=.24)}
                material['normalTexture']=dict(index=texid('skin_normal'),scale=.68)
                pbr['metallicRoughnessTexture']=dict(index=texid('skin_roughness'))
                pbr['roughnessFactor']=.88
            elif texture=='cotton':
                material['normalTexture']=dict(index=texid('weave'),scale=.48)
            elif name.startswith('Lock'):
                material['extensions']={'KHR_materials_specular':dict(specularFactor=.43)}
            g['materials'].append(material)
        ix=[(f[0],f[j],f[j+1]) for f in faces for j in range(1,len(f)-1)]
        assert all(0<=i<len(verts) for f in ix for i in f),name
        obj=('Head' if name in ('Face','Ear_L','Ear_R') else 'Hair' if name.startswith('Lock') or name in ('Brows','Lashes')
             else 'Watch' if name=='Watch' else 'RightArm' if name=='Tattoo' else 'Hands' if name in ('Body_Nails','Arm') else 'Clothes')
        if obj not in groups: groups[obj]={}
        v,ind,tc,shade=groups[obj].setdefault(materials[matkey],([],[],[],[]))
        if colors is not None:
            assert len(colors)==len(verts)
            shade.extend(colors)
        else:
            for x,y,z in verts:
                f=1.
                if name=='Face':
                    f-=.025*exp(-((y-1.544)/.018)**2)
                shade.append((f,)*3)
        offset=len(v)
        ind.extend(tuple(i+offset for i in tri) for tri in ix)
        v.extend(verts)
        if uv is not None:
            assert len(uv)==len(verts)
            tc.extend(uv)
    portrait.build(mesh, '--bake' in sys.argv)
    curtains.build(mesh)
    arms.build(mesh)
    clothes.build(mesh)
    watch.build(mesh)
    # Match the actual crown of the hairstyle, including its lifted ends.
    # Head, slim ribcage and shoes are fitted separately. All soles stay at zero.
    crown=max(y for (v,_,_,_) in groups['Hair'].values() for x,y,z in v)
    collar=1.555
    sy=.800
    cranial_y=(1.50-collar*sy)/(crown-collar)
    def fit(obj,x,y,z):
        if obj in ('Head','Hair'):
            f=ease((y-1.563)/.059)
            return (x*mix(.739,.849,f),collar*sy+(y-collar)*cranial_y,z*mix(.739,.874,f))
        shoe=ease((.29-y)/.11)
        return x*(.739+.033*shoe),y*sy,z*(.745+.089*shoe)
    for obj,materials_map in groups.items():
        for v,_,_,_ in materials_map.values():
            v[:]=[fit(obj,*p) for p in v]
    points=[p for parts in groups.values() for (v,_,_,_) in parts.values() for p in v]
    assert abs(min(p[1] for p in points))<.00005 and abs(max(p[1] for p in points)-1.50)<.00001
    print('Height 1.500 m incl. hair, cranium scale',round(cranial_y,3))
    batches_flat=[(m,batch) for batches in groups.values() for m,batch in batches.items()]
    positions=array('f')
    directions=array('f')
    indices=array('I')
    for mat,(v,idx,uv,shade) in batches_flat:
        offset=len(positions)//3
        positions.extend(k for p in v for k in p)
        directions.extend(k for p in normals(v,idx) for k in p)
        indices.extend(k+offset for tri in idx for k in tri)
    payload=struct.pack('<II',len(positions)//3,len(indices)//3)+positions.tobytes()+directions.tobytes()+indices.tobytes()
    with tempfile.TemporaryDirectory() as tmp:
        binary=str(Path(tmp)/'contact')
        subprocess.run(['c++','-std=c++17','-O3',str(SHARED/'materials/contact.cpp'),'-o',binary],check=True)
        ao=array('f',subprocess.run([binary],input=payload,capture_output=True,check=True).stdout)
    assert len(ao)*3==len(positions)
    base=0
    total=0
    for name,batches in groups.items():
        prim=[]
        for m,(v,idx,uv,shade) in batches.items():
            factor={'Head':.19,'Hair':.54,'Clothes':.95,'RightArm':.72,'Hands':.72,'Watch':.72}[name]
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
    OUT.mkdir(exist_ok=True,parents=True)
    path=OUT/(key+'.glb')
    path.write_bytes(data)
    print(path, total, 'triangles',len(data),'bytes')


if __name__=="__main__":
    if not (SHARED/'materials/cotton_hi.png').exists() or not (SHARED/'materials/weave.png').exists():
        subprocess.run(['node',str(SHARED/'materials/fabric.cjs')],check=True)
    if '--bake' in sys.argv or not (HERE/'materials/strands.png').exists():
        subprocess.run(['node',str(HERE/'materials/strands.cjs')],check=True)
    export()
