"""Pigment is sampled in anatomical coordinates before the arm is posed."""
import hands
import lower
from head import ease


def build(mesh):
    def pose(p):
        x,y,z=p
        if x<0:
            # Give the right forearm a little space at the hip.
            a=ease((1.26-y)/.38)
            x-=.020*a
            z+=.018*a
        return lower.stance(x,y,z)

    def skin(name, color, verts, faces, rough, colors):
        if name.endswith('Nails'):
            mesh(name, '#eab9ac', [pose(p) for p in verts],faces,rough=rough,colors=colors)
            return
        # The shared arm loft has mirrored pairs of disconnected components.
        # Identify them topologically rather than by hard-coded vertex offsets.
        neighbours=[set() for _ in verts]
        for face in faces:
            for i in face:
                neighbours[i].update(face)
        part={}
        groups=[]
        for i in range(len(verts)):
            if i in part:
                continue
            q=[i]
            ids=[]
            while q:
                k=q.pop()
                if k in part:
                    continue
                ids.append(k)
                part[k]=len(groups)
                q.extend((u for u in neighbours[k] if u not in part))
            groups.append((sorted(ids), []))
        assert len(groups)==12
        for f in faces:
            groups[part[f[0]]][1].append(f)
        for group,(ids,polys) in enumerate(groups):
            right=verts[ids[0]][0]<0
            digit=group//2-1
            if not right or digit==4:
                mesh('Arm','#e3a68a',[pose(verts[i]) for i in ids],
                     [tuple(i-ids[0] for i in f) for f in polys],rough=rough,
                     colors=[colors[i] for i in ids])
                continue
            n=32 if digit<0 else 16
            rows=(len(ids)-2)//n
            assert rows*n+2==len(ids) and ids[-1]-ids[0]+1==len(ids)
            centers=[sum(verts[i][1] for i in ids[n*j:n*(j+1)])/n for j in range(rows)]
            lookup={}
            tc=[]; xyz=[]; tint=[]; tris=[]
            for poly in polys:
                # Duplicate the inward-facing seam to avoid wrapping triangles.
                around=[(.75-(i-ids[0])%n/n)%1. for i in poly]
                cut=max(around)-min(around)>.5
                face=[]
                for i,u in zip(poly,around):
                    j=(i-ids[0])//n
                    if cut and u<.5:
                        u+=1.
                    if j>=rows:
                        u=0.
                        j=0 if i==ids[-2] else rows-1
                    if (i,u) not in lookup:
                        lookup[i,u]=len(xyz)
                        xyz.append(pose(verts[i]))
                        tint.append(colors[i])
                        if digit<0:
                            height=1000*centers[j]-6*ease((1.15-centers[j])/.3)
                            tc.append((u,max(1.,(1310-height)*2.8)/2048))
                        else:
                            ratio=(centers[0]-centers[j])/(centers[0]-centers[-1])
                            tc.append(((digit+u)*.25,(1600+420*ratio)/2048))
                    face.append(lookup[i,u])
                tris.append(tuple(face))
            mesh('Tattoo','#ffffff',xyz,tris,uv=tc,texture='ink',rough=rough,colors=tint)
    hands.build(skin,False)
