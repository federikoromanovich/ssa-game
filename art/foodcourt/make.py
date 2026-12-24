"""Generate the restaurant, including its world-space collision layout."""
from pathlib import Path
from tempfile import TemporaryDirectory
from math import cos, sin, pi
import os
import subprocess
import sys

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
OUT = PROJECT / 'game/locations/foodcourt'
sys.path.insert(0,str(HERE.parent/'gym'))
import build
from mesh import Model,add

# Node origins are kept at each actor's feet. The lighting pass uses world vertices.
CAST = {
    'Cashier':((-3.15,0,-4.47),.0),
    'Guest':((2.16,0,-.851),pi),
    'Visitor':((-4.44,0,-1.62),.82),
}
CAST.update({k+"Face":v for k,v in CAST.items()})
REPEAT = ('wood','stone','terrazzo','cloth','metal','leather','tile','oak','grain','fibers')


def pack(dest):
    for name in REPEAT:
        directory = dest/'oak' if name in ('oak','fibers','grain') else dest
        fn = 'wood' if name=='oak' else name
        raw = (directory/(fn+'.rgb')).read_bytes()
        width = round((len(raw)/3)**.5)
        (dest/(name+'.png')).write_bytes(build.png(raw,width))


def textures(dest):
    def tool(path):
        source=HERE/path
        exe=dest/source.stem
        subprocess.run(['clang++','-std=c++17','-O3','-Wall','-Wextra','-Wpedantic',
                        source,'-o',exe],check=True)
        return exe

    (dest/'oak').mkdir(exist_ok=True)
    subprocess.run([tool('finish.cpp'),dest],check=True)
    subprocess.run([tool('../embankment/timber.cpp'),dest/'oak','4096'],check=True)
    subprocess.run(['swift',HERE/'display.swift',dest],cwd=PROJECT,check=True,
                   env={**os.environ,'CLANG_MODULE_CACHE_PATH':str(dest/'swcache')})
    pack(dest)


def shading(p,n,visibility):
    f = (.175+.825*visibility**1.8)*(.96+.04*n[1])
    v = round(min(f,1)*255)
    return (v,v,v,255)


def finish(name, pbr, params, texture):
    if name == 'oak':
        pbr['metallicRoughnessTexture'] = texture('grain')
        params['occlusionTexture'] = texture('grain')
        params['normalTexture'] = texture('fibers')


def configure(doc):
    for m in doc['materials']:
        if m["name"].startswith("Palm"):
            m["doubleSided"]=True
        if m['name'] in ('KitchenGlass','Cloche'):
            m.update(alphaMode='BLEND',doubleSided=True)
            m['pbrMetallicRoughness']['baseColorFactor'][3]=.115
    for node in doc['nodes']:
        if node['name'] in CAST:
            pos, yaw = CAST[node['name']]
            node.update(translation=pos, rotation=[0,sin(yaw/2),0,cos(yaw/2)])


def world_bake(g,dest):
    old=[]
    for name,(offset,a) in CAST.items():
        def turn(p):
            x,y,z=p
            return (x*cos(a)+z*sin(a),y,z*cos(a)-x*sin(a))
        for pts,n,uv,faces in g.groups[name].values():
            old.append((pts,n,pts[:],n[:]))
            pts[:] = [add(offset,turn(v)) for v in pts]
            n[:] = [turn(v) for v in n]
    build.bake(g,dest)
    for pts,n,op,on in old:
        pts[:],n[:]=op,on


def assemble(dest):
    import cafe, counter, dining, diners, bounds
    g=Model()
    cafe.make(g,dest)
    counter.counter(g)
    dining.dining(g)
    diners.diners(g)
    # Slightly larger heads match the stylised silhouettes in the art direction.
    for name,height in (("Cashier",1.544),("Guest",1.675),("Visitor",1.581)):
        for pts,_,_,_ in g.groups[name+"Face"].values():
            pts[:] = [(x*1.105,height+(y-height)*1.105,z*1.105) for x,y,z in pts]
    print(list(g.groups),flush=True)
    world_bake(g,dest)
    build.glb(g,dest,output=OUT/'restaurant.glb',scene_name='FoodCourt',
              tint_vertex=shading, repeating=REPEAT,finish=finish,configure=configure,
              tangents={'oak':lambda normals:[(1.,0.,0.,-1.)]*len(normals)})
    bounds.generate(OUT,dining.COLLISIONS,CAST)


if __name__ == '__main__':
    with TemporaryDirectory() as work:
        textures(Path(work))
        assemble(Path(work))
