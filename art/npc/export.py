"""Rebuild the two original background characters. Units are metres, forward +Z."""
import json
from math import cos, sin, tau
from pathlib import Path
from random import Random
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
OUT = HERE.parents[1] / "game/characters/npc"
sys.path.insert(0, str(HERE.parent / "sus"))
import auricle
from build import export_static
import hair
import head
from head import ease, gauss, world
import wardrobe


def face(mesh, army, folder):
    # The projector uses coordinates before sculpting so markings follow the
    # cheekbones, jaw and mouth rather than sliding when the proportions change.
    rows = head.loops()
    rows = rows[::2] + ([rows[-1]] if len(rows) % 2 == 0 else [])
    verts, faces, uv, grid = [], [], [], []
    n = 176
    for j, section in enumerate(rows):
        line = []
        for i in range(n + 1):
            u = i/n
            a = (u-.5)*tau
            a -= .54*sin(a)
            x, y, z = head.points(a, section)
            line.append((x, y, z, a))
            front = ease(cos(a)*1.6)
            jaw = gauss(y, 519, 82)
            cheek = gauss(y, 372, 52)
            nose = gauss(x, 0, 40)*gauss(y, 395, 44)*front
            corner = gauss(abs(x), 59, 35)*gauss(y, 485, 21)*front
            if army:
                x *= 1 + .098*jaw + .022*cheek
                z += 5*nose + 7*jaw*front
                y += 4*corner + 6*gauss(y, 271, 24)*gauss(x, 0, 73)*front
            else:
                x *= 1 - .088*jaw + .016*cheek
                z += -8*nose + 3*cheek*front
                y -= 6*corner
            verts.append(world(x, y, z))
            uv.append((u, .75*j/(len(rows)-1)))
            if i*j:
                k = len(verts)-1
                faces.append((k-n-2, k-1, k, k-n-1))
        grid.append(line)
    subprocess.run(['node', str(HERE/'atlas.cjs'), str(folder), 'soldier' if army else 'civilian'],
                   input=json.dumps(grid), text=True, check=True)
    mesh('Face', '#ffffff', verts, faces, uv, .78, texture='skin')
    for side in (-1, 1):
        auricle.build(mesh, side)


def crop(mesh):
    # Brush short locks across the crown, tapering into the buzz cut at each temple.
    rng = Random(2471)
    verts, faces, colors = [], [], []
    for i in range(2400):
        a = i*2.39996323 + rng.uniform(-.021, .021)
        b = (.012+.988*i/2400)**.5*(1.13-.19*cos(a))
        thick = 1 - ease((b-.65)/.63)
        radius = rng.uniform(2, 5)*thick
        height = rng.uniform(4, 10)*thick
        shade = rng.uniform(.26, .95)
        for t in (0., .45, 1.):
            angle = a + t*rng.uniform(.012, .065)
            theta = b + .067*t
            y = 35+196*(1-cos(theta))
            x, y, z = head.skull(angle, y, head.profile(y))
            h = height*(t**.5) - 2
            for s in (-1, 0, 1):
                q = radius*s*(1-t*.97)
                d = h-abs(q)*.6
                verts.append(world(x+sin(angle)*sin(theta)*d+q*cos(angle),
                                   y-cos(theta)*d, z+cos(angle)*sin(theta)*d-q*sin(angle)))
                colors.append((shade*(.64+.35*t-.18*abs(s)),)*3)
                if t and s > -1:
                    k = len(verts)-1
                    faces.append((k-4, k-1, k, k-3))
    mesh('Lock_Crop', '#49322a', verts, faces, rough=.78, colors=colors)


def sweep(mesh):
    def waves(name, color, verts, faces, **kwargs):
        def wave(x, y, z):
            side = ease((abs(x)-.02)/.05)
            curl = sin(x*135+z*85+23*y)
            lift = ease((y-1.715)/.046)
            return (x*(1+side*lift*(.086+.055*curl)),
                    y+lift*(.005*curl+.047*x), z+.006*lift*curl)
        mesh(name, '#934423', [wave(*p) for p in verts], faces, **kwargs)
    hair.build(waves)


def export(army):
    key, height = ('soldier', 1.80) if army else ('civilian', 1.74)
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        def assemble(mesh):
            parts = []
            def record(name, color, verts, faces, *args, **kwargs):
                parts.append((name, color, verts, faces, args, kwargs))
            face(record, army, folder)
            (crop if army else sweep)(record)
            crown = max(y for _, _, vertices, *_ in parts for _, y, _ in vertices)
            scale = height/crown
            wardrobe.build(record, army)
            for name, color, verts, faces, args, kwargs in parts:
                if color == '#e2a182':
                    color = '#ca8b69' if army else '#efb99b'
                def fit(x, y, z):
                    # Keep skin and clothes joined through the same smooth shoulder transition.
                    torso = ease((y-.78)/.39)*ease((1.60-y)/.13)
                    width = 1 + (.068 if army else -.058)*torso
                    depth = 1 - (.064 if army else .092)*gauss(y, 1.12, .23)
                    return x*scale*width, y*scale, z*scale*depth
                mesh(name, color, [fit(*p) for p in verts], faces, *args, **kwargs)
        export_static(OUT/(key+'.glb'), assemble, 'SSA / NPC', skin_dir=folder)


if __name__ == '__main__':
    OUT.mkdir(exist_ok=True, parents=True)
    for army, key in [(True, 'soldier'), (False, 'civilian')]:
        if len(sys.argv) == 1 or key in sys.argv[1:]:
            export(army)
