"""Generate an offline double-clickable character sheet from both game assets."""
import base64
from pathlib import Path

here = Path(__file__).resolve().parent
models = here.parents[2] / "game" / "characters" / "sus"


def build():
    template = (here / "template.html").read_text()
    for suit in ("army", "civil"):
        raw = (models / f"sus_{suit}.glb").read_bytes()
        if raw[:4] != b"glTF":
            raise ValueError(f"{suit} is not a GLB")
        template = template.replace(f"{{{{{suit}}}}}", base64.b64encode(raw).decode("ascii"))
    for name in ("three.LICENSE", "three.min.js", "viewer.js"):
        template = template.replace("{{" + name + "}}", (here / name).read_text())
    out = here.parent / "Sus.html"
    out.write_text(template)
    print(out)


if __name__ == "__main__":
    build()
