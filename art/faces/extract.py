"""Reduce MakeHuman hm08 CC0 data to a facial control cage with five expression bases."""
from collections import defaultdict
from pathlib import Path
import numpy as np
import sys

HERE = Path(__file__).resolve().parent
path = Path(sys.argv[1])
v, uv, faces, tex = [], [], [], []
for line in (path/'base.obj').read_text().splitlines():
    a = line.split()
    if not a:
        continue
    if a[0]=='v': v.append(tuple(map(float,a[1:])))
    if a[0]=='vt': uv.append(tuple(map(float,a[1:])))
    if a[0]=='g': group=a[1]
    if a[0]=='f' and group=='body':
        f,t = zip(*[(int(k.split('/')[0])-1,int(k.split('/')[1])-1) for k in a[1:]])
        faces.append(f)
        tex.append(t)
v=np.array(v)
uv=np.array(uv)
faces=np.array(faces)
tex=np.array(tex)
def read(name):
    x=np.zeros_like(v)
    r=np.loadtxt(path/(name+'.target'))
    x[r[:,0].astype(int)]=r[:,1:]
    return x
def loop(a,b):
    # Step to the opposite edge at a regular vertex.
    r=[a,b]
    while r[-1]!=a:
        u,w=r[-2:]
        neighbors=set()
        around=faces[(faces==w).any(1)]
        for f in around:
            i=list(f).index(w)
            neighbors.update((f[i-1],f[(i+1)%4]))
        for f in around:
            if u in f: neighbors-=set(f)
        assert len(neighbors)==1
        r.append(int(neighbors.pop()))
    return r[:-1]

neck=loop(803,799)
eyelid=loop(1,54)
lips=loop(455,454)
def flood(cells, start, stop):
    links=defaultdict(list)
    for i,f in enumerate(cells):
        for j,k in enumerate(f):
            links[tuple(sorted((k,f[j-1])))].append(i)
    for j,k in enumerate(stop):
        links.pop(tuple(sorted((k,stop[j-1]))))
    selected=set()
    todo=[np.where((cells==start).any(1))[0][0]]
    while todo:
        i=todo.pop()
        if i in selected: continue
        selected.add(i)
        for j,k in enumerate(cells[i]):
            todo.extend(links[tuple(sorted((k,cells[i,j-1])))])
    return np.array(sorted(selected))

take=flood(faces,881,neck)
faces=faces[take]
tex=tex[take]
inside=flood(faces,690,lips)
lip=np.zeros(len(v));lip[faces[inside]]=1;lip[lips]=.35
# UV islands of the face, deep mouth, neck and inside of each eye are
# packed separately. Keep the welded 3D indices until after subdivision.
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
graph=coo_matrix((np.ones(tex.size),(tex.ravel(),np.roll(tex,1,1).ravel())),shape=(len(uv),len(uv)))
_,comp=connected_components(graph,directed=False)
charts=sorted(np.unique(comp[tex]),key=lambda k:-len(np.unique(tex[comp[tex]==k])))
regions=np.zeros(len(v))
for j,(ch,rect) in enumerate(zip(charts,[(.008,.008,.984,.724),(.01,.752,.29,.232),(.77,.752,.105,.232),(.885,.752,.105,.232),(.32,.752,.43,.232)])):
    idx=np.unique(tex[comp[tex]==ch])
    a=uv[idx][:,::-1]
    uv[idx]=(a-a.min(0))/np.ptp(a,0)*rect[2:]+rect[:2]
    print('chart',j,len(idx),faces[comp[tex]==ch].min())
    if j in (1,2,3):
        regions[faces[comp[tex]==ch]]=j
assert len(charts)==5
base=v+.72*read('male')
eye=base[14598:14670].mean(0)
scale=np.array([240,-240,240])
p=(base-[0,eye[1],eye[2]])*scale+[0,300,150]
targets=np.array([read('eye-left-closure'),read('eye-right-closure'),read('mouth-open'),
                  read('mouth-corner-puller'),read('eyebrows-left-up')+read('eyebrows-right-up')])*scale
ids,q=np.unique(faces,return_inverse=True)
texids,ft=np.unique(tex,return_inverse=True)
from scipy.spatial import cKDTree
opposites=ids[cKDTree(p[ids]).query(p[eyelid]*[-1,1,1])[1]]
np.savez_compressed(HERE/'cage.npz',p=p[ids],faces=q.reshape(-1,4),ft=ft.reshape(-1,4),uv=uv[texids],
                    ids=ids,lids=[opposites,eyelid],neck=neck,lip=lip[ids],areas=regions[ids],d=targets[:,ids])
print(len(ids),len(q),neck,opposites)
