"""Synthetic ventilation and cable containment in the southern service aisle."""
from collections import defaultdict
from itertools import combinations

import numpy as np
from ifcopenshell.api import geometry, root, spatial, style, system
from ifcopenshell.util.placement import get_local_placement

from .piping import guid, X, Y, Z


def add_services(model, level=6.0):
    """Add the two service systems and return expected classes, bounds and links."""
    if not 5.4 <= level <= 7.4:
        raise ValueError("Service bottom elevation must be 5.4 to 7.4 m")
    body = next(c for c in model.by_type("IfcGeometricRepresentationSubContext") if c.ContextIdentifier == "Body")
    storey, = model.by_type("IfcBuildingStorey")
    boxes, products, finishes = {}, {}, {}
    links, supports = set(), set()
    groups = defaultdict(list)

    def product(name, kind, subtype, parts, color, group=None):
        obj = root.create_entity(model, ifc_class=kind, predefined_type=subtype, name=name)
        obj.GlobalId, obj.Tag = guid(name), name
        products[name] = obj
        if group:
            groups[group].append(obj)
        spatial.assign_container(model, products=[obj], relating_structure=storey)
        geometry.edit_object_placement(model, product=obj, matrix=np.eye(4))
        items = []
        starts, sizes = np.array(parts, dtype=float).reshape(-1, 2, 3).transpose(1, 0, 2)
        low = starts.min(0)
        boxes[name] = (kind, low, (starts+sizes).max(0)-low)
        for start, (dx, dy, dz) in zip(starts, sizes):
            profile = model.createIfcRectangleProfileDef("AREA", None, None, float(dx), float(dy))
            point = model.createIfcCartesianPoint((start+[dx/2, dy/2, 0]).tolist())
            frame = model.createIfcAxis2Placement3D(point, None, None)
            items.append(model.createIfcExtrudedAreaSolid(profile, frame, model.createIfcDirection(Z.tolist()), float(dz)))
        rep = model.createIfcShapeRepresentation(body, "Body", "SweptSolid", items)
        geometry.assign_representation(model, product=obj, representation=rep)
        if color not in finishes:
            finishes[color] = style.add_style(model, name=kind)
            rgb = dict(zip(("Red", "Green", "Blue"), color))
            style.add_surface_style(model, style=finishes[color], ifc_class="IfcSurfaceStyleShading",
                                    attributes={"SurfaceColour": rgb})
        style.assign_representation_styles(model, shape_representation=rep, styles=[finishes[color]])

    def join(a, b, point, normal, service):
        pair = []
        for name, direction in ((a, normal), (b, -normal)):
            p = system.add_port(model, element=products[name])
            p.Name = name+"-to-"+(b if name == a else a)
            p.GlobalId = guid(p.Name)
            p.PredefinedType = "DUCT" if service == "VENTILATION" else "CABLECARRIER"
            p.SystemType, p.FlowDirection = service, "SOURCEANDSINK"
            ref = X if direction[2] else Z
            matrix = np.eye(4)
            matrix[:3, :3] = np.column_stack((ref, np.cross(direction, ref), direction))
            matrix[:3, 3] = point
            geometry.edit_object_placement(model, product=p, matrix=matrix)
            pair.append(p)
        model.createIfcRelConnectsPorts(guid(a+"/"+b), None, None, None, *pair, None)
        links.add((a, b, service))

    def support(a, b):
        model.createIfcRelConnectsElements(guid(a+"/"+b), None, "Service support", None,
                                           None, model.by_guid(guid(a)), model.by_guid(guid(b)))
        supports.add((a, b))

    metal, trim, steel = (.59, .69, .74), (.33, .47, .54), (.24, .33, .41)
    z = level
    air, cable = "VENTILATION", "ELECTRICAL"
    # Both runs have 500 mm undersides. Only the duct has a top face.
    def channel(x, end, y, closed):
        length, t = end-x, .015
        parts = [(x, y-.25, z, length, .50, t)]
        for side in (y-.25, y+.25-t):
            parts.append((x, side, z+t, length, t, .30-t*(1+int(closed))))
        if closed:
            parts.append((x, y-.25, z+.30-t, length, .50, t))
        return parts

    y = 2.
    previous = "AH-Grille-W"
    product(previous, "IfcAirTerminal", "GRILLE", [(2.9, y-.28, z-.03, .10, .56, .36)], trim, air)
    for i, (x, end) in enumerate(((3., 8.9), (9.1, 14.9), (15.1, 20.9), (21.1, 27.)), 1):
        segment = f"AH-Duct-{i}"
        product(segment, "IfcDuctSegment", "RIGIDSEGMENT", channel(x, end, y, True), metal, air)
        join(previous, segment, (x, y, z+.15), X, air)
        if i < 4:
            previous = f"AH-Coupler-{i}"
            product(previous, "IfcDuctFitting", "CONNECTOR", channel(end, end+.20, y, True), trim, air)
        else:
            previous = "AH-Grille-E"
            product(previous, "IfcAirTerminal", "GRILLE", [(end, y-.28, z-.03, .1, .56, .36)], trim, air)
        join(segment, previous, (end, y, z+.15), X, air)

    y = .95
    stations = (4., 10., 16., 25.)
    for i, x in enumerate(stations, 1):
        board, drop, fit = f"DB-{i:02}", f"CT-Drop-{i}", f"CT-Fit-{i}"
        product(board, "IfcElectricDistributionBoard", "DISTRIBUTIONBOARD",
                [(x-.55, .65, 0., 1.10, .60, 2.), (x-.52, 1.25, .08, 1.04, .025, 1.86),
                 (x+.38, 1.275, .9, .045, .045, .25)], (.42, .47, .61), cable)
        support("Floor", board)
        h = z-2.
        product(drop, "IfcCableCarrierSegment", "CABLETRAYSEGMENT",
                [(x-.2, y-.25, 2., .40, .015, h), (x-.2, y-.235, 2., .015, .485, h),
                 (x+.185, y-.235, 2., .015, .485, h)], metal, cable)
        product(fit, "IfcCableCarrierFitting", "BEND" if i in (1, 4) else "TEE",
                [(x-.2, side, z, .40, .015, .30) for side in (y-.25, y+.235)]
                + ([(x+(-.2 if i == 1 else .185), y-.235, z, .015, .47, .30)] if i in (1, 4) else []),
                trim, cable)
        join(board, drop, (x, y, 2.), Z, cable)
        join(drop, fit, (x, y, z), Z, cable)
        if i > 1:
            run = f"CT-Run-{i-1}"
            start = stations[i-2]+.2
            product(run, "IfcCableCarrierSegment", "CABLETRAYSEGMENT", channel(start, x-.2, y, False), metal, cable)
            join(f"CT-Fit-{i-1}", run, (start, y, z+.15), X, cable)
            join(run, fit, (x-.2, y, z+.15), X, cable)

    for i, x in enumerate((6.24, 12.08, 17.92, 23.76), 2):
        for prefix, y, load in (("AH", 2., f"AH-Duct-{i-1}"), ("CT", .95, f"CT-Run-{min(i-1, 3)}")):
            bar = f"{prefix}-Bar-{i}"
            product(bar, "IfcDiscreteAccessory", "BRACKET", [(x-.05, y-.33, z-.08, .1, .66, .08)], steel)
            support(bar, load)
            for sign in (-1, 1):
                rod = f"{prefix}-Rod-{i}-{sign:+}"
                product(rod, "IfcMember", "MEMBER", [(x-.02, y+sign*.30-.02, z, .04, .04, 8.05-z)], steel)
                support(f"Girder-{i:02}", rod)
                support(rod, bar)
    for kind, members in groups.items():
        group = root.create_entity(model, ifc_class="IfcDistributionSystem", name=kind, predefined_type=kind)
        group.GlobalId = guid(kind)
        system.assign_system(model, products=members, system=group)
    return boxes, links, supports


def verify_services(model, bounds, services):
    """Compare reopened service links, bearing contacts and product envelopes."""
    boxes, links, supports = services
    expected = defaultdict(set)
    for a, b, kind in links:
        expected[kind].update((a, b))
    for kind, members in expected.items():
        group = model.by_guid(guid(kind))
        if {o.Name for rel in group.IsGroupedBy for o in rel.RelatedObjects} != members:
            raise ValueError(f"Incorrect membership for {kind}")
    found, used = set(), set()
    for rel in model.by_type("IfcRelConnectsPorts"):
        a, b = rel.RelatingPort, rel.RelatedPort
        if a.PredefinedType == b.PredefinedType == "PIPE":
            continue
        first, second = (p.Nests[0].RelatingObject.Name for p in (a, b))
        if a in used or b in used or a.SystemType != b.SystemType or a.PredefinedType != b.PredefinedType:
            raise ValueError("Invalid service interface")
        used.update((a, b))
        found.add((first, second, a.SystemType))
        u, v = (get_local_placement(p.ObjectPlacement) for p in (a, b))
        if not (np.allclose(u[:3, 3], v[:3, 3], atol=1e-7, rtol=0)
                and np.allclose(u[:3, 2], -v[:3, 2], atol=1e-7, rtol=0)):
            raise ValueError("Misaligned service ports")
        for name in (first, second):
            low, high = bounds[name]
            if np.any(u[:3, 3] < low-1e-6) or np.any(u[:3, 3] > high+1e-6):
                raise ValueError("Port outside product bounds")
    if found != links or len(used) != 2*len(links) or used != {
            p for p in model.by_type("IfcDistributionPort") if p.PredefinedType != "PIPE"}:
        raise ValueError("Incomplete service connections")
    actual = {(r.RelatingElement.Name, r.RelatedElement.Name)
              for r in model.by_type("IfcRelConnectsElements") if r.Name == "Service support"}
    if actual != supports:
        raise ValueError("Missing service support")
    for a, b in combinations(bounds, 2):
        if a not in boxes and b not in boxes:
            continue
        low, high = bounds[a]
        start, end = bounds[b]
        overlap = np.minimum(high, end)-np.maximum(low, start)
        if min(overlap) > .001:
            raise ValueError(f"Service clash: {a}, {b}")
        if (a, b) in supports or (b, a) in supports:
            if abs(overlap[2]) > .001 or min(overlap[:2]) <= 0:
                raise ValueError(f"Unsupported service: {a}, {b}")
