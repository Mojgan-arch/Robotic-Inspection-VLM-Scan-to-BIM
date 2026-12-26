"""Final offline hall layout. Coordinates and dimensions are in metres."""
import argparse
from itertools import combinations
from pathlib import Path

import ifcopenshell as ifc
import ifcopenshell.validate
from ifcopenshell.api import geometry, material, root, spatial, style
import numpy as np

from .access import read_bounds, audit, plan
from .piping import guid


def add_terrain(model, rise=.10, run=3.0):
    """Add a switchback stair, two platform levels and the experimental lane."""
    if not (.10 <= rise <= .12 and 2.8 <= run <= 3.1):
        raise ValueError("Check test riser or ramp length")
    h = 6*rise
    if not 10 <= np.degrees(np.arctan(h/run)) <= 15:
        raise ValueError("Ramp outside the 10 to 15 degree test range")
    storey, = model.by_type("IfcBuildingStorey")
    body = next(c for c in model.by_type("IfcGeometricRepresentationSubContext") if c.ContextIdentifier == "Body")
    materials, colors, expected = {}, {}, {}
    palette = {"Steel": (.22, .34, .44), "Galvanized steel": (.55, .66, .72),
               "Yellow steel": (.99, .65, .05), "Test rubber": (.83, .23, .08)}
    vertical = model.createIfcDirection((0., 0., 1.))

    def prism(x, width, yz):
        # A local XY profile in the hall YZ plane, extruded along positive X.
        points = [model.createIfcCartesianPoint([float(y), float(z)]) for y, z in yz]
        curve = model.createIfcPolyline(points+[points[0]])
        section = model.createIfcArbitraryClosedProfileDef("AREA", None, curve)
        frame = model.createIfcAxis2Placement3D(model.createIfcCartesianPoint((float(x), 0., 0.)),
                                               model.createIfcDirection((1., 0., 0.)),
                                               model.createIfcDirection((0., 1., 0.)))
        return model.createIfcExtrudedAreaSolid(section, frame, vertical, float(width))

    def box(x, y, z, dx, dy, dz):
        return prism(x, dx, [(y,z), (y+dy,z), (y+dy,z+dz), (y,z+dz)])

    def item(name, kind, subtype, solids, finish="Steel"):
        obj = root.create_entity(model, ifc_class=kind, predefined_type=subtype, name=name)
        obj.GlobalId, obj.Tag = guid(name), name
        expected[name] = kind
        spatial.assign_container(model, products=[obj], relating_structure=storey)
        geometry.edit_object_placement(model, product=obj, matrix=np.eye(4))
        rep = model.createIfcShapeRepresentation(body, "Body", "SweptSolid", solids)
        geometry.assign_representation(model, product=obj, representation=rep)
        if finish not in colors:
            materials[finish] = material.add_material(model, name=finish)
            colors[finish] = style.add_style(model, name=finish)
            rgb = dict(zip(("Red","Green","Blue"), palette[finish]))
            style.add_surface_style(model, style=colors[finish], ifc_class="IfcSurfaceStyleShading",
                                    attributes={"SurfaceColour": rgb})
        material.assign_material(model, products=[obj], material=materials[finish])
        style.assign_representation_styles(model, shape_representation=rep, styles=[colors[finish]])

    def rail(name, x, y, dx, dy, base, end=None, steps=None):
        """Two rails and upright posts along one horizontal or sloping edge."""
        end = base if end is None else end
        n = int(np.ceil(max(dx,dy)/1.15))
        parts = []
        for lift in (.52, 1.04):
            if dx:
                parts.append(box(x,y,base+lift,dx,.04,.05))
            else:
                a, b = base+lift, end+lift
                parts.append(prism(x,.04,[(y,a),(y+dy,b),(y+dy,b+.05),(y,a+.05)]))
        for f in np.linspace(0,1,n+1):
            u, v = x+f*max(0,dx-.04), y+f*max(0,dy-.04)
            if dx:
                parts.append(box(u,v,base,.04,.04,1.04))
                continue
            a, b = [base+(end-base)*(pos-y)/dy for pos in (v,v+.04)]
            low, high = a, b
            if steps:
                index = int((v+.02-y)*(steps-1)/dy)
                step = index+1 if end > base else steps-1-index
                low = high = min(base,end)+abs(end-base)*step/steps
            parts.append(prism(u,.04,[(v,low),(v+.04,high),(v+.04,b+1.04),(v,a+1.04)]))
        item("Rail-"+name, "IfcRailing", "GUARDRAIL", parts, "Yellow steel")

    def flight(x, width, y, sign, bottom, count, step, tread):
        # Last riser meets the adjacent landing. A continuous folded profile
        # follows the nosings with a sloping underside.
        line = [(y,bottom)]
        for i in range(count):
            line.append((y+sign*i*tread, bottom+(i+1)*step))
            if i < count-1:
                line.append((y+sign*(i+1)*tread, bottom+(i+1)*step))
        # The landing supplies the final riser. Terminate the solid below it.
        line.pop()
        line.append((y+sign*(count-1)*tread, bottom+(count-2)*step))
        line.append((y+sign*tread, bottom))
        return prism(x, width, line)

    # West bay. Independent main deck and upper landing share a flush edge.
    item("Deck-Main","IfcSlab","FLOOR",[box(8.,12.,3.84,1.8,6.3,.16)])
    item("Deck-Bridge","IfcSlab","LANDING",[box(9.8,16.7,3.80,1.75,1.6,.20)])
    item("Deck-Half","IfcSlab","LANDING",[box(9.85,11.8,1.80,3.35,1.6,.20)])
    for i, x in enumerate((8.08,9.58,11.48)):
        start = 12. if i < 2 else 16.4
        item(f"Deck-Beam-{i}","IfcBeam","BEAM",[box(x,start,3.62,.12,18.3-start,.22 if i<2 else .18)])
        for j,y in enumerate((12.1,14.4,16.45) if i < 2 else (16.45,)):
            item(f"Deck-Post-{i}-{j}","IfcColumn","COLUMN",[box(x,y,0.,.12,.12,3.62)])
    for i,x in enumerate((9.95,12.95)):
        for j,y in enumerate((12.1,13.16)):
            item(f"Half-Post-{i}-{j}","IfcColumn","COLUMN",[box(x,y,0.,.12,.12,1.8)])
    item("Stair-Main","IfcStair","HALF_TURN_STAIR",
         [flight(11.61,1.59,16.7,-1,0.,12,2/12,.30),
          flight(9.87,1.6,13.4,1,2.,12,2/12,.30)], "Galvanized steel")
    rail("Deck-W",8.,12.,0,6.3,4.)
    rail("Deck-S",8.04,12.,1.76,0,4.)
    rail("Deck-E",9.76,12.04,0,4.66,4.)
    rail("Deck-N",8.04,18.26,3.47,0,4.)
    rail("Bridge",11.51,16.7,0,1.6,4.)
    rail("Half-S",9.85,11.8,3.35,0,2.)
    for i,x in enumerate((9.85,13.16)):
        rail(f"Half-{i}",x,11.84,0,1.56,2.)
    for i,x in enumerate((11.61,13.16,9.87,11.43)):
        rail(f"Main-{i}",x,13.4,0,3.3,2.,0. if i<2 else 4.,12)

    # East bay. Two approaches to a shared experimental landing.
    item("Deck-Test","IfcSlab","LANDING",[box(17.,12.,h-.14,3.8,1.7,.14)])
    for i,x in enumerate((17.05,18.85,20.60)):
        item(f"Test-Beam-{i}","IfcBeam","BEAM",[box(x,12.,h-.26,.14,1.7,.12)])
        for j,y in enumerate((12.08,13.45)):
            item(f"Test-Post-{i}-{j}","IfcColumn","COLUMN",[box(x,y,0.,.14,.14,h-.26)])
    item("Ramp-Test","IfcRamp","STRAIGHT_RUN_RAMP",
         [prism(17.05,1.8,[(13.7,0.),(13.7+run,0.),(13.7,h)])],"Galvanized steel")
    item("Stair-Test","IfcStair","STRAIGHT_RUN_STAIR",
         [flight(19.05,1.60,15.3,-1,0.,6,rise,.32)],"Galvanized steel")
    rail("Test-S",17.,12.,3.8,0,h)
    for i,x in enumerate((17.,20.76)):
        rail(f"Test-{i}",x,12.04,0,1.66,h)
    for i,x in enumerate((17.05,18.81,19.05,20.61)):
        rail(f"Approach-{i}",x,13.7,0,run if i<2 else 1.60,h,0.,None if i<2 else 6)
    for i, height in enumerate((.05,.075,.10)):
        item(f"Go2-Obstacle-{i+1}", "IfcBuildingElementProxy", "ELEMENT",
             [box(20.95,16.5-i*1.35,0.,1.30,.20,height)], "Test rubber")
    return expected


def verify_terrain(model, expected, bounds):
    """Check all new solids against each other and against earlier product boxes."""
    from shapely.geometry import Polygon
    profiles = {}
    for name, kind in expected.items():
        obj = model.by_guid(guid(name))
        if obj.is_a() != kind or len(obj.ContainedInStructure) != 1:
            raise ValueError(name)
        profiles[name] = []
        for solid in obj.Representation.Representations[0].Items:
            x = solid.Position.Location.Coordinates[0]
            section = Polygon([p.Coordinates for p in solid.SweptArea.OuterCurve.Points])
            if not section.is_valid or section.area <= 0 or solid.Depth <= 0:
                raise ValueError(f"Invalid extrusion: {name}")
            profiles[name].append((x, x+solid.Depth, section))
    for a,b in combinations(bounds,2):
        if a not in expected and b not in expected:
            continue
        low, high = bounds[a]
        other_low, other_high = bounds[b]
        if min(np.minimum(high,other_high)-np.maximum(low,other_low)) <= 1e-6:
            continue
        if a in expected and b in expected:
            if all(min(q,v)-max(p,u) <= 1e-6 or left.intersection(right).area < 1e-8
                   for p,q,left in profiles[a] for u,v,right in profiles[b]):
                continue
        raise ValueError(f"Terrain clash: {a}, {b}")


def finalize(source, destination, rise=.10, run=3.0):
    """Extend an existing Phase 1.6 IFC without rewriting its products."""
    from .access import flight_audit, terrain_margins
    model = ifc.open(str(source))
    old = {obj.GlobalId: obj.Name for obj in model.by_type("IfcElement")}
    if model.schema != "IFC4" or len(old) != 256 or "DB-04" not in old.values():
        raise ValueError("Expected hall_v06.ifc")
    expected = add_terrain(model, rise, run)
    # Validate the serialized representation before publishing a new version.
    import tempfile
    with tempfile.TemporaryDirectory() as folder:
        path = Path(folder)/"candidate.ifc"
        model.write(str(path))
        saved = ifc.open(str(path))
        logger = ifcopenshell.validate.json_logger()
        ifcopenshell.validate.validate(saved, logger, express_rules=True)
        if logger.statements:
            raise ValueError(logger.statements[:2])
        elements = saved.by_type("IfcElement")
        if len({e.GlobalId for e in elements}) != len(old)+len(expected):
            raise ValueError("Product identity mismatch")
        if any(saved.by_guid(k).Name != v for k,v in old.items()):
            raise ValueError("Original product changed")
        bounds = read_bounds(path)
        verify_terrain(saved,expected,bounds)
        print(audit(bounds))
        print(terrain_margins(bounds))
        print(flight_audit(bounds))
        with destination.open("xb") as output:
            output.write(path.read_bytes())
    return len(elements)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", type=Path)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--rise", type=float, default=.10)
    parser.add_argument("--run", type=float, default=3.)
    args = parser.parse_args()
    print(finalize(args.source, args.destination, args.rise, args.run), "products")
