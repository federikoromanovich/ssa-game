"""Rebuild university_gym.glb on macOS with Python 3 and Command Line Tools."""
from array import array
from pathlib import Path
from math import exp
import json
import os
import struct
import subprocess
from tempfile import TemporaryDirectory
import zlib

import architecture
import equipment
import kit
from mesh import Model

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
OUT = PROJECT / "game/locations/gym/university_gym.glb"


def compile_tool(name, dest):
    exe = dest / name
    subprocess.run(["clang++", "-std=c++17", "-O3", "-Wall", "-Wextra", "-Wpedantic",
                    "-pthread", HERE / (name+".cpp"), "-o", exe], check=True)
    return exe


def png(data, size):
    def chunk(tag, b):
        return struct.pack(">I", len(b))+tag+b+struct.pack(">I", zlib.crc32(tag+b))

    stride = size*3
    assert len(data) == stride*size
    pixels = b"".join(b"\0"+data[i:i+stride] for i in range(0,len(data),stride))
    header = struct.pack(">IIBBBBB", size,size,8,2,0,0,0)
    return (b"\x89PNG\r\n\x1a\n" + chunk(b"IHDR", header) +
            chunk(b"IDAT", zlib.compress(pixels, 4)) + chunk(b"IEND", b""))


def textures(dest):
    subprocess.run([compile_tool("court",dest), dest],check=True)
    subprocess.run([compile_tool("tiles",dest), dest],check=True)
    subprocess.run(["swift", HERE/"signs.swift", dest/"signs.png"], cwd=PROJECT, check=True,
                   env={**os.environ, "CLANG_MODULE_CACHE_PATH": str(dest/"clang")})
    for name in ("court","varnish","wood","rubber","paint"):
        raw = (dest/(name+".rgb")).read_bytes()
        (dest/(name+".png")).write_bytes(png(raw,4096 if name in ("court","varnish") else 1024))


def bake(g, dest):
    vertices, normals, triangles = array("f"), array("f"), array("I")
    for group in g.groups.values():
        for pos,norm,uv,faces in group.values():
            start = len(vertices)//3
            vertices.extend(k for p in pos for k in p)
            normals.extend(k for n in norm for k in n)
            triangles.extend(start+i for f in faces for i in f)
    nv, nt = len(vertices)//3, len(triangles)//3
    print(nv, "vertices,", nt, "triangles", flush=True)
    stream = struct.pack("<II", nv,nt)+vertices.tobytes()+normals.tobytes()+triangles.tobytes()
    values = subprocess.check_output([compile_tool("occlusion",dest)], input=stream)
    assert len(values)==nv*4
    (dest/"ao.bin").write_bytes(values)


def bounce(p, n, visible):
    # A gentle gradient towards the window bays and warm bounce off the floor.
    x,y,z = p
    ao = .23+.77*visible**1.48
    edge = min(4-abs(x),5-abs(z))
    fill = .88 - .16*max(0,n[0]) + .06*n[1] - .12*max(0,x/4)
    fill *= 1-.17*exp(-max(0,edge)*2)-.08*max(0,min(y,5.55)-4)
    glow = max(0,-n[1])*.082 + .06*exp(-max(y,0)*1.6)
    return tuple(max(0,min(255,round(255*ao*t))) for t in (fill+glow,fill+.37*glow,fill-.36*glow))+(255,)


def glb(g, dest, *, output=OUT, scene_name="UniversityGym", tint_vertex=bounce,
        repeating=("paint","wood","rubber"), finish=None, tangents=None, configure=None):
    visible = iter(array('f', (dest/"ao.bin").read_bytes()))
    raw = bytearray()
    doc = {k: [] for k in ("nodes","meshes","materials","bufferViews","accessors","images","textures")}
    doc.update(asset=dict(version="2.0", generator="SSA / "+scene_name),
               scene=0, scenes=[dict(name=scene_name,nodes=[])],
               samplers=[dict(magFilter=9729,minFilter=9987,wrapS=k,wrapT=k) for k in (10497,33071)])

    def item(key, **data):
        doc[key].append(data)
        return len(doc[key])-1

    def block(b, **fields):
        raw.extend(bytes(-len(raw)%4))
        loc = item("bufferViews", buffer=0,byteOffset=len(raw),byteLength=len(b),**fields)
        raw.extend(b)
        return loc

    def acc(data, kind, fmt='f', **fields):
        b = array(fmt,(x for row in data for x in row)).tobytes()
        geo = kind != "SCALAR"
        return item("accessors", bufferView=block(b,target=34962 if geo else 34963),
                    componentType={"f":5126,"I":5125,"H":5123,"B":5121}[fmt],
                    count=len(data) if geo else 3*len(data), type=kind, **fields)

    images = {}
    def texture(name):
        if name not in images:
            source = HERE if name in ("campus","prints") else dest
            i = item("images", name=name,mimeType="image/png",
                     bufferView=block((source/(name+".png")).read_bytes()))
            images[name] = item("textures",source=i,sampler=int(name not in repeating))
        return dict(index=images[name])

    mats = {}
    for key,(tint,rough,metal,tex,light) in g.materials.items():
        color = [(v/255)**2.2 for v in bytes.fromhex(tint[1:])]
        pbr = dict(baseColorFactor=color+[1],roughnessFactor=rough,metallicFactor=metal)
        extras = {}
        if tex:
            pbr["baseColorTexture"] = texture(tex)
        if tex == "court":
            pbr["metallicRoughnessTexture"] = texture("varnish")
            extras["occlusionTexture"] = texture("varnish")
        if finish:
            finish(tex, pbr, extras, texture)
        if light:
            extras["emissiveFactor"] = [min(1,x*light) for x in color]
            if tex:
                extras["emissiveTexture"] = texture(tex)
        mats[key] = item("materials",name=key,pbrMetallicRoughness=pbr,**extras)

    for name,group in g.groups.items():
        primitives = []
        for mat,(points,normals,uv,faces) in group.items():
            colors = [tint_vertex(p,n,next(visible)) for p,n in zip(points,normals)]
            attrs = dict(POSITION=acc(points,"VEC3",min=list(map(min,zip(*points))),
                                     max=list(map(max,zip(*points)))),
                         NORMAL=acc(normals,"VEC3"),
                         COLOR_0=acc(colors,"VEC4","B",normalized=True))
            if g.materials[mat][3]:
                attrs["TEXCOORD_0"] = acc(uv,"VEC2")
            if tangents and g.materials[mat][3] in tangents:
                attrs["TANGENT"] = acc(tangents[g.materials[mat][3]](normals),"VEC4")
            indices = acc(faces,"SCALAR","H" if len(points)<65536 else "I")
            primitives.append(dict(attributes=attrs, indices=indices, material=mats[mat]))
        mesh = item("meshes",name=name,primitives=primitives)
        doc["scenes"][0]["nodes"].append(item("nodes",name=name,mesh=mesh))
    assert next(visible,None) is None
    raw.extend(bytes(-len(raw)%4))
    doc["buffers"] = [dict(byteLength=len(raw))]
    if configure:
        configure(doc)
    meta = json.dumps(doc,separators=(',',':')).encode()
    meta += b' '*(-len(meta)%4)
    head = struct.pack('<4sIII4s',b'glTF',2,28+len(meta)+len(raw),len(meta),b'JSON')
    output.write_bytes(head+meta+struct.pack('<I4s',len(raw),b'BIN\0')+raw)
    print(output, output.stat().st_size, "bytes")


def model():
    g = Model()
    equipment.build(g)
    architecture.build(g)
    kit.build(g)
    return g


if __name__ == "__main__":
    with TemporaryDirectory() as work:
        dest = Path(work)
        g = model()
        textures(dest)
        bake(g, dest)
        glb(g, dest)
