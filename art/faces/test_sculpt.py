"""Test actual exported geometry and morph channels, independent of the generator."""
from pathlib import Path
import json
import struct
import sys
import numpy as np

ROOT = Path(__file__).resolve().parents[2] / 'game/characters'
MODELS = {'slavon/slavon':1.50, 'sus/sus_army':1.84, 'sus/sus_civil':1.8650166,
          'npc/soldier':1.8, 'npc/civilian':1.74}


def check(path, expected):
    data = path.read_bytes()
    length = struct.unpack_from('<I',data,12)[0]
    g = json.loads(data[20:20+length])
    def array(i):
        a = g['accessors'][i]
        v = g['bufferViews'][a['bufferView']]
        n = {'SCALAR':1,'VEC2':2,'VEC3':3,'VEC4':4}[a['type']]
        dtype = {5123:'<u2',5125:'<u4',5126:'<f4'}[a['componentType']]
        start = 28+length+v.get('byteOffset',0)+a.get('byteOffset',0)
        return np.frombuffer(data,dtype,a['count']*n,start).reshape(-1,n)
    meshes = {n['name']:n for n in g['nodes'] if 'mesh' in n}
    assert {'Head','Hair','Brows','Lashes','Mouth','Eye_L','Eye_R'} <= meshes.keys()
    lo, hi, count = 10., -10., 0
    for name,node in meshes.items():
        offset = np.array(node.get('translation',[0,0,0]))
        mesh = g['meshes'][node['mesh']]
        for prim in mesh['primitives']:
            a = prim['attributes']
            pt = array(a['POSITION']).astype(float)
            assert np.isfinite(pt).all()
            lo = min(lo, pt[:,1].min()+offset[1])
            hi = max(hi, pt[:,1].max()+offset[1])
            tri = array(prim['indices']).reshape(-1,3)
            count += len(tri)
            if name not in ('Head','Eye_L','Eye_R','Mouth'):
                continue
            p,q,r = pt[tri].transpose(1,0,2)
            cross = np.cross(q-p,r-p)
            assert np.all(np.linalg.norm(cross,axis=1)>1.e-16), name
            assert np.sum((p-pt.mean(0))*cross)>0, name
            assert np.all(np.sum(array(a['NORMAL'])[tri].sum(1)*cross,axis=1)>0), name
            # Weld UV splits, then require exactly two opposing uses of every edge.
            _,weld = np.unique(pt,axis=0,return_inverse=True)
            indices = weld.reshape(-1)[tri]
            edges = np.stack((indices,np.roll(indices,-1,1)),2).reshape(-1,2)
            _,freq = np.unique(np.sort(edges,1),axis=0,return_counts=True)
            assert np.all(freq==2) and len(np.unique(edges,axis=0))==len(edges), name
            if name!='Head':
                continue
            head = pt
            assert (array(a['COLOR_0'])==1).all()
            assert len(tri)<40000 and np.ptp(pt[:,2])>.155
            face = g['materials'][prim['material']]
            assert 'normalTexture' in face and 'metallicRoughnessTexture' in face['pbrMetallicRoughness']
            names = mesh['extras']['targetNames']
            assert names==['Blink_L','Blink_R','JawOpen','Smile','BrowUp']
            for label,channel in zip(names,prim['targets'],strict=True):
                d = array(channel['POSITION'])
                assert np.isfinite(d).all() and np.max(np.linalg.norm(d,axis=1))>.0005
                assert np.allclose(d,d[np.unique(pt,axis=0,return_index=True)[1]][weld.ravel()])
                if label.startswith('Blink'):
                    side = 1 if label.endswith('L') else -1
                    assert pt[np.argmax(np.abs(d[:,1])),0]*side>0, label
    pivots = np.array([meshes[k]['translation'] for k in ('Eye_L','Eye_R')])
    assert .04 < pivots[0,0]-pivots[1,0] < .085
    assert abs(lo)<1.e-5 and abs(hi-expected)<1.e-5, (lo,hi)
    print(path.stem, count, 'triangles,',round(hi-lo,5),'m')
    return head


if __name__=='__main__':
    heads = {key:check(Path(sys.argv[1])/(Path(key).name+'.glb') if len(sys.argv)>1
                        else ROOT/(key+'.glb'), height) for key,height in MODELS.items()}
    assert np.array_equal(heads['sus/sus_army'],heads['sus/sus_civil'])
