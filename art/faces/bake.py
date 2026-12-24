"""Generate new tangent-space pore detail and unlit pigment maps for the rig."""
import struct, subprocess, zlib, binascii, sys
from pathlib import Path
import numpy as np
from sculpt import HERE,sculpt

def png(rgb):
    h,w,_=rgb.shape
    def chunk(t,x):
        return struct.pack('>I',len(x))+t+x+struct.pack('>I',binascii.crc32(t+x))
    buf=np.zeros((h,w*3+1),np.uint8)
    buf[:,1:]=rgb.reshape(h,w*3)
    buf[:,4:]-=buf[:,1:-3].copy()
    buf[:,0]=1
    return (b'\x89PNG\r\n\x1a\n'+chunk(b'IHDR',struct.pack('>IIBBBBB',w,h,8,2,0,0,0))+
            chunk(b'IDAT',zlib.compress(buf.tobytes(),4))+chunk(b'IEND',b''))
def shared(key):
    return 'sus' if key.startswith('sus_') else key
def bake(key,cache):
    kind=['slavon','sus','soldier','civilian'].index(shared(key))
    W=4096 if kind<2 else 2048
    target=cache/shared(key)
    target.mkdir(exist_ok=True,parents=True)
    p,ix,uv,ft,w,*_=sculpt(key)
    # Split the welds in 2D only. Each UV corner belongs to one source vertex.
    ids=np.zeros(len(uv),np.int32)
    ids[ft]=ix
    assert (ids[ft]==ix).all()
    points=np.column_stack([uv,p[0,ids],w[ids]]).astype('<f4')
    data=f'{len(uv)} {len(ft)} {W} {kind}\n'.encode()+points.tobytes()+ft.astype('<i4').tobytes()
    out=subprocess.run([str(cache/'surface')],input=data,stdout=subprocess.PIPE,check=True)
    maps=np.frombuffer(out.stdout,np.uint8)
    r=W*W*3
    albedo=maps[:r].reshape(W,W,3)
    normal=maps[r:r*2].reshape(W,W,3)
    if kind==1:
        normal=np.rint(normal.reshape(2048,2,2048,2,3).mean((1,3))).astype('u1')
    for name,rgb in zip(['skin','skin_normal','skin_roughness'],[albedo,normal,maps[2*r:].reshape(1024,1024,3)]):
        (target/(name+'.png')).write_bytes(png(rgb))
    print(target,flush=True)
def compile_shader(cache):
    cache.mkdir(exist_ok=True,parents=True)
    subprocess.run(['c++','-std=c++17','-O3',str(HERE/'surface.cpp'),'-o',str(cache/'surface')],check=True)
if __name__=='__main__':
    dest=Path(sys.argv[1])
    compile_shader(dest)
    for k in sys.argv[2:]:bake(k,dest)
