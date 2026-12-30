#!/usr/bin/env python3
"""Check that the Moon maps line up in longitude before they are combined (writes assets/build/alignment.json).

Each map is read as equirectangular: column = (lon + 180) / 360 * width, row = (90 - lat) / 180 * height.
Landmarks: Tycho and Copernicus craters must be deep bowls in the elevation grid, and Mare Crisium must be
lower and darker than the highlands around it. Each test is also run with a 180 degree shift, so a map that is
centred on the far side is caught and named.
"""
import json, math, os
import numpy as np
from PIL import Image

Image.MAX_IMAGE_PIXELS = None
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
A = os.path.join(ROOT, 'assets')
LANDMARKS = [  # name, lat, lon, inner radius deg, ring radius deg, kind
    ('Tycho crater', -43.31, -11.36, 0.5, 1.6, 'bowl'),
    ('Copernicus crater', 9.62, -20.08, 0.5, 1.6, 'bowl'),
    ('Mare Crisium', 17.0, 59.1, 4.0, 14.0, 'mare'),
]


def sample(arr, lat, lon, r_in, r_out, shift=0.0):
    h, w = arr.shape[:2]
    lon = ((lon + shift + 180) % 360) - 180
    ys = np.arange(h); xs = np.arange(w)
    plat = 90 - (ys + .5) / h * 180; plon = (xs + .5) / w * 360 - 180
    j0, j1 = np.searchsorted(-plat, -(lat + r_out)), np.searchsorted(-plat, -(lat - r_out))
    sub_lat = plat[j0:j1][:, None]
    dlon = ((plon[None, :] - lon + 180) % 360 - 180) * np.cos(np.radians(sub_lat))
    d = np.hypot(sub_lat - lat, dlon)
    v = arr[j0:j1].astype(np.float64)
    if v.ndim == 3: v = v[..., :3].mean(axis=2)
    return float(v[d < r_in].mean()), float(v[(d > r_out * 0.75) & (d < r_out)].mean())


def main():
    res = {'maps': {}}
    ldem = os.path.join(A, 'Lunar', 'ldem_16_uint.tif')
    colors = [p for p in ['Lunar/lroc_color_2k.jpg', 'Maps/2k_moon.jpg', 'Maps/8k_moon.jpg'] if os.path.exists(os.path.join(A, p))]
    if os.path.exists(ldem):
        g = (np.array(Image.open(ldem), dtype=np.float64) - 20000) * 0.5
        rows = {}
        for shift in (0.0, 180.0):
            ok = True
            for name, la, lo, ri, ro, kind in LANDMARKS:
                c, ring = sample(g, la, lo, ri, ro, shift)
                need = 1500 if kind == 'bowl' else 1000
                passed = ring - c > need; ok &= passed
                if shift == 0: rows[name] = {'centre_m': round(c), 'ring_m': round(ring), 'pass': passed}
            if shift == 0: res['maps']['Lunar/ldem_16_uint.tif'] = {'aligned': ok, 'landmarks': rows}
            elif ok: res['maps']['Lunar/ldem_16_uint.tif']['note'] = 'landmarks match only with a 180 degree shift'
    for p in colors:
        im = np.array(Image.open(os.path.join(A, p)).convert('L'))
        c, ring = sample(im, 17.0, 59.1, 4.0, 14.0)
        c2, ring2 = sample(im, 17.0, 59.1, 4.0, 14.0, 180.0)
        res['maps'][p] = {'aligned': ring - c > 12, 'crisium_inside': round(c, 1), 'crisium_ring': round(ring, 1),
                          'shifted_180_would_pass': ring2 - c2 > 12}
    res['all_aligned'] = bool(res['maps']) and all(v['aligned'] for v in res['maps'].values())
    os.makedirs(os.path.join(A, 'build'), exist_ok=True)
    json.dump(res, open(os.path.join(A, 'build', 'alignment.json'), 'w'), indent=1)
    print(json.dumps(res, indent=1))


if __name__ == '__main__':
    main()
