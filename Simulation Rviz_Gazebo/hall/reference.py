"""Phase 1 reference fixture. Only simulation authors and evaluators use this module."""
import argparse
from pathlib import Path
from uuid import NAMESPACE_URL, uuid5

import ifcopenshell as ifc
import ifcopenshell.geom
import ifcopenshell.validate
from ifcopenshell.api import aggregate, context, geometry, root, spatial, style, unit
from ifcopenshell.util.unit import calculate_unit_scale
import numpy as np


def envelope(length=30., width=20., height=9., thickness=0.2):
    """Return each box as (IFC class, minimum XYZ, extent XYZ) in metres."""
    t = thickness
    if not np.isfinite([length, width, height, t]).all() or min(length, width) <= 2*t or min(height, t) <= 0:
        raise ValueError("Invalid envelope dimensions")
    return {
        "Floor": ("IfcSlab", (0, 0, -t), (length, width, t)),
        "South": ("IfcWall", (0, 0, 0), (length, t, height)),
        "North": ("IfcWall", (0, width-t, 0), (length, t, height)),
        "West": ("IfcWall", (0, t, 0), (t, width-2*t, height)),
        "East": ("IfcWall", (length-t, t, 0), (t, width-2*t, height)),
    }


def framed_hall(length=30., width=20., height=9., thickness=0.2):
    """Keep the original walls and fit a flat roof between their inner faces."""
    boxes = envelope(length, width, height, thickness)
    t = thickness
    post, girder, deck = 0.4, 0.8, 0.15
    bays, rows = 5, 7
    span = width - 2*t
    pitch = (length - 2*t - post) / bays
    soffit = height - deck
    bearing = soffit - girder
    if pitch <= post or span <= max(2*post, 0.16*(rows+1)) or bearing <= 0:
        raise ValueError("Insufficient space for the frame")
    for i in range(bays+1):
        x = t + i*pitch
        for side, y in (("South", t), ("North", width-t-post)):
            boxes[f"Column-{i+1:02}-{side}"] = ("IfcColumn", (x, y, 0), (post, post, bearing))
        boxes[f"Girder-{i+1:02}"] = ("IfcBeam", (x, t, bearing), (post, span, girder))
        if i < bays:
            for j in range(1, rows+1):
                y = t + j*span/(rows+1) - 0.08
                boxes[f"Joist-{i+1:02}-{j:02}"] = (
                    "IfcBeam", (x+post, y, soffit-0.30), (pitch-post, 0.16, 0.30))
    boxes["Roof"] = ("IfcRoof", (t, t, soffit), (length-2*t, span, deck))
    return boxes


def build(boxes):
    """Build an IFC4 project with one storey and editable extrusions."""
    model = ifc.file(schema="IFC4")

    def entity(kind, name):
        obj = root.create_entity(model, ifc_class=kind, name=name)
        obj.GlobalId = ifc.guid.compress(uuid5(NAMESPACE_URL, "scan-bim/factory-01/"+name).hex)
        return obj

    parent = entity("IfcProject", "Factory 01")
    unit.assign_unit(model, units=[unit.add_si_unit(model, unit_type=k+"UNIT")
                                   for k in ("LENGTH", "AREA", "VOLUME")])
    main = context.add_context(model, context_type="Model")
    body = context.add_context(model, context_type="Model", context_identifier="Body",
                               target_view="MODEL_VIEW", parent=main)
    for kind, name in [("IfcSite", "Site"), ("IfcBuilding", "Hall"), ("IfcBuildingStorey", "Ground")]:
        child = entity(kind, name)
        aggregate.assign_object(model, products=[child], relating_object=parent)
        parent = child
    finishes = {}
    colors = {"IfcColumn": (0.18, 0.36, 0.51), "IfcBeam": (0.33, 0.53, 0.65),
              "IfcRoof": (0.74, 0.79, 0.82)}
    for name, (kind, origin, size) in boxes.items():
        product = entity(kind, name)
        if kind in colors:
            product.PredefinedType = {"IfcColumn": "COLUMN", "IfcBeam": "JOIST" if name.startswith("Joist-") else "BEAM",
                                      "IfcRoof": "FLAT_ROOF"}[kind]
        spatial.assign_container(model, products=[product], relating_structure=parent)
        dx, dy, dz = size
        rep = geometry.add_wall_representation(model, context=body, length=dx, thickness=dy, height=dz)
        geometry.assign_representation(model, product=product, representation=rep)
        if kind in colors:
            if kind not in finishes:
                finishes[kind] = style.add_style(model, name=kind)
                rgb = dict(zip(("Red", "Green", "Blue"), colors[kind]))
                style.add_surface_style(model, style=finishes[kind], ifc_class="IfcSurfaceStyleShading",
                                        attributes={"SurfaceColour": rgb})
            style.assign_representation_styles(model, shape_representation=rep, styles=[finishes[kind]])
        matrix = np.eye(4)
        matrix[:3, 3] = origin
        geometry.edit_object_placement(model, product=product, matrix=matrix)
    return model


def verify(path, boxes, piping=frozenset(), services=None):
    """Reopen the IFC and check schema, units, classes and world bounds."""
    model = ifc.open(str(path))
    logger = ifcopenshell.validate.json_logger()
    ifcopenshell.validate.validate(model, logger, express_rules=True)
    if logger.statements:
        raise ValueError(logger.statements[:2])
    elements = model.by_type("IfcElement")
    if services:
        boxes = boxes | services[0]
    if model.schema != "IFC4" or calculate_unit_scale(model) != 1 or len(elements) != len(boxes)+len(piping):
        raise ValueError("Unexpected schema, units or element count")
    settings = ifcopenshell.geom.settings()
    settings.set(settings.USE_WORLD_COORDS, True)
    ids = {}
    bounds = {}
    for obj in elements:
        if obj.Name in ids or len(obj.ContainedInStructure) != 1:
            raise ValueError(obj.Name)
        shape = ifcopenshell.geom.create_shape(settings, obj)
        points = np.array(shape.geometry.verts).reshape(-1, 3)
        bounds[obj.Name] = points.min(0), points.max(0)
        ids[obj.Name] = obj.GlobalId
        if obj.Name in piping:
            if obj.is_a() not in ("IfcPipeSegment", "IfcPipeFitting", "IfcValve"):
                raise ValueError(obj.Name)
            continue
        kind, origin, size = boxes[obj.Name]
        if obj.is_a() != kind:
            raise ValueError(obj.Name)
        tolerance = 0.001 if kind in ("IfcPump", "IfcTank") else 1e-6
        np.testing.assert_allclose([points.min(0), points.max(0)],
                                   [origin, np.add(origin, size)], atol=tolerance, rtol=0)
    if piping:
        from .piping import verify_network
        verify_network(model, piping, bounds)
    if services:
        from .services import verify_services
        verify_services(model, bounds, services)
    return ids


def main():
    """Write to a fresh destination and report checked element identifiers."""
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("output", type=Path)
    parser.add_argument("--framed", action="store_true", help="Include columns, beams and flat roof")
    parser.add_argument("--equipment", action="store_true", help="Include frame, tanks and pumps")
    parser.add_argument("--tank-radius", type=float, default=1.6)
    parser.add_argument("--tank-height", type=float, default=5.)
    parser.add_argument("--pump-scale", type=float, default=1.)
    parser.add_argument("--piping", action="store_true", help="Include equipment and suction manifold")
    parser.add_argument("--pipe-diameter", type=float, default=.30)
    parser.add_argument("--header-y", type=float, default=11.4)
    parser.add_argument("--discharge", action="store_true", help="Add discharge branches and rack")
    parser.add_argument("--rack-level", type=float, default=4.6)
    parser.add_argument("--services", action="store_true", help="Add HVAC, cable trays and boards")
    parser.add_argument("--service-level", type=float, default=6.)
    args = parser.parse_args()
    if not args.services and args.service_level != 6.:
        parser.error("--service-level requires --services")
    args.discharge |= args.services
    if not args.discharge and args.rack_level != 4.6:
        parser.error("--rack-level requires --discharge")
    args.piping |= args.discharge
    if not args.piping and (args.pipe_diameter, args.header_y) != (.30, 11.4):
        parser.error("Pipe options require --piping")
    args.equipment |= args.piping
    piping = set()
    path = args.output
    if path.suffix.lower() != ".ifc":
        parser.error("Choose an .ifc file")
    boxes = framed_hall() if args.framed or args.equipment else envelope()
    if args.discharge:
        from .discharge import rack_boxes
        boxes.update(rack_boxes(args.rack_level))
    model = build(boxes)
    if args.equipment:
        from .equipment import equipment, layout, add_equipment
        machines = equipment(args.tank_radius, args.tank_height, args.pump_scale)
        boxes = layout(boxes, machines)
        add_equipment(model, machines)
        if args.piping:
            from .piping import add_piping
            piping = add_piping(model, machines, args.pipe_diameter, args.header_y,
                                args.rack_level if args.discharge else None)
    elif (args.tank_radius, args.tank_height, args.pump_scale) != (1.6, 5., 1.):
        parser.error("Equipment dimensions require --equipment")
    services = None
    if args.services:
        from .services import add_services
        services = add_services(model, args.service_level)
    data = model.to_string()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("x", encoding="utf-8") as stream:
        stream.write(data)
    print(verify(path, boxes, piping, services))


if __name__ == "__main__":
    main()
