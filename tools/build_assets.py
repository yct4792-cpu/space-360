#!/usr/bin/env python3
"""Make browser-ready copies of the verified Space 360 assets in assets/build/. Originals are never changed.

- TIFF maps (normal, specular) become lossless PNG.
- Each 8K map also gets a 4K JPEG copy for phones and tablets (4096 wide), so 8K loads only on strong devices.
- The Lunar elevation grid (unsigned 16-bit, metres = (raw - 20000) * 0.5) is kept at full integer precision:
  it is split into 16 tiles of 1440 x 720 samples, stored as PNG with the high byte in red and the low byte in green,
  plus a 1440 x 720 overview (block average of the full grid) for the whole-Moon shape.
- Writes assets/build/index.json listing every derived file, its width and what it came from.

  pip install pillow numpy && python3 tools/build_assets.py
"""
import hashlib, json, os, sys
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, 'assets'); B = os.path.join(A, 'build')


def sha(path):
    h = hashlib.sha256()
    with open(path, 'rb') as f:
        for c in iter(lambda: f.read(1 << 20), b''): h.update(c)
    return h.hexdigest()


def rel(p): return os.path.relpath(p, A).replace(os.sep, '/')


def main():
    man = json.load(open(os.path.join(A, 'manifest.json')))['assets']
    rep_path = os.path.join(A, 'fetch-report.json')
    verified = set(json.load(open(rep_path))['verified']) if os.path.exists(rep_path) else set()
    out = []
    def add(src, dst, w, h, kind, note=''):
        out.append({'path': rel(dst), 'from': src['path'], 'width': w, 'height': h, 'kind': kind,
                    'color': src['color'], 'map': src.get('map'), 'bytes': os.path.getsize(dst), 'note': note})
    for e in man:
        if e['path'] not in verified: continue
        src = os.path.join(A, e['path'])
        if sha(src) != e['sha256']:
            print('skip, checksum changed:', e['path']); continue
        stem, ext = os.path.splitext(e['path'])
        if e['path'].startswith('Maps/') and ext == '.tif':
            dst = os.path.join(B, stem + '.png'); os.makedirs(os.path.dirname(dst), exist_ok=True)
            im = Image.open(src); im.load()
            if im.mode not in ('L', 'RGB', 'RGBA'):
                im = im.convert('RGB')
            im.save(dst, optimize=True); add(e, dst, im.width, im.height, 'png-from-tif', 'lossless conversion')
            print('png ', rel(dst))
            src_for_4k = dst
        else:
            src_for_4k = src
        if e['path'].startswith('Maps/') and e['width'] >= 8192:
            dst = os.path.join(B, '4k', os.path.basename(stem) + ('.png' if ext in ('.png', '.tif') else '.jpg'))
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            im = Image.open(src_for_4k); im.load(); w = 4096; h = round(im.height * w / im.width)
            im2 = im.resize((w, h), Image.LANCZOS)
            if dst.endswith('.jpg'): im2.convert('RGB').save(dst, quality=92, subsampling=0, optimize=True)
            else: im2.save(dst, optimize=True)
            add(e, dst, w, h, '4k-copy', 'smaller copy for phones and tablets'); print('4k  ', rel(dst))
        if e['path'] == 'Lunar/ldem_16_uint.tif':
            im = Image.open(src); im.load()
            g = np.array(im, dtype=np.uint16)
            if g.shape != (e['height'], e['width']):
                sys.exit(f'unexpected elevation grid shape {g.shape}')
            td = os.path.join(B, 'Lunar', 'ldem_tiles'); os.makedirs(td, exist_ok=True)
            ty, tx = 4, 4; th, tw = g.shape[0] // ty, g.shape[1] // tx
            def rg(a):
                z = np.zeros(a.shape + (3,), np.uint8); z[..., 0] = a >> 8; z[..., 1] = a & 255; return Image.fromarray(z, 'RGB')
            for j in range(ty):
                for i in range(tx):
                    t = g[j * th:(j + 1) * th, i * tw:(i + 1) * tw]
                    dst = os.path.join(td, f'r{j}c{i}.png'); rg(t).save(dst, optimize=True)
                    add(e, dst, tw, th, 'elevation-tile', f'rows {j*th}-{(j+1)*th-1}, cols {i*tw}-{(i+1)*tw-1}; raw uint16 = R*256+G')
            f = 4; ov = g.reshape(g.shape[0] // f, f, g.shape[1] // f, f).astype(np.float64).mean(axis=(1, 3))
            dst = os.path.join(B, 'Lunar', 'ldem_overview.png'); rg(np.round(ov).astype(np.uint16)).save(dst, optimize=True)
            add(e, dst, ov.shape[1], ov.shape[0], 'elevation-overview', '4x4 block average; raw uint16 = R*256+G')
            print('ldem', len(out), 'files so far; min/max metres',
                  (int(g.min()) - 20000) * 0.5, (int(g.max()) - 20000) * 0.5)
    os.makedirs(B, exist_ok=True)
    json.dump({'count': len(out), 'files': out}, open(os.path.join(B, 'index.json'), 'w'), indent=1)
    print('wrote', len(out), 'derived files')


if __name__ == '__main__':
    main()
