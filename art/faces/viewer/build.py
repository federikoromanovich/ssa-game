"""Pack two unaltered GLBs into one offline, file://-compatible inspection page."""
from pathlib import Path
import argparse
import base64
import os
import subprocess

HERE = Path(__file__).resolve().parent
MODELS = HERE.parents[2] / "game" / "characters"
LIB = HERE.parents[1] / "sus" / "viewer"
HEROES = (("slavon", "Славон", 150, "slavon/slavon"), ("sus", "Сус", 184, "sus/sus_army"))
SUITS = (("sus_civil", "До армии", 184, "sus/sus_civil"), ("sus", "В форме", 184, "sus/sus_army"))
EXTRAS = (("soldier", "Солдат", 180, "npc/soldier"), ("civilian", "Прохожий", 174, "npc/civilian"))


def pack():
    parser = argparse.ArgumentParser(description=__doc__)
    choice = parser.add_mutually_exclusive_group()
    choice.add_argument("--npc", action="store_true")
    choice.add_argument("--civil", action="store_true")
    parser.add_argument("--output", type=Path)
    for key, _, _, path in HEROES + EXTRAS + SUITS[:1]:
        parser.add_argument("--" + key, type=Path, default=MODELS / (path + ".glb"))
    args = parser.parse_args()
    pair = EXTRAS if args.npc else SUITS if args.civil else HEROES
    output = args.output or HERE.parent / ("NPCFaces.html" if args.npc else "Civil.html" if args.civil else "Faces.html")
    html = (HERE / "template.html").read_text()
    html = "".join(line for line in html.splitlines(True) if "data-source-only" not in line)
    html = html.replace('<script type="text/x-template">', '<script>')
    html = html.replace("{{style}}", (HERE / "stage.css").read_text())
    html = html.replace("{{title}}", "Сус до армии и в форме" if args.civil else " и ".join(item[1] for item in pair))
    for i, (key, name, height, _) in enumerate(pair):
        tag = f'<button data-actor="{key}" data-height="{height}">{name}</button>'
        html = html.replace("{{actor" + str(i) + "}}", tag)
    # esbuild and Three.js are shared with the character viewer. No network at runtime.
    common = LIB / ".build/node_modules"
    fallback = common if (common/".bin/esbuild").exists() else HERE/"node_modules"
    lib = Path(os.environ.get("FACES_MODULES", fallback)).resolve()
    exe = lib / ".bin" / "esbuild"
    if not exe.exists():
        raise SystemExit("Run npm ci --prefix art/faces/viewer or set FACES_MODULES to an existing node_modules directory.")
    code = subprocess.check_output(
        [str(exe), "stage.js", "--bundle", "--minify", "--target=es2021", "--legal-comments=none"],
        cwd=HERE, env={**os.environ, "NODE_PATH": str(lib)}, text=True,
    )
    html = html.replace("{{script}}", "/* " + (LIB/"three.LICENSE").read_text() + " */\n" + code)
    before, after = html.split("{{models}}")
    output.parent.mkdir(exist_ok=True, parents=True)
    with output.open("wb") as stream:
        stream.write(before.encode())
        for key, _, _, _ in pair:
            path = getattr(args, key)
            with path.open("rb") as model:
                header = model.read(12)
                if header[:4] != b"glTF" or path.stat().st_size != int.from_bytes(header[8:12], "little"):
                    raise ValueError(f"Invalid GLB: {path}")
                model.seek(0)
                stream.write(f'<script type="application/octet-stream" id="{key}">'.encode())
                while chunk := model.read(3 * 1024 * 1024):
                    stream.write(base64.b64encode(chunk))
                stream.write(b"</script>\n")
        stream.write(after.encode())
    print(output)


if __name__ == "__main__":
    pack()
