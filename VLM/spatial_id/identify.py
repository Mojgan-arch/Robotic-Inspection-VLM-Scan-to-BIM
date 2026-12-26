"""Post-run evaluation only. Never imported by the robot or vision policy."""
import argparse
import json
import sys
import zipfile
from pathlib import Path

import ifcopenshell
import ifcopenshell.util.placement as placement
import numpy as np

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "verification"))
import verify as v

REF = v.ROOT / "industrial_environment/reference_ifc/hall_v07.ifc"
SHA = "4f42294a5b8616f9538a03421b566201bdbd4266f7c614643aa6cfbe27ef6166"
GROUPS = {"base":[0], "drive_housing":[1,2,3], "shaft_or_coupling":[4],
          "pump_casing":[5,6], "side_connector":[7,8], "upper_connector":[9,10]}


def observe(archive):
    regions = json.loads((v.HERE / "regions.json").read_bytes())
    parts = v.audit(archive, regions)
    binding = v.digest(json.dumps([v.RUN, regions, parts], sort_keys=True).encode())
    gates = v.decide(parts, v.V / "verification/evidence", binding)
    clouds, centers = [], []
    with zipfile.ZipFile(archive) as z:
        for i in "ABC":
            q, rotation, offset = v.fusion.align(v.fusion.load(z, i)[0])
            centers.append([19.85, 18.2] - (offset @ rotation)[:2])
            clouds.append(q)
    ids = v.fusion.split(np.vstack(clouds))[0]
    return np.array(centers), clouds, np.split(ids, np.cumsum(list(map(len, clouds)))[:-1]), gates, binding


def rank(xy, anchors):
    if xy.shape != (3, 2) or not np.isfinite(xy).all() or len(anchors) < 2:
        raise ValueError("Invalid observations or inventory")
    distances = {k: np.linalg.norm(xy - a, axis=1) for k, a in anchors.items()}
    ranked = sorted(distances, key=lambda k: np.median(distances[k]))
    best = ranked[0]
    gap = min(float(min(distances[k] - distances[best])) for k in ranked[1:])
    worst = float(max(distances[best]))
    spread = float(np.max(np.linalg.norm(xy - np.median(xy, axis=0), axis=1)))
    ok = worst <= 1 and gap >= 2 and spread <= .25
    return dict(match=best if ok else None, worst_m=worst, gap_m=gap, spread_m=spread,
                distances_m={k: distances[k].tolist() for k in ranked})


def surface(points, solid):
    transform = placement.get_axis2placement(solid.Position)
    x, y, z = ((points - transform[:3, 3]) @ transform[:3, :3]).T
    profile = solid.SweptArea
    axial = abs(z - solid.Depth / 2) - solid.Depth / 2
    if profile.is_a("IfcCircleProfileDef"):
        terms = [np.hypot(x, y) - profile.Radius, axial]
    else:
        terms = [abs(x) - profile.XDim / 2, abs(y) - profile.YDim / 2, axial]
    return np.linalg.norm(np.maximum(terms, 0), axis=0) + abs(np.minimum(np.max(terms, axis=0), 0))


def compare(clouds, labels, solids):
    base = solids[0]
    shift = [0, -base.SweptArea.YDim / 2, base.Depth]
    scores = {}
    for k, name in enumerate(v.fusion.NAMES[1:], 1):
        ratios = []
        for cloud, ids in zip(clouds, labels):
            p = cloud[ids == k] + shift
            err = np.minimum.reduce([surface(p, solids[j]) for j in GROUPS[name]])
            ratios.append(float(np.mean(err <= .03)) if len(p) >= 30 else None)
        scores[name] = dict(fractions=ratios, passed=sum(x is not None and x >= .8 for x in ratios) >= 2)
    return scores


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--archive", type=Path, default=Path.home() / "Downloads/Telegram Desktop" / (v.RUN + ".zip"))
    xy, clouds, labels, gates, binding = observe(parser.parse_args().archive)
    if v.digest(REF.read_bytes()) != SHA:
        raise ValueError("IFC revision changed. Review solid groups and registration.")
    model = ifcopenshell.open(str(REF))
    pumps = {p.Tag:p for p in model.by_type("IfcPump")}
    anchors = {}
    for tag, pump in pumps.items():
        base = pump.Representation.Representations[0].Items[0]
        anchors[tag] = (placement.get_local_placement(pump.ObjectPlacement) @
                        [0, -base.SweptArea.YDim / 2, base.Depth, 1])[:2]
    result = rank(xy, anchors)
    tag = result["match"]
    scores = compare(clouds, labels, pumps[tag].Representation.Representations[0].Items) if tag else {}
    passed = tag == "P-01" and gates["all_supported"] and all(s["passed"] for s in scores.values())
    data = dict(episode=v.RUN, binding=binding, reference_sha256=SHA, observed_xy_m=xy.tolist(),
                anchors_m={k:a.tolist() for k,a in anchors.items()}, **result, components=scores,
                simulation_check=passed, inspection=gates)
    out = v.ROOT / "outputs/evaluation/spatial_id"
    out.mkdir(exist_ok=True, parents=True)
    (out / "result.json").write_text(json.dumps(data, indent=2, allow_nan=False))
    from report import report
    (out / "index.html").write_text(report(data), encoding="utf8")
    print(tag, passed, gates)


if __name__ == "__main__":
    main()

