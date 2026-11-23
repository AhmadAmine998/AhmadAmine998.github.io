"""Dotted orthographic globes for the Journey page.

Reads tools/data/land-110m.json (world-atlas, Natural Earth 110m land) and writes one inline SVG per
view to _includes/globe/<slug>.svg. Colors are CSS variables so the globes follow the theme.
Run: python3 tools/globe.py
"""
import json, math, os
from matplotlib.path import Path

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
OUT = os.path.join(ROOT, '_includes', 'globe')

# slug: (name, lat, lon). The view is centered on the longitude and on 0.7 of the latitude.
VIEWS = {
    'detroit': ('Detroit', 42.33, -83.05),
    'vienna': ('Vienna', 48.21, 16.37),
    'new-orleans': ('New Orleans', 29.95, -90.07),
    'atlanta': ('Atlanta', 33.75, -84.39),
    'milan': ('Milan', 45.46, 9.19),
    'yokohama': ('Yokohama', 35.44, 139.64),
    'philadelphia': ('Philadelphia', 39.95, -75.17),
    'tokyo': ('Tokyo', 35.68, 139.69),
    'lebanon': ('Lebanon', 33.89, 35.50),
    'berkeley': ('Berkeley', 37.87, -122.27),
}
SIZE, R = 320.0, 150.0
CX = CY = SIZE / 2
STEP = 3.0  # degrees between dot rows


def topo_rings(topo):
    tr = topo['transform']; sx, sy = tr['scale']; tx, ty = tr['translate']
    arcs = []
    for arc in topo['arcs']:
        x = y = 0; pts = []
        for dx, dy in arc:
            x += dx; y += dy; pts.append((x * sx + tx, y * sy + ty))
        arcs.append(pts)
    def ring(indices):
        pts = []
        for i in indices:
            a = arcs[i] if i >= 0 else arcs[~i][::-1]
            pts.extend(a if not pts else a[1:])
        return pts
    land = topo['objects']['land']
    polys = land['geometries'] if land['type'] == 'GeometryCollection' else [land]
    rings = []
    for g in polys:
        if g['type'] == 'Polygon':
            rings.extend(ring(r) for r in g['arcs'])
        elif g['type'] == 'MultiPolygon':
            for poly in g['arcs']:
                rings.extend(ring(r) for r in poly)
    return rings


def land_dots(rings):
    paths = [Path(r) for r in rings if len(r) > 3]
    pts = []
    lat = -84.0
    while lat <= 84.0:
        n = max(8, int(round(360.0 * math.cos(math.radians(lat)) / STEP)))
        for k in range(n):
            lon = -180.0 + (k + 0.5) * 360.0 / n
            pts.append((lon, lat))
        lat += STEP
    import numpy as np
    arr = np.array(pts)
    inside = np.zeros(len(pts), dtype=bool)
    for p in paths:
        inside ^= p.contains_points(arr)  # parity handles holes
    return [tuple(p) for p, ok in zip(pts, inside) if ok]


def project(lon, lat, lon0, lat0):
    la, lo = math.radians(lat), math.radians(lon - lon0)
    la0 = math.radians(lat0)
    cosc = math.sin(la0) * math.sin(la) + math.cos(la0) * math.cos(la) * math.cos(lo)
    x = math.cos(la) * math.sin(lo)
    y = math.cos(la0) * math.sin(la) - math.sin(la0) * math.cos(la) * math.cos(lo)
    return cosc, CX + R * x, CY - R * y


def fmt(v):
    return f'{v:.1f}'


def graticule(lon0, lat0):
    segs = []
    def trace(points):
        run = []
        for lon, lat in points:
            c, x, y = project(lon, lat, lon0, lat0)
            if c > 0.0:
                run.append((x, y))
            else:
                if len(run) > 1: segs.append(run)
                run = []
        if len(run) > 1: segs.append(run)
    for lon in range(-180, 180, 30):
        trace([(lon, lat) for lat in range(-90, 91, 5)])
    for lat in range(-60, 61, 30):
        trace([(lon, lat) for lon in range(-180, 181, 5)])
    d = ''.join('M' + ' L'.join(f'{fmt(x)} {fmt(y)}' for x, y in s) for s in segs)
    return d


def globe_svg(slug, name, lat, lon, dots, others):
    lon0, lat0 = lon, lat * 0.7
    bands = {0: [], 1: [], 2: []}
    for dlon, dlat in dots:
        c, x, y = project(dlon, dlat, lon0, lat0)
        if c <= 0.03: continue
        b = 2 if c > 0.66 else (1 if c > 0.33 else 0)
        bands[b].append(f'M{fmt(x)} {fmt(y)}h0')
    o = [f'<svg class="globe-svg" viewBox="0 0 {int(SIZE)} {int(SIZE)}" xmlns="http://www.w3.org/2000/svg" role="img" aria-label="Globe centered on {name}">']
    o.append(f'<circle cx="{CX}" cy="{CY}" r="{R}" fill="var(--globe-face, transparent)" stroke="var(--hairline)" stroke-width="1"/>')
    o.append(f'<path d="{graticule(lon0, lat0)}" fill="none" stroke="var(--hairline)" stroke-width="0.75"/>')
    for b, width, op in ((0, 1.3, 0.45), (1, 1.7, 0.75), (2, 2.1, 1.0)):
        if bands[b]:
            o.append(f'<path d="{"".join(bands[b])}" fill="none" stroke="var(--globe-dot, var(--meta))" stroke-width="{width}" stroke-linecap="round" opacity="{op}"/>')
    for oname, olat, olon in others:
        c, x, y = project(olon, olat, lon0, lat0)
        if c > 0.08:
            o.append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="2.6" fill="var(--ground, #fff)" stroke="var(--globe-dot, var(--meta))" stroke-width="1"/>')
    c, x, y = project(lon, lat, lon0, lat0)
    o.append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="9" fill="none" stroke="var(--accent)" stroke-width="1" opacity="0.6"/>')
    o.append(f'<circle cx="{fmt(x)}" cy="{fmt(y)}" r="4.5" fill="var(--accent)" stroke="var(--ground, #fff)" stroke-width="1.5"/>')
    o.append('</svg>')
    return '\n'.join(o) + '\n'


if __name__ == '__main__':
    topo = json.load(open(os.path.join(HERE, 'data', 'land-110m.json')))
    dots = land_dots(topo_rings(topo))
    os.makedirs(OUT, exist_ok=True)
    total = 0
    for slug, (name, lat, lon) in VIEWS.items():
        others = [(n, la, lo) for s, (n, la, lo) in VIEWS.items() if s != slug]
        svg = globe_svg(slug, name, lat, lon, dots, others)
        open(os.path.join(OUT, f'{slug}.svg'), 'w').write(svg)
        total += len(svg)
    print(f'{len(dots)} land dots, {len(VIEWS)} globes, {total // 1024} KB')
