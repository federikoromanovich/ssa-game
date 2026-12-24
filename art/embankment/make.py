"""Rebuild promenade.glb. Geometry and AO utilities are shared with the gym."""
from pathlib import Path
from tempfile import TemporaryDirectory
import subprocess
import sys
import shutil

HERE = Path(__file__).resolve().parent
PROJECT = HERE.parents[1]
OUT = PROJECT / "game/locations/embankment/promenade.glb"
sys.path.insert(0,str(HERE.parent/"gym"))
import build
from mesh import Model
import boardwalk
from bridge import bridge


def textures(dest):
    def compile_local(name):
        output = dest / name
        subprocess.run(["clang++","-O3","-std=c++17","-Wall","-Wextra","-Wpedantic",
                        HERE / (name+".cpp"),"-o",output],check=True)
        return output

    subprocess.run([compile_local("timber"),dest,"4096"],check=True)
    for name in ("wood","grain","fibers"):
        data = (dest/(name+".rgb")).read_bytes()
        (dest/(name+".png")).write_bytes(build.png(data,4096))
    stone = subprocess.check_output([compile_local("paving")])
    (dest/"stone.png").write_bytes(build.png(stone,1024))
    shutil.copyfile(HERE/"skyline.png",dest/"skyline.png")


def finish(name, pbr, params, texture):
    if name == "wood":
        pbr["metallicRoughnessTexture"] = texture("grain")
        params["occlusionTexture"] = texture("grain")
        params["normalTexture"] = texture("fibers")


def shading(p, n, visible):
    ao = .19+.81*visible**1.7
    gain = round(255*min(1,ao*(.95+.05*n[1])))
    return (gain,gain,gain,255)


def model():
    import riverbank
    from grove import grove
    g = Model()
    boardwalk.assemble(g)
    riverbank.shore(g)
    bridge(g)
    grove(g)
    from landing import landing
    landing(g)
    riverbank.terraces(g)
    return g


def assemble(dest):
    g = model()
    print(list(g.groups))
    build.bake(g,dest)
    build.glb(g,dest,output=OUT,scene_name="Promenade",tint_vertex=shading,
              repeating=("wood","grain","fibers","stone"),finish=finish,
              tangents={"wood":boardwalk.wood_tangents})


if __name__ == "__main__":
    with TemporaryDirectory() as work:
        textures(Path(work))
        assemble(Path(work))
