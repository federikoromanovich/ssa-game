from pathlib import Path
import hashlib, os, sys
from tempfile import NamedTemporaryFile

root = Path(__file__).resolve().parents[1]
model = root / 'game/locations/foodcourt/restaurant.glb'
assets = root / 'cloud'
manifest = assets / 'restaurant.sha256'
parts = [assets / ('restaurant.part%d' % i) for i in (1, 2)]

def digest(path):
    h = hashlib.sha256()
    with path.open('rb') as f:
        for block in iter(lambda: f.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest()

def pack():
    size = model.stat().st_size
    if not 0 < size < 198 * 1024**2:
        raise SystemExit('Check GLB size before packing')
    with model.open('rb') as f:
        for part in parts:
            part.write_bytes(f.read((size + 1) // 2))
    manifest.write_text(digest(model) + '\n')

def restore():
    expected = manifest.read_text().strip()
    if model.exists():
        if digest(model) != expected:
            raise SystemExit('Local GLB differs. Preserve changes before restoring or use --pack to save edits.')
        return
    with NamedTemporaryFile(dir=model.parent, delete=False) as out:
        tmp = Path(out.name)
        try:
            for part in parts:
                with part.open('rb') as src:
                    for block in iter(lambda: src.read(1024 * 1024), b''):
                        out.write(block)
            out.flush()
            if digest(tmp) != expected:
                raise SystemExit('GLB checksum mismatch')
            os.link(tmp, model)
        finally:
            tmp.unlink()

if __name__ == '__main__':
    if sys.argv[1:] == ['--pack']:
        pack()
    elif len(sys.argv) == 1:
        restore()
    else:
        raise SystemExit('Usage: python3 cloud/setup.py [--pack]')
    print('restaurant.glb SHA-256 OK', digest(model))
