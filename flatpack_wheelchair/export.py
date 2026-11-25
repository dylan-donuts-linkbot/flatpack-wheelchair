"""Output writers: DXF cut files, nest, BOM, 3D model (JSON + STL), SVG previews."""
import csv, json, math, os, struct
import numpy as np
import ezdxf
import shapely
from shapely.geometry import Polygon
from . import nest as nestmod
from .checks import STEEL_DENSITY

KIT = {"A": "everyday arm kit", "O": "offroad frame kit"}


def rings(g):
    return [list(g.exterior.coords)] + [list(r.coords) for r in g.interiors]


def part_kit(P, A):
    if P in A["options"]: return "option"
    if P in A["arms"]["everyday"]["parts"]: return "everyday"
    if P in A["arms"]["offroad"]["parts"]: return "offroad"
    return "frame"


def all_parts(A):
    seen, out = set(), []
    for P in A["parts"] + A["alt_arm"] + A["options"]:
        if id(P) not in seen: seen.add(id(P)); out.append(P)
    return out


def bom(A):
    p = A["p"]; rows = []
    for P in all_parts(A):
        g = P.outline(p)
        rows.append(dict(key=P.key, name=P.name, kit=part_kit(P, A), qty=len(P.instances()), thickness_mm=P.t,
                         mass_each_kg=round(g.area * P.t * STEEL_DENSITY, 3),
                         cut_length_mm=round(g.exterior.length + sum(r.length for r in g.interiors)),
                         pierces=1 + len(g.interiors),
                         bbox_mm=[round(g.bounds[2] - g.bounds[0]), round(g.bounds[3] - g.bounds[1])],
                         joined_by=joined_by(P, A), description=P.desc))
    return rows


def joined_by(P, A):
    k = P.key
    if k == "FP": return "tabs into side-plate paddles + pins (no tools)"
    if k == "FR": return "welded to footplate"
    if k == "PF": return "welded to back post"
    if k in ("PW", "BB"): return "M8 bolts"
    if k in ("SEAT", "BP"): return "bolts (option)"
    if k in ("AB", "OB"): return "welded into its kit; kit bolts to side plates with 4 × M8 per side"
    if k[0] in "AO" and k not in ("A",): return "welded into its kit"
    return "tab-and-slot, welded"


def write_dxf_part(P, A, path, label):
    p = A["p"]; g = P.outline(p)
    doc = ezdxf.new("R2010", setup=True); doc.units = ezdxf.units.MM
    for name, color in (("CUT_OUTER", 1), ("CUT_INNER", 5), ("LABEL", 3)):
        doc.layers.add(name, color=color)
    msp = doc.modelspace()
    msp.add_lwpolyline([(x, y) for x, y in g.exterior.coords], close=True, dxfattribs={"layer": "CUT_OUTER"})
    for r in g.interiors:
        msp.add_lwpolyline([(x, y) for x, y in r.coords], close=True, dxfattribs={"layer": "CUT_INNER"})
    c = g.representative_point()
    msp.add_text(label, height=6, dxfattribs={"layer": "LABEL"}).set_placement((c.x, c.y), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
    doc.saveas(path)


def write_dxf_nest(res, path):
    doc = ezdxf.new("R2010", setup=True); doc.units = ezdxf.units.MM
    for name, color in (("CUT_OUTER", 1), ("CUT_INNER", 5), ("LABEL", 3), ("SHEET", 8)):
        doc.layers.add(name, color=color)
    msp = doc.modelspace(); W, H = res["sheet"]
    msp.add_lwpolyline([(0, 0), (W, 0), (W, H), (0, H)], close=True, dxfattribs={"layer": "SHEET"})
    for pl in res["placed"]:
        g = pl["poly"]
        msp.add_lwpolyline(list(g.exterior.coords), close=True, dxfattribs={"layer": "CUT_OUTER"})
        for r in g.interiors: msp.add_lwpolyline(list(r.coords), close=True, dxfattribs={"layer": "CUT_INNER"})
        c = g.representative_point()
        msp.add_text(pl["label"], height=8, dxfattribs={"layer": "LABEL"}).set_placement((c.x, c.y), align=ezdxf.enums.TextEntityAlignment.MIDDLE_CENTER)
    doc.saveas(path)


def model_json(A):
    """3D viewer data: each part's 2D profile (outer ring + holes), thickness, colour, and 4x4 placements (column-major)."""
    p = A["p"]; out = []
    for P in all_parts(A):
        g = P.outline(p).simplify(0.2)
        out.append(dict(key=P.key, name=P.name, kit=part_kit(P, A), t=P.t, color=P.color,
                        rings=[[[round(x, 2), round(y, 2)] for x, y in r[:-1]] for r in rings(g)],
                        instances=[dict(side=s, m=[round(v, 5) for v in M.T.ravel()]) for s, M in P.instances()]))
    return dict(units="mm", axes="x right, y forward, z up; origin on the floor at the backrest plane", parts=out)


def stl(A, path, which=("frame", "everyday", "offroad", "option")):
    """Binary STL of the assembly (each plate extruded to thickness). For viewing, not for CAM."""
    p = A["p"]; tris = []
    for P in all_parts(A):
        if part_kit(P, A) not in which: continue
        if part_kit(P, A) in ("everyday", "offroad") and part_kit(P, A) != p["arm"]: continue
        g = P.outline(p).simplify(0.3)
        tri = shapely.constrained_delaunay_triangles(g)
        faces = [np.array(t.exterior.coords)[:3] for t in tri.geoms]
        for side, M in P.instances():
            def W(u, v, w): return (M @ np.array([u, v, w, 1.0]))[:3]
            flip = np.linalg.det(M[:3, :3]) < 0
            for f in faces:
                for w, rev in ((P.t / 2, False), (-P.t / 2, True)):
                    q = [W(x, y, w) for x, y in f]
                    if rev ^ flip: q = q[::-1]
                    tris.append(q)
            for r in rings(g):
                ccw = Polygon(r).exterior.is_ccw
                for (x0, y0), (x1, y1) in zip(r[:-1], r[1:]):
                    a, b, c, d = W(x0, y0, -P.t / 2), W(x1, y1, -P.t / 2), W(x1, y1, P.t / 2), W(x0, y0, P.t / 2)
                    q1, q2 = [a, b, c], [a, c, d]
                    if flip: q1, q2 = q1[::-1], q2[::-1]
                    tris += [q1, q2]
    with open(path, "wb") as f:
        f.write(b"flatpack-wheelchair".ljust(80, b" ")); f.write(struct.pack("<I", len(tris)))
        for q in tris:
            q = np.asarray(q, dtype=np.float32); n = np.cross(q[1] - q[0], q[2] - q[0]); l = np.linalg.norm(n)
            n = n / l if l > 0 else n
            f.write(struct.pack("<12fH", *n, *q[0], *q[1], *q[2], 0))
    return len(tris)


# ----------------------------------------------------------------------------- SVG previews
def _path(rs, fy=-1.0):
    return "".join("M" + "L".join(f"{x:.1f} {fy * y:.1f}" for x, y in r) + "Z" for r in rs)


def side_svg(A, path):
    """Right side elevation: side plate, active caster kit base plate, wheel, caster, footplate."""
    p, g = A["p"], A["g"]
    SP = [P for P in A["parts"] if P.key == "SP"][0]
    pre = "A" if p["arm"] == "everyday" else "O"
    AB = [P for P in A["parts"] if P.key == pre + "B"][0]
    c = p["casters"][p["caster_in"]]; br = A["arms"][p["arm"]]["barrel"]
    R = p["wheel_d"] / 2; ya, dz = p["axle_use"]; za = g["AH"] + dz
    zf = p["fp_rows"][p["fp_row_use"]]
    el = [f'<line x1="-400" y1="0" x2="1000" y2="0" stroke="#888" stroke-width="2"/>',
          f'<circle cx="{ya}" cy="{-za}" r="{R}" fill="none" stroke="#555" stroke-width="3"/>',
          f'<path d="{_path(rings(SP.outline(p)))}" fill="#8796ab" fill-rule="evenodd" stroke="#333" stroke-width="1.5"/>',
          f'<path d="{_path(rings(AB.outline(p)))}" fill="#3f6d9a" fill-rule="evenodd" stroke="#1f3d5a" stroke-width="1.5"/>',
          f'<rect x="{br["y"] - p["barrel_od"] / 2}" y="{-br["z_t"]}" width="{p["barrel_od"]}" height="{br["z_t"] - br["z_b"]}" fill="#ccc" stroke="#333"/>',
          f'<polyline points="{br["y"]},{-br["z_b"]} {br["y"]},{-(c["d"] / 2 + 16)} {br["y"] - c["trail"]},{-c["d"] / 2}" fill="none" stroke="#333" stroke-width="5"/>',
          f'<circle cx="{br["y"] - c["trail"]}" cy="{-c["d"] / 2}" r="{c["d"] / 2}" fill="none" stroke="#333" stroke-width="3"/>',
          f'<line x1="{p["fp_y0"]}" y1="{-zf}" x2="{p["fp_y1"]}" y2="{-zf}" stroke="#7b68a6" stroke-width="8"/>']
    svg = f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-360 -{max(900, p["SRH"] + p["back_h"] + 120):.0f} 1300 {max(940, p["SRH"] + p["back_h"] + 160):.0f}"><rect x="-360" y="-2000" width="3000" height="4000" fill="#fff"/>{"".join(el)}</svg>'
    open(path, "w").write(svg)


def nest_svg(res, path, colors):
    W, H = res["sheet"]
    el = [f'<rect x="0" y="0" width="{W}" height="{H}" fill="#f4f4f4" stroke="#999" stroke-width="4"/>']
    for pl in res["placed"]:
        el.append(f'<path d="{_path([[(x, H - y) for x, y in r] for r in rings(pl["poly"])], 1)}" fill="{colors.get(pl["label"], "#888")}" fill-rule="evenodd" stroke="#222" stroke-width="2"/>')
    el.append(f'<line x1="{res["used_len"]}" y1="0" x2="{res["used_len"]}" y2="{H}" stroke="#c33" stroke-width="6" stroke-dasharray="18 12"/>')
    open(path, "w").write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="-10 -10 {W + 20} {H + 20}">{"".join(el)}</svg>')


def write_all(A, out, report, sheet=(2500.0, 1250.0), kits=("frame", "everyday", "offroad"), options=False, do_nest=True):
    os.makedirs(os.path.join(out, "dxf"), exist_ok=True)
    p = A["p"]; rows = bom(A)
    for P in all_parts(A):
        k = part_kit(P, A)
        if k not in kits and not (options and k == "option"): continue
        q = len(P.instances())
        fn = f"{k}_{P.key}_{P.name.replace(',', '').replace(' ', '-').replace('(', '').replace(')', '')}_x{q}.dxf"
        write_dxf_part(P, A, os.path.join(out, "dxf", fn), f"{P.key} x{q} t{P.t:g}")
    with open(os.path.join(out, "bom.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, fieldnames=[k for k in rows[0] if k != "bbox_mm"] + ["bbox_mm"]); w.writeheader()
        for r in rows: w.writerow(r)
    json.dump(model_json(A), open(os.path.join(out, "model.json"), "w"), separators=(",", ":"))
    report["files"] = dict(stl_triangles=stl(A, os.path.join(out, "assembly.stl")))
    side_svg(A, os.path.join(out, "side.svg"))
    if do_nest:
        items = [(P.key, P.outline(p)) for P in all_parts(A) if part_kit(P, A) in kits for _ in P.instances()]
        res = nestmod.best_nest(items, sheet[0], sheet[1], tries=3, gap=6.0, res=3.0)
        write_dxf_nest(res, os.path.join(out, "dxf", f"NEST_{sheet[0]:.0f}x{sheet[1]:.0f}.dxf"))
        nest_svg(res, os.path.join(out, "nest.svg"), {P.key: P.color for P in all_parts(A)})
        report["nest"] = dict(sheet_mm=list(sheet), used_length_mm=round(res["used_len"]), utilisation=round(res["util_used"], 3),
                              failed=res["failed"], kits=list(kits))
    report["bom"] = rows
    json.dump(report, open(os.path.join(out, "report.json"), "w"), indent=1, default=str)
    return report
