"""Pack the project viewer and both NPCs into one offline HTML file."""
from base64 import b64encode
from pathlib import Path

HERE = Path(__file__).resolve().parent
MODELS = HERE.parents[2] / "game/characters/npc"
LIB = HERE.parents[1] / "sus/viewer"


def build():
    source = (HERE / "template.html").read_text()
    page = "".join(line for line in source.splitlines(True) if "data-source-only" not in line)
    for name in ("three.LICENSE", "three.min.js", "viewer.js"):
        page = page.replace("{{" + name + "}}", (LIB / name).read_text())
    for slot, character in (("army", "soldier"), ("civil", "civilian")):
        data = (MODELS / (character + ".glb")).read_bytes()
        if data[:4] != b"glTF" or len(data) != int.from_bytes(data[8:12], "little"):
            raise ValueError(character)
        page = page.replace("{{" + slot + "}}", b64encode(data).decode("ascii"))
    (HERE.parent / "NPC.html").write_text(page)


if __name__ == "__main__":
    build()
