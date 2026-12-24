"""Indexed geometry in metres, right-handed with +Y up, glTF winding."""
from itertools import product
from math import ceil, sqrt, cos, sin, tau


def add(a, b):
    return (a[0]+b[0], a[1]+b[1], a[2]+b[2])


def sub(a, b):
    return (a[0]-b[0], a[1]-b[1], a[2]-b[2])


def mul(v, k):
    return (v[0]*k, v[1]*k, v[2]*k)


def cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def length(a):
    return sqrt(sum(x*x for x in a))


def unit(v):
    return mul(v, 1/length(v))


AXES = ((1,0,0), (0,1,0), (0,0,1))


def perpendicular(n):
    return unit(cross(n, AXES[0 if abs(n[0]) < 0.8 else 1]))


class Model:
    def __init__(self):
        self.groups = {}
        self.materials = {}
        self.name = None

    def group(self, name):
        self.name = name
        self.groups.setdefault(name, {})

    def material(self, name, color, rough=0.5, metal=0, texture=None, light=0):
        self.materials[name] = (color, rough, metal, texture, light)

    def batch(self, mat):
        assert mat in self.materials, mat
        return self.groups[self.name].setdefault(mat, ([], [], [], []))

    def face(self, mat, center, right, up, step=None, uv=None):
        """Rectangle with an optional subgrid for interpolating soft occlusion."""
        pos, normals, coords, idx = self.batch(mat)
        n = unit(cross(right, up))
        w, h = length(right), length(up)
        nx, ny = (ceil(w/step), ceil(h/step)) if step else (1,1)
        if uv is None:
            tile = {'rubber': 0.32, 'wood': 1.15, 'paint': 1.64}.get(self.materials[mat][3], 1)
            u0 = (center[0]+center[2])/tile
            v0 = (center[1]+center[2])/tile
            uv = (u0, v0, u0+w/tile, v0+h/tile)
        else:
            u0, v0 = uv[:2]
        rotate = self.materials[mat][3] == 'wood' and w > h
        offset = len(pos)
        for j in range(ny+1):
            v = v0 + (uv[3]-v0)*(1-j/ny)
            for i in range(nx+1):
                u = u0 + (uv[2]-u0)*i/nx
                coords.append((v,u) if rotate else (u,v))
                pos.append(add(center, add(mul(right,i/nx-.5), mul(up,j/ny-.5))))
                normals.append(n)
                if i < nx and j < ny:
                    a = offset+j*(nx+1)+i
                    b = a+nx+1
                    idx.extend(((a,a+1,b+1), (a,b+1,b)))

    def box(self, mat, center, size, bevel=0, step=None):
        b = min(bevel, min(size)*.46)
        d = tuple(s-2*b for s in size)
        for k, axis in enumerate(AXES):
            i, j = (k+1)%3, (k+2)%3
            for sign in (-1,1):
                c = add(center, mul(axis, size[k]*.5*sign))
                self.face(mat, c, mul(AXES[i], d[i]*sign), mul(AXES[j], d[j]), step)
            if b:
                for s,t in product((-1,1), repeat=2):
                    a, e = mul(AXES[i],s), mul(AXES[j],t)
                    c = add(center, add(mul(a,(size[i]-b)/2),mul(e,(size[j]-b)/2)))
                    self.face(mat, c, mul(sub(e,a),b), mul(axis,d[k]*s*t))
        if b:
            pos, normals, coords, idx = self.batch(mat)
            for x,y,z in product((-1,1), repeat=3):
                n = (x,y,z)
                p = add(center, tuple(.5*s*r for s,r in zip(n,d)))
                a = len(pos)
                pos.extend(add(p,mul(axis,b*s)) for axis,s in zip(AXES,n))
                normals.extend([unit(n)]*3)
                coords.extend(((0,0),(b,0),(0,b)))
                idx.append((a,a+1,a+2) if x*y*z>0 else (a,a+2,a+1))

    def rod(self, mat, a, b, radius, sides=10):
        self.tube(mat, (a,b), radius, sides)

    def tube(self, mat, points, radius, sides=6, closed=False):
        pos, normals, coords, idx = self.batch(mat)
        count = len(points)
        tangents = [unit(sub(points[(i+1)%count if closed else min(i+1,count-1)],
                             points[i-1 if closed else max(i-1,0)])) for i in range(count)]
        u = perpendicular(tangents[0])
        base = len(pos)
        dist = 0
        for i, t in enumerate(tangents):
            v = unit(cross(t,u))
            u = cross(v,t)
            if i:
                dist += length(sub(points[i],points[i-1]))
            for k in range(sides):
                angle = tau*k/sides
                n = add(mul(u,cos(angle)),mul(v,sin(angle)))
                pos.append(add(points[i], mul(n,radius)))
                normals.append(n)
                coords.append((k/sides, dist))
                if i+1<count or closed:
                    a = base + sides*i
                    b = base + sides*((i+1)%count)
                    l = (k+1)%sides
                    idx.extend(((a+k,a+l,b+l), (a+k,b+l,b+k)))
        if not closed:
            for i,sign in [(0,-1), (count-1,1)]:
                a = len(pos)
                h = base + sides*i
                pos.extend(pos[h:h+sides])
                normals.extend([mul(tangents[i],sign)]*sides)
                coords.extend((radius*cos(tau*k/sides),radius*sin(tau*k/sides)) for k in range(sides))
                for k in range(1,sides-1):
                    idx.append((a,a+k,a+k+1) if sign>0 else (a,a+k+1,a+k))

    def ball(self, mat, center, radius, sides=20, rings=12):
        pos, normals, coords, idx = self.batch(mat)
        for j in range(rings+1):
            phi = tau*(.25-.5*j/rings)
            h = len(pos)
            for i in range(sides+1):
                theta = tau*i/sides
                n = (cos(phi)*sin(theta),sin(phi),cos(phi)*cos(theta))
                pos.append(add(center, mul(n,radius)))
                normals.append(n)
                coords.append((i/sides,j/rings))
                if j and i<sides:
                    a, b = h+i, h+i-sides-1
                    if j<rings:
                        idx.append((a,a+1,b))
                    if j>1:
                        idx.append((b,a+1,b+1))

