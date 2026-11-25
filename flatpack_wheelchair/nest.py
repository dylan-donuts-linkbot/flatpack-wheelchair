"""Raster bottom-left nesting with part-in-part (small parts drop into lightening holes).

Plate parts can be flipped (hot-rolled plate has no face side), so mirror is allowed.
"""
import math, numpy as np
from shapely.geometry import Polygon, MultiPolygon, box
from shapely import affinity
from scipy.signal import fftconvolve
from PIL import Image, ImageDraw


def rasterize(poly, res, W, H, ox=0.0, oy=0.0):
    img = Image.new("L", (W, H), 0); d = ImageDraw.Draw(img)
    polys = [poly] if poly.geom_type == "Polygon" else list(poly.geoms)
    for pg in polys:
        d.polygon([((x - ox) / res, (y - oy) / res) for x, y in pg.exterior.coords], fill=1)
        for r in pg.interiors:
            d.polygon([((x - ox) / res, (y - oy) / res) for x, y in r.coords], fill=0)
    return np.array(img, dtype=np.float32)


def orientations(poly, allow_mirror=True):
    outs = []
    for m in ([False, True] if allow_mirror else [False]):
        g0 = affinity.scale(poly, -1, 1, origin=(0, 0)) if m else poly
        for ang in (0, 90, 180, 270):
            g = affinity.rotate(g0, ang, origin=(0, 0))
            minx, miny, _, _ = g.bounds
            outs.append(((ang, m), affinity.translate(g, -minx, -miny)))
    return outs


def nest(items, sheet_w, sheet_h, gap=6.0, margin=10.0, res=2.0, allow_mirror=True, order="area"):
    """items: list of (label, polygon). Returns placements and stats."""
    W, H = int(math.ceil(sheet_w / res)), int(math.ceil(sheet_h / res))
    occ = np.zeros((H, W), np.float32)
    m = int(math.ceil(margin / res))
    occ[:m, :] = 1; occ[-m:, :] = 1; occ[:, :m] = 1; occ[:, -m:] = 1
    placed, failed = [], []
    items = sorted(items, key=lambda it: -it[1].area if order == "area" else 0)
    for label, poly in items:
        best = None
        for (key, g) in orientations(poly, allow_mirror):
            # occupied footprint = outline buffered by gap/2 (holes shrink -> stay free)
            fp = g.buffer(gap / 2, join_style=2)
            minx, miny, maxx, maxy = fp.bounds
            w, h = int(math.ceil((maxx - minx) / res)) + 1, int(math.ceil((maxy - miny) / res)) + 1
            if w >= W or h >= H: continue
            mask = rasterize(fp, res, w, h, minx, miny)
            conv = fftconvolve(occ, mask[::-1, ::-1], mode="valid")
            free = conv < 0.5
            if not free.any(): continue
            ys, xs = np.nonzero(free)
            # bottom-left along the sheet length (x), then y
            score = xs * 10000 + ys
            i = int(np.argmin(score))
            cand = (xs[i], ys[i], key, g, fp, mask, minx, miny)
            sc = (cand[0] + (fp.bounds[2] - fp.bounds[0]) / res * 0.02, cand[1])
            if best is None or sc < best[0]: best = (sc, cand)
        if best is None:
            failed.append(label); continue
        (_, (px, py, key, g, fp, mask, minx, miny)) = best
        h, w = mask.shape
        occ[py:py + h, px:px + w] = np.maximum(occ[py:py + h, px:px + w], mask)
        tx, ty = px * res - minx, py * res - miny
        placed.append(dict(label=label, key=key, poly=affinity.translate(g, tx, ty)))
    used_x = max((p["poly"].bounds[2] for p in placed), default=0) + margin
    net = sum(p["poly"].area for p in placed)
    return dict(placed=placed, failed=failed, used_len=used_x, sheet=(sheet_w, sheet_h),
                util_used=net / (used_x * sheet_h), util_sheet=net / (sheet_w * sheet_h), net_area=net)


def in_hole_count(placed):
    """How many parts sit inside another part's lightening hole (part-in-part)."""
    holes = []
    for p in placed:
        for r in p["poly"].interiors:
            holes.append(Polygon(r))
    n = 0
    for p in placed:
        c = p["poly"].representative_point()
        if any(h.contains(c) for h in holes): n += 1
    return n


def best_nest(items, sheet_w, sheet_h, tries=3, **kw):
    """Run the nester with a few part orders and keep the shortest sheet length."""
    best = None
    for order in ("area", "len", "hull")[:max(1, tries)]:
        its = list(items)
        if order == "len": its.sort(key=lambda it: -max(it[1].bounds[2] - it[1].bounds[0], it[1].bounds[3] - it[1].bounds[1]))
        if order == "hull": its.sort(key=lambda it: -it[1].convex_hull.area)
        r = nest(its, sheet_w, sheet_h, order="area" if order == "area" else "given", **kw)
        if best is None or (len(r["failed"]), r["used_len"]) < (len(best["failed"]), best["used_len"]): best = r
    return best
