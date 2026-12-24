"""Regression checks on the actual embedded GLB. No model generator imports."""
from collections import Counter
import json
import math
from pathlib import Path
import struct
import sys


DEFAULT = Path(__file__).resolve().parents[2] / "game/characters/slavon/slavon.glb"


def inspect(path):
    data = path.read_bytes()
    magic, version, size, length = struct.unpack_from("<4sIII", data)
    assert (magic, version, size) == (b"glTF", 2, len(data))
    gltf = json.loads(data[20:20+length])
    raw = memoryview(data)[28+length:]

    def values(index):
        accessor = gltf["accessors"][index]
        view = gltf["bufferViews"][accessor["bufferView"]]
        start = view.get("byteOffset", 0) + accessor.get("byteOffset", 0)
        code = {5123: "H", 5125: "I", 5126: "f"}[accessor["componentType"]]
        width = {"SCALAR":1, "VEC2":2, "VEC3":3, "VEC4":4}[accessor["type"]]
        assert "byteStride" not in view
        rows = list(struct.iter_unpack("<"+width*code, raw[start:start+view["byteLength"]]))
        assert len(rows) == accessor["count"]
        return rows

    issues = []
    count = 0
    low, high = math.inf, -math.inf
    head = False
    for node in gltf["nodes"]:
        if "mesh" not in node:
            continue
        part = gltf["meshes"][node["mesh"]]
        dy = node.get("translation", [0,0,0])[1]
        for primitive in part["primitives"]:
            attributes = primitive["attributes"]
            name = gltf["materials"][primitive["material"]]["name"]
            points = values(attributes["POSITION"])
            norms = values(attributes["NORMAL"])
            indices = [i for i, in values(primitive["indices"])]
            assert len(norms) == len(points) and len(indices) % 3 == 0
            low = min(low, dy + min(p[1] for p in points))
            high = max(high, dy + max(p[1] for p in points))
            collapsed = flipped = 0
            is_skin = part["name"] == "Head"
            if is_skin:
                head = True
                # Collapse only coincident UV seams, with 0.1 micrometre tolerance.
                keys = [tuple(round(x*1e7) for x in p) for p in points]
                edges = Counter()
                if min(c[0] for c in values(attributes["COLOR_0"])) < .74:
                    issues.append("strong baked skin shadow")
            for offset in range(0,len(indices),3):
                i,j,k = indices[offset:offset+3]
                a,b,c = points[i], points[j], points[k]
                x,y,z = b[0]-a[0], b[1]-a[1], b[2]-a[2]
                u,v,w = c[0]-a[0], c[1]-a[1], c[2]-a[2]
                nx,ny,nz = y*w-z*v, z*u-x*w, x*v-y*u
                area2 = nx*nx+ny*ny+nz*nz
                if not math.isfinite(area2) or area2 < 1e-32:
                    collapsed += 1
                if sum(nx*norms[m][0]+ny*norms[m][1]+nz*norms[m][2] for m in (i,j,k)) < 0:
                    flipped += 1
                if is_skin:
                    for m,n in ((i,j),(j,k),(k,i)):
                        p,q = keys[m],keys[n]
                        edges[(p,q) if p<q else (q,p)] += 1
            if is_skin:
                gaps = sum(1 for n in edges.values() if n != 2)
                if gaps:
                    issues.append(f"{gaps} open or non-manifold head edges")
            if collapsed or flipped:
                issues.append(f"{name} has {collapsed} collapsed and {flipped} normal conflicts")
            count += len(indices)//3
    assert head
    assert all("bufferView" in image for image in gltf["images"])
    if abs(high-1.50)>1e-5 or abs(low)>1e-5 or gltf["nodes"][0]["extras"]["height_m"] != 1.50:
        issues.append("expected a 1.50 m model on the ground")
    print(f"{count} triangles, bounds {low:.5f} to {high:.5f} m")
    if issues:
        raise SystemExit("\n".join(issues))
    print("Geometry, skin and embedded textures passed")


if __name__ == "__main__":
    inspect(Path(sys.argv[1]) if len(sys.argv)>1 else DEFAULT)
