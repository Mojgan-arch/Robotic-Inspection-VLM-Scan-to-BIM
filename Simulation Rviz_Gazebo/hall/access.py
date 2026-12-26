"""Offline reference-only clearance checks for the 30 by 20 metre factory."""
import argparse
from pathlib import Path

import ifcopenshell as ifc
import ifcopenshell.geom
import numpy as np


# Circular planning envelopes (radius, minimum headroom), metres.
PROFILES = {"Go2": (.65, .85), "Waffle": (.55, .50)}
ROUTES = {
    "Rack": [(2., 4.), (28.2, 4.)],
    "Pumps": [(2., 6.3), (28.2, 6.3)],
    "East": [(28.2, 4.), (28.2, 18.2)],
    "Tanks": [(28.2, 18.2), (2., 18.2)],
}


def read_bounds(path):
    """Derive global XYZ extents from the exported products, including valves."""
    model = ifc.open(str(path))
    settings = ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS, True)
    bounds = {}
    for obj in model.by_type("IfcElement"):
        shape = ifcopenshell.geom.create_shape(settings, obj)
        vertices = np.asarray(shape.geometry.verts).reshape(-1, 3)
        bounds[obj.Name] = vertices.min(0), vertices.max(0)
    return bounds


def clearance(bounds, points, radius, height):
    """Minimum signed plan margin over continuous axis-aligned centreline segments."""
    if len(points) < 2 or not (radius > 0 and height > 0):
        raise ValueError("Invalid route or planning envelope")
    best = (float("inf"), "")
    for a, b in zip(points, points[1:]):
        lo, hi = np.minimum(a, b), np.maximum(a, b)
        if np.count_nonzero(hi-lo) != 1 or not np.isfinite([lo, hi]).all():
            raise ValueError("Expected a finite axis-aligned segment")
        for name, (low, high) in bounds.items():
            if name == "Floor" or high[2] <= 0 or low[2] > max(1.3, height):
                continue
            gap = np.maximum(0., np.maximum(low[:2]-hi, lo-high[:2]))
            best = min(best, (float(np.linalg.norm(gap)-radius), name))
    return best


def routes_for(bounds):
    """The cabinet aisle meets the west end of the rack route."""
    if "DB-01" in bounds:
        routes = ROUTES | {"Boards": [(2., 4.), (2., 2.11), (26.5, 2.11)]}
        if "Ramp-Test" in bounds:
            routes.update({"Main": [(12.4,18.2),(12.4,17.55)],
                           "Ramp": [(17.95,18.2),(17.95,17.55)],
                           "Steps": [(19.85,18.2),(19.85,16.3)],
                           "Lane": [(21.6,18.2),(21.6,17.55)]})
        return routes
    return ROUTES


def audit(bounds):
    """Reject blocked segments. Report the nearest obstacle on each route."""
    if not {"Floor", "D-Cap", "Rack-01-Shoe", "Header-1"} <= bounds.keys():
        raise ValueError("Expected the discharge hall")
    rows = {}
    for robot, profile in PROFILES.items():
        for name, points in routes_for(bounds).items():
            margin, obstacle = clearance(bounds, points, *profile)
            if margin <= 0:
                raise ValueError(f"{robot} blocked on {name} by {obstacle}")
            rows[robot, name] = (margin, obstacle)
    return rows


def flight_path():
    """Indoor reference-only out-and-back sweep, XYZ in metres."""
    out = [(28.2,10.,1.),(28.2,10.,7.18),(28.2,15.,7.18),(2.,15.,7.18),
           (2.,10.,7.18),(26.,10.,7.18),(26.,4.,7.18),(26.,1.3,7.18)]
    return out + out[-2::-1]


def flight_audit(bounds, path=None, radius=.60):
    """Exact minimum distance from each orthogonal leg to world product boxes."""
    path = flight_path() if path is None else path
    if len(path)<2 or not np.isfinite(radius) or radius<=0:
        raise ValueError("Invalid flight profile")
    results = []
    for a,b in zip(path,path[1:]):
        lo, hi = np.minimum(a,b), np.maximum(a,b)
        if lo.shape != (3,) or np.count_nonzero(hi-lo)!=1 or not np.isfinite([lo,hi]).all():
            raise ValueError("Expected a finite orthogonal flight leg")
        best = min((float(np.linalg.norm(np.maximum(0.,np.maximum(low-hi,lo-high)))-radius),name)
                   for name,(low,high) in bounds.items())
        if best[0] <= 0:
            raise ValueError(f"Blocked flight leg {a} to {b}: {best}")
        results.append(best)
    return results


def terrain_margins(bounds):
    """Go2 lateral fit only. Ignore the grade of each walking surface."""
    radius = PROFILES["Go2"][0]
    pairs = {"Ramp": ("Rail-Approach-0","Rail-Approach-1"),
             "Steps": ("Rail-Approach-2","Rail-Approach-3"),
             "Lower": ("Rail-Main-0","Rail-Main-1"),
             "Upper": ("Rail-Main-2","Rail-Main-3"),
             "Obstacles": ("Rail-Test-1","TK-03")}
    widths = {k:float(bounds[b][0][0]-bounds[a][1][0]) for k,(a,b) in pairs.items()}
    widths["Turn"] = float(bounds["Deck-Half"][1][1]-bounds["Rail-Half-S"][1][1])
    margins = {name: width/2-radius for name,width in widths.items()}
    if min(margins.values()) <= 0:
        raise ValueError("Insufficient Go2 lateral clearance")
    return margins


def plan(bounds, path):
    """Draw the checked geometry and centrelines in a new standalone SVG."""
    rows = audit(bounds)
    routes = routes_for(bounds)
    version = "06" if "Boards" in routes else "05"
    if "Ramp-Test" in bounds:
        version = "07"
        flight_audit(bounds)
    lines = ['<svg xmlns="http://www.w3.org/2000/svg" width="1080" height="900" viewBox="0 0 1080 900">',
             '<rect width="1080" height="900" fill="#f7fafc"/>',
             '<g font-family="Segoe UI, sans-serif" fill="#182f42">',
             f'<text x="60" y="46" font-size="29" font-weight="700">Pump hall {version}   /   Access study</text>',
             '<text x="60" y="77" font-size="17">30 × 20 m   ·   North up   ·   Green = ground route   ·   Dashed red = X500 at 7.18 m</text>' if version=="07" else '<text x="60" y="77">Ground routes · North up</text>',
             '<g transform="translate(60 746) scale(32 -32)">']
    for name, (a, b) in bounds.items():
        if name == "Floor" or a[2] > 1.3 and not name.startswith(("D-","Deck-Main","Deck-Half")):
            continue
        fill = ("#178e86" if name.startswith("TK-") and len(name)==5 else
                "#ee9045" if name.startswith("P-") and len(name)==4 else
                "#c04b43" if "Valve" in name else "#425c73")
        if name.startswith("D-"):
            fill = "#88b4d7"
        if name.startswith("DB-"):
            fill = "#7451a3"
        if name.startswith(("Deck-","Ramp-","Stair-","Go2-")):
            fill = "#c98631"
        lines.append(f'<rect x="{a[0]}" y="{a[1]}" width="{b[0]-a[0]}" height="{b[1]-a[1]}" fill="{fill}"/>')
    for points in routes.values():
        coords = " ".join(f"{x},{y}" for x,y in points)
        lines.append(f'<polyline points="{coords}" fill="none" stroke="#009554" stroke-width=".10"/>')
    if version=="07":
        coords = " ".join(f"{x},{y}" for x,y,z in flight_path()[1:8])
        lines.append(f'<polyline points="{coords}" fill="none" stroke="#dc224a" stroke-dasharray=".32 .19" stroke-width=".08"/>')
        lines.append('<circle cx="28.2" cy="10" r=".19" fill="#dc224a"/>')
    lines.append('</g>')
    if version=="07":
        for x,y,label in [(9,15.7,"4 m"),(12.4,16,"Stair"),(18,16,"Ramp"),(19.85,14.4,"Steps"),(21.6,15.9,"Test")]:
            lines.append(f'<text x="{60+32*x}" y="{750-32*y}" font-size="12" font-weight="bold" text-anchor="middle">{label}</text>')
    for name in sorted(n for n in bounds if n.startswith("DB-")):
        a, b = bounds[name]
        x, y = (a[:2]+b[:2])/2
        lines.append(f'<text x="{60+32*x}" y="{750-32*y}" text-anchor="middle" fill="white" font-size="10">{name}</text>')
    for name in ("TK-01","TK-02","TK-03","P-01","P-02","P-03","P-04"):
        a, b = bounds[name]
        x, y = (a[:2]+b[:2])/2
        lines.append(f'<text x="{60+32*x}" y="{751-32*y}" text-anchor="middle" fill="white" font-size="15">{name}</text>')
    for i, robot in enumerate(PROFILES):
        values = "     ".join(f"{name} +{rows[robot,name][0]:.2f} m" for name in routes)
        lines.append(f'<text x="60" y="{785+32*i}" font-size="15">{robot}   /   {values}</text>')
    lines.append('<text x="60" y="865" font-size="16">Margins beyond planning radius   ·   Conservative product bounds   ·   Offline only</text></g></svg>')
    with path.open("x", encoding="utf-8") as file:
        file.write("\n".join(lines))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("ifc", type=Path)
    parser.add_argument("--svg", type=Path)
    args = parser.parse_args()
    bounds = read_bounds(args.ifc)
    print(audit(bounds))
    if args.svg:
        plan(bounds, args.svg)
