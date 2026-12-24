"""Check the material a GLB reader sees, including one ignoring COLOR_0."""
import json
import os
from pathlib import Path
from statistics import median
import struct
import subprocess
import unittest


HERE = Path(__file__).resolve().parent
MODELS = Path(os.environ.get("SUS_GLB_DIR", HERE.parents[1] / "game/characters/sus"))


class Model:
    """Read the embedded PNG and packed float attributes of Sus's exports."""
    def __init__(self, suit):
        data = (MODELS / f"sus_{suit}.glb").read_bytes()
        size = struct.unpack_from("<I", data, 12)[0]
        self.gltf = json.loads(data[20:20 + size])
        self.binary = memoryview(data)[28 + size:]
        self.parts = {
            self.gltf["materials"][p["material"]]["name"]: p
            for mesh in self.gltf["meshes"] for p in mesh["primitives"]
        }

    def view(self, index):
        view = self.gltf["bufferViews"][index]
        start = view.get("byteOffset", 0)
        return self.binary[start:start + view["byteLength"]]

    def vectors(self, part, name, width=3):
        accessor = self.gltf["accessors"][part["attributes"][name]]
        index = accessor["bufferView"]
        buffer = self.view(index)
        stride = self.gltf["bufferViews"][index].get("byteStride", 4 * width)
        start = accessor.get("byteOffset", 0)
        return (struct.unpack_from(f"<{width}f", buffer, start + i * stride)
                for i in range(accessor["count"]))

    def skin(self):
        part = self.parts["Face"]
        material = self.gltf["materials"][part["material"]]["pbrMetallicRoughness"]
        texture = self.gltf["textures"][material["baseColorTexture"]["index"]]
        image = self.gltf["images"][texture["source"]]
        return self.view(image["bufferView"]), material.get("baseColorFactor", [1] * 4)


def sample_skin(model, png, factor):
    # The PNG's origin and the glTF UV origin are both top left.
    pixels = subprocess.run(
        ["node", "-e", "const {PNG}=require('pngjs');"
         "process.stdout.write(PNG.sync.read(require('node:fs').readFileSync(0)).data)"],
        input=png, cwd=HERE / "materials", capture_output=True, check=True,
    ).stdout
    width, height = struct.unpack_from(">II", png, 16)
    part = model.parts["Face"]
    positions = model.vectors(part, "POSITION")
    coords = model.vectors(part, "TEXCOORD_0", 2)
    colours = model.vectors(part, "COLOR_0")
    for (x, y, z), (u, v), tint in zip(positions, coords, colours):
        # Exclude hair and jaw when measuring the skin just ahead of the ear.
        ear = abs(x) > .075 and 1.679 < y < 1.73 and -.031 < z < .010
        if not ear and not (.062 <= abs(x) <= .073 and 1.675 <= y <= 1.723 and .010 <= z <= .035):
            continue
        if not (0 <= u < 1 and 0 <= v < 1):
            raise ValueError(f"Outside the skin atlas: {(u, v)}")
        p = 4 * (int(v * height) * width + int(u * width))
        base = tuple((channel / 255) ** 2.2 * scale
                     for channel, scale in zip(pixels[p:p + 3], factor))
        shaded = tuple(a * b for a, b in zip(base, tint))
        yield x, ear, base, shaded


def median_rgb(samples):
    return tuple(round(255 * median(channel) ** (1 / 2.2)) for channel in zip(*samples))


class EarMaterialTest(unittest.TestCase):
    def test_skin_tone_in_both_rendering_modes(self):
        for suit in ("army", "civil"):
            with self.subTest(suit=suit):
                model = Model(suit)
                png, factor = model.skin()
                self.assertEqual(struct.unpack_from(">II", png, 16), (4096, 4096))
                samples = list(sample_skin(model, png, factor))
                for side in (-1, 1):
                    for mode in (2, 3):
                        with self.subTest(side=side, vertex_colours=mode == 3):
                            ears = [v[mode] for v in samples if side * v[0] > 0 and v[1]]
                            skin = [v[mode] for v in samples if side * v[0] > 0 and not v[1]]
                            self.assertGreater(len(ears), 100, "Missing ear on shared atlas")
                            self.assertGreater(len(skin), 20, "Missing temple reference")
                            ear, cheek = median_rgb(ears), median_rgb(skin)
                            # Guard against jointly blank or white textures as well.
                            self.assertGreater(cheek[0] - cheek[2], 50, cheek)
                            delta = [a - b for a, b in zip(ear, cheek)]
                            # Folds can be darker but should not shift the hue.
                            self.assertLessEqual(max(delta), 8, (ear, cheek))
                            self.assertGreaterEqual(min(delta), -12 if mode == 2 else -28, (ear, cheek))
                            self.assertLessEqual(max(delta) - min(delta), 14, (ear, cheek))

    def test_army_has_glasses_on_both_sides(self):
        model = Model("army")
        self.assertIn("SpecsRim", set(model.parts))
        rim = list(model.vectors(model.parts["SpecsRim"], "POSITION"))
        for side in (-1, 1):
            self.assertTrue(any(side*x > .045 and 1.69 < y < 1.77 and z > .05
                                for x, y, z in rim), f"Missing rim on side {side}")


if __name__ == "__main__":
    unittest.main()
