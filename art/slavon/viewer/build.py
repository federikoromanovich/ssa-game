"""Pack both unmodified GLBs and the project's Three.js bundle into a single file."""
import base64
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODELS = HERE.parents[2] / "game" / "characters"
LIB = HERE.parents[1] / "sus" / "viewer"


def build(slavon=MODELS / "slavon/slavon.glb", output=HERE.parent / "Slavon.html"):
    template = (HERE / "template.html").read_text()
    # Opening the source file directly takes the viewer to the packed page.
    # The packed page itself stays portable, including offline copies.
    template = "".join(line for line in template.splitlines(True) if "data-source-only" not in line)
    template = template.replace('<script type="text/x-template">', '<script>')
    for name in ("three.LICENSE", "three.min.js"):
        template = template.replace("{{" + name + "}}", (LIB / name).read_text())
    template = template.replace("{{viewer.js}}", (HERE / "viewer.js").read_text())
    for name, path in (("slavon", slavon), ("sus", MODELS / "sus/sus_army.glb")):
        data = path.read_bytes()
        if data[:4] != b"glTF" or len(data) != int.from_bytes(data[8:12], "little"):
            raise ValueError(f"Invalid GLB: {path}")
        template = template.replace("{{" + name + "}}", base64.b64encode(data).decode("ascii"))
    output.write_text(template)
    print(output)


if __name__ == "__main__":
    build()
