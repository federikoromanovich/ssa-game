"""Game hair in head.world space. All three cuts retain relief in plain clay.

The short cut follows the finished mesh, including its individual temples.
For long hair we resample the existing combed guides, preserving the original
part, fringe and curl directions. Only the reduced meshes go into the GLBs.
"""
from bisect import bisect_left
from collections import defaultdict
from math import cos, dist, floor, hypot, pi, sin, sqrt, tau
from random import Random

import head
from head import U, ease, mix, world


def _dot(a, b):
    return a[0]*b[0]+a[1]*b[1]+a[2]*b[2]


def _cross(a, b):
    return (a[1]*b[2]-a[2]*b[1], a[2]*b[0]-a[0]*b[2], a[0]*b[1]-a[1]*b[0])


def _unit(a):
    r = sqrt(_dot(a, a)) or 1
    return tuple(x/r for x in a)


def _sub(a, b):
    return tuple(x-y for x, y in zip(a, b))


def _offset(p, n, d):
    return tuple(x+y*d for x, y in zip(p, n))


def _design(p):
    x, y, z = p
    return float(x)/U, 35+(1.84-float(y))/U, (float(z)+.012)/U


_ORIGIN = (0., 245., -12.)


class _Scalp:
    """Radial intersection against the final head, in the portrait frame.

    Six square projections keep the pole and the nape continuous. A ray
    intersects the inner scalp first, even near a projecting upper ear.
    """
    N = 26

    def __init__(self, skull):
        self.bins = defaultdict(list)
        if skull is None:
            return
        vertices, triangles = skull
        points = [_sub(_design(p), _ORIGIN) for p in vertices]
        for i, j, k in triangles:
            p, q, r = points[i], points[j], points[k]
            if min(p[1], q[1], r[1]) > 220:
                continue
            u, v, w = _cross(q, r), _cross(r, p), _cross(p, q)
            det = _dot(u, p)
            if abs(det) < 1e-8:
                continue
            # Cramer's rule factors for the plane and barycentric weights.
            rows = tuple(tuple(a/det for a in b) for b in (u, v, w))
            for axis in range(3):
                sign = 1 if p[axis] >= 0 else -1
                if max(sign*x[axis]-.80*max(map(abs, x)) for x in (p, q, r)) < 0:
                    continue
                a, b = (axis+1)%3, (axis+2)%3
                x, y = zip(*[(z[a]/max(.1, sign*z[axis]), z[b]/max(.1, sign*z[axis]))
                             for z in (p, q, r)])
                for l in self._span(x):
                    for m in self._span(y):
                        self.bins[axis, sign, l, m].append(rows)

    def _span(self, values):
        return range(max(-self.N, floor(min(values)*self.N)),
                     min(self.N, floor(max(values)*self.N))+1)

    def project(self, pos):
        if not self.bins:
            return pos
        d = _sub(pos, _ORIGIN)
        axis = max(range(3), key=lambda k: abs(d[k]))
        sign = 1 if d[axis] >= 0 else -1
        scale = self.N/abs(d[axis])
        a = floor(d[(axis+1)%3]*scale)
        b = floor(d[(axis+2)%3]*scale)
        best = 0.
        for u, v, w in self.bins.get((axis, sign, a, b), ()):
            x, y, z = _dot(u, d), _dot(v, d), _dot(w, d)
            if min(x, y, z) >= -1e-7 and x+y+z > best:
                best = x+y+z
        if best and .65 < best < 1.65:
            return _offset(_ORIGIN, d, 1/best)
        return pos


def _cap_faces(n, rings):
    # Shared pole and circumferential seam. Final row tucks under the skin.
    faces = []
    for j in range(rings):
        for i in range(n):
            k, l = 1+j*n+i, 1+j*n+(i+1)%n
            faces.append((0, k, l) if not j else (k-n, k, l, l-n))
    return faces


_LINE = [(0.,126),(.18,121),(.48,125),(.69,134),(.88,151),(1.04,173),
         (1.13,218),(1.22,255),(1.31,289),(1.37,296),(1.51,286),
         (1.65,291),(1.78,315),(1.94,361),(2.22,405),(2.67,423),(pi,430)]


def _hairline(a):
    u = abs(a)
    i = max(1, bisect_left(_LINE, (u,)))
    p, q = _LINE[i-1:i+1]
    h = (u-p[0])/(q[0]-p[0])
    return mix(p[1], q[1], h) + 2.4*sin(14*a) + 1.15*cos(29*a)


def _crew(mesh, scalp):
    rng = Random(82990)
    rand = rng.uniform
    rows = head.loops()
    heights = [r[4] for r in rows]
    points, faces, shades = [], [], []

    def add(p, value, warmth, blend=0.):
        # Preserve the measured height. Ease the crown into the very short
        # guard length instead of cutting the tips on a horizontal plane.
        x, y, z = p
        if y < 34:
            y = 32.76+1.24**2/(35.24-y)
        points.append(world(x, y, z))
        # A barber's fade exposes more skin between the short shafts. Its
        # pigment changes only at the roots and never darkens the head mesh.
        shades.append(tuple(mix(c*value/scale, 1., blend)
                            for c, scale in zip((warmth, 1., 1./warmth), (4.76, 4.18, 3.13))))

    def surface(a, t):
        # More rows at the pole than a linear Y interpolation would give.
        edge = _hairline(a)
        y = 35+(edge-35)*(sin(t*1.12)/sin(1.12))**2
        j = max(1, bisect_left(heights, y))
        blend = (y-heights[j-1])/(heights[j]-heights[j-1])
        row = tuple(mix(x, z, blend) for x, z in zip(rows[j-1], rows[j]))
        p = scalp.project(head.points(a, row))
        n = _unit((p[0]*1.18, p[1]-245, (p[2]+12)*.97))
        x, h, z = p
        # Light clumping under the individual tufts follows the crown whorl.
        wave = (.46*sin(.35*x+.12*z+.04*h) + .29*sin(.21*z-.07*x+.13*h)
                + .41*sin(.43*x-.21*h-.15*z))
        fall = ease((1.-t)/.155)
        front = ease((cos(a)-.11)/.77)
        length = (3.15 + 1.86*front + wave)*fall
        length *= .20+.80*ease((h-35)/37)
        # Close shave under the arms of the glasses.
        length *= 1-.62*ease((h-200)/73)*ease((x*x-160**2)/4700)
        return p, n, length, fall

    n, m = 176, 31
    p, normal, lift, _ = surface(0, 0)
    add(_offset(p, normal, lift), .50, 1.)
    for j in range(1, m+1):
        for i in range(n):
            a = tau*i/n-pi
            t = j/m
            p, normal, lift, fall = surface(a, t)
            lift += rand(-.36, .34)*fall - 2*ease((t-.962)/.038)
            root_fade = ease((t-.856)/.142)**2
            add(_offset(p, normal, lift), rand(.41, .61)+.18*(1-fall),
                rand(.98, 1.025), root_fade)
    faces.extend(_cap_faces(n, m))

    # A spiral area distribution avoids a regular comb pattern. The extra
    # border samples dissolve into a temple fade below the main silhouette.
    for i in range(15000):
        a = (i*2.39996323+rand(-.011, .011))%tau-pi
        if i < 11600:
            t = sqrt(rand(0., .94))
        else:
            t = rand(.858, .991)
        p, normal, length, fall = surface(a, t)
        x, h, z = p
        bx, bz = x+21., z+57.
        slope = ease((h-54)/130)
        tangent = _unit(((.86*bx-.42*bz)*(1-slope), slope*158,
                         (.86*bz+.42*bx)*(1-slope)))
        # Behind the ear, the direction continues down and into the nape.
        tangent = _unit(_offset(tangent, normal, -_dot(tangent, normal)))
        side = _unit(_cross(tangent, normal))
        tangent = _unit(_offset(tangent, side, rand(-.51, .52)))
        side = _unit(_cross(tangent, normal))
        f = (.27+.73*fall)*(.50+.50*ease((h-35)/21))
        width = rand(.48, 1.63)*(.42+.58*fall)
        span = rand(3.2, 8.6)*f
        root = _offset(p, normal, length-rand(.14, .61))
        ridge = _offset(p, normal, length+rand(.46, 1.17)*f)
        tip = _offset(_offset(p, normal, length+rand(.88, 2.35)*f), tangent, span)
        k = len(points)
        shade, warm = rand(.26, .94), rand(.94, 1.07)
        add(_offset(root, side, -width), shade*.83, warm)
        add(ridge, shade, warm)
        add(_offset(root, side, width), shade*.83, warm)
        add(tip, shade*1.15, warm)
        faces.extend(((k, k+3, k+1), (k+1, k+3, k+2)))
    mesh('Lock_Crew', '#bc8b6a', points, faces, rough=.78, colors=shades)


def _strips(faces):
    """Recover the combed strips, excluding a possible initial scalp."""
    i = next((i for i, f in enumerate(faces)
              if len(f) == 4 and 3 <= f[2]-f[0] < 12), len(faces))
    while i < len(faces):
        first = faces[i][0]
        width = faces[i][2]-first-2
        assert 1 <= width <= 6
        steps = 1
        i += width
        while i < len(faces) and faces[i][0] == first+steps*(width+1):
            steps += 1
            i += width
        yield first, width, steps


def _simplify(points, start, width, steps, target):
    """Keep more samples on curved tips, using error at both strip edges."""
    samples = [0, steps]
    stride = width+1

    def worst(i, j):
        best, index = -1., i
        for k in range(i+1, j):
            t = (k-i)/(j-i)
            for col in (0, width):
                p = points[start+i*stride+col]
                q = points[start+j*stride+col]
                actual = points[start+k*stride+col]
                diff = sum((x+t*(y-x)-z)**2 for x, y, z in zip(p, q, actual))
                if diff > best:
                    best, index = diff, k
        return best, index, i, j

    queue = [worst(0, steps)]
    while len(samples) <= min(steps, target):
        item = max(queue)
        queue.remove(item)
        _, k, i, j = item
        samples.append(k)
        if k-i > 1:
            queue.append(worst(i, k))
        if j-k > 1:
            queue.append(worst(k, j))
    return sorted(samples)


def _civil_guide(comb, verts, start, width, indices):
    """Transport a fresh cross section around the tighter civilian curls."""
    path, radii = [], []
    tip = _design(verts[start+indices[-1]*(width+1)+width//2])
    sign = 1 if tip[0] > 12 else -1
    weight = ease((tip[2]-111)/43)*ease((126-abs(tip[0]))/56)
    jitter = sin(start*1.623)
    drift = cos(start*5.313)
    for k in indices:
        i = start+k*(width+1)
        p, q = _design(verts[i]), _design(verts[i+width])
        center = tuple((x+y)*.5 for x, y in zip(p, q))
        normal = _unit(_sub(center, _ORIGIN))
        r = dist(p, q)*.5
        center = _offset(center, normal, r*(.40 if width > 1 else .09))
        x, y, z = center
        if weight:
            # Sweep the fringe away from the centre part. Keep the final
            # tangent moving across the brow rather than doubling back.
            f = k/indices[-1]
            angle = pi*.5*f
            lateral = abs(tip[0])
            end = 19 + .92*lateral + jitter*7
            tx = 9+sign*end*(.58*sin(angle)+.42*f*f)+drift*4
            ty = 53+(.51*tip[1]+24+11*drift+sign*4)*f-11*sin(pi*f)
            tz = 149+43*sin(angle)+14*sin(pi*f)+jitter*5-tx*tx*.0024
            center = tuple(mix(b, t, weight) for b, t in zip(center, (tx, ty, tz)))
            normal = _unit(_sub(center, _ORIGIN))
        path.append((center, normal))
        radii.append(r)
    result = []
    for j, (center, normal, across, limit) in enumerate(comb(path)):
        r = min(radii[j], .59*limit)
        result.append((center, normal, across, r))
    return result


def _fringe(points, cells, shades):
    """Short independent tips bridge the exposed centre of the civil part."""
    rng = Random(8635)
    rand = rng.uniform
    for i in range(58):
        x0 = rand(1., 19.)
        x1 = rand(-27., 27.)
        y1 = rand(128., 163.)
        bias = rand(-5., 8.)
        bow = rand(-13., 9.)
        width = rand(1.7, 3.8) if i < 10 else rand(.35, 1.07)
        cols = 2 if i < 10 else 1
        shade = rand(.36, .79)
        for j in range(11):
            f = j/10
            x = mix(x0, x1, f)+bow*sin(f*pi)
            y = mix(62., y1, f)
            z = 151+36*sin(f*pi*.58)+17*sin(f*pi)+bias-6*f**4-.002*x*x
            r = width*(.55+.58*sin(f*pi))*(1-.955*f**3)
            for col in range(cols+1):
                u = 2*col/cols-1
                points.append(world(x+r*u, y, z-r*.37*u*u))
                shades.append((shade*(.79+.18*sin(pi*f)),)*3)
                if col and j:
                    k = len(points)-1
                    cells.append((k-cols-2, k-1, k, k-cols-1))


def _long(mesh, scalp, slavon):
    import curtains
    import hair

    source = curtains if slavon else hair
    rng = Random(65012)
    cap, tint = [], []
    n, m = 96, 28

    def add_root(p, a, t):
        # A continuous underlayer also closes the part under a low camera.
        n = _unit(_sub(p, _ORIGIN))
        if scalp.bins:
            skin = scalp.project(p)
            relief = _dot(_sub(p, skin), n)
            minimum = 5.-9.*ease((t-.86)/.14)
            p = _offset(p, n, max(0., minimum-relief))
        ripple = 1.7*sin(a*22.-t*3)*sin(pi*t)**2
        cap.append(world(*_offset(p, n, ripple)))
        shade = (.70 if slavon else .41)*(.94+.11*cos(a*14+t*7))
        tint.append((shade,)*3)

    add_root(source.surface(0., 0.)[0], 0., 0.)
    for j in range(1, m+1):
        for i in range(n):
            a, t = tau*i/n-pi, j/m
            if slavon:
                # Roll the lip of the cap into the skull behind the fringe.
                h = ease((t-.83)/.17)
                b = t*curtains.rim(a)*(.906-.12*sin(a)**2)
                p, normal = curtains.surface(b*sin(a), b*cos(a))
                p = _offset(p, normal, -(26*h+9*t+9*t**3))
            else:
                b = t*hair.limit(a)
                p = hair.surface(b*sin(a), b*cos(a))[0]
            add_root(p, a, t)
    mesh('Lock_Underlayer', '#5f4534' if slavon else '#624436',
         cap, _cap_faces(n, m), rough=.84, colors=tint)

    def reduce_cut(name, color, verts, faces, uv=None, rough=.8, texture=None, colors=None):
        if name == 'Lock_Underlayer':
            return
        points, cells, shades, tex = [], [], [], []
        for start, width, steps in _strips(faces):
            if width == 1:
                # Preserve the irregular fringe at the hairline and silhouette.
                chance = (.28 if steps < 20 else .60) if slavon else .68
                cols, count = 1, 10
            elif width == 3:
                center = start+(steps//2)*(width+1)
                full = dist(verts[center], verts[center+width])
                chance = (1. if full > .007 else .44) if slavon else .59
                cols, count = 2, 11
            else:
                chance, cols, count = 1., 2 if slavon else 3, 13
            if rng.random() > chance:
                continue
            indices = _simplify(verts, start, width, steps, count)
            if not slavon:
                guide = _civil_guide(curtains.comb, verts, start, width, indices)
                indices = indices[:len(guide)]
            for j, k in enumerate(indices):
                row = start+k*(width+1)
                for col in range(cols+1):
                    u = col*width/cols
                    i, f = row+int(u), u-int(u)

                    def interp(data):
                        if f == 0:
                            return data[i]
                        return tuple(mix(x, y, f) for x, y in zip(data[i], data[i+1]))

                    pos = interp(verts)
                    if slavon and 0 < col < cols:
                        # The central rib casts a slender highlight even with
                        # vertex colours, UVs and strand maps turned off.
                        normal = _unit(_sub(pos, world(*_ORIGIN)))
                        pos = _offset(pos, normal, .033*dist(verts[row], verts[row+width]))
                    if slavon:
                        x, y, z = pos
                        pos = (x, y+.00015490841*ease((y-1.83)/.023), z)
                    else:
                        center, normal, across, r = guide[j]
                        h = 2*col/cols-1
                        sweep = _offset(center, across, r*h)
                        pos = world(*_offset(sweep, normal, r*(.093-.475*h*h)))
                    points.append(pos)
                    shades.append(interp(colors))
                    if uv is not None:
                        tex.append(interp(uv))
                    if col and j:
                        k1 = len(points)-1
                        cells.append((k1-cols-2, k1-1, k1, k1-cols-1))
        if not slavon:
            _fringe(points, cells, shades)
        mesh(name, color, points, cells, uv=tex if tex else None, rough=rough,
             texture=texture, colors=shades)

    source.build(reduce_cut)


def build(mesh, key, skull=None):
    """Emit the hair meshes. skull contains world vertices and indexed triples."""
    scalp = _Scalp(skull)
    if key == 'sus_army':
        _crew(mesh, scalp)
    elif key in ('slavon', 'sus_civil'):
        _long(mesh, scalp, key == 'slavon')
    else:
        raise ValueError(f'No groom for {key}')
