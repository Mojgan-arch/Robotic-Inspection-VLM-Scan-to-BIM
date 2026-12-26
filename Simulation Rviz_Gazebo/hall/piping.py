"""Parametric suction manifold for the synthetic reference hall (metres)."""
from collections import defaultdict
from uuid import NAMESPACE_URL, uuid5

import ifcopenshell as ifc
from ifcopenshell.api import geometry, root, spatial, style, system
from ifcopenshell.util.placement import get_local_placement
import numpy as np

X, Y, Z = np.eye(3)


def guid(key):
    return ifc.guid.compress(uuid5(NAMESPACE_URL, "scan-bim/factory-01/"+key).hex)


def add_piping(model, machines, diameter=0.30, header_y=11.4, rack_level=None):
    """Build the common header and connect every branch by coincident port pairs."""
    pumps = [m for m in machines if m.kind == "IfcPump"]
    tanks = [m for m in machines if m.kind == "IfcTank"]
    s = pumps[0].parameters["Scale"]
    z = .8*s
    r = diameter/2
    bend = .30
    if not (.8 <= s <= 1.2 and .24*s < diameter <= .36 and 10.6 <= header_y <= 12):
        raise ValueError("Check pump scale, header diameter and Y position")
    body = next(c for c in model.by_type("IfcGeometricRepresentationSubContext") if c.ContextIdentifier == "Body")
    storey, = model.by_type("IfcBuildingStorey")
    owners = {m.name: model.by_guid(guid(m.name)) for m in machines}
    ends = defaultdict(list)
    finishes = {}

    def cylinder(a, b, radius, end_radius=None):
        axis = b-a
        depth = float(np.linalg.norm(axis))
        if depth <= 1e-6:
            raise ValueError("Degenerate sweep")
        direction = model.createIfcDirection((axis/depth).tolist())
        ref = X if axis[0] == 0 else Y
        frame = model.createIfcAxis2Placement3D(model.createIfcCartesianPoint(a.tolist()),
                                               direction, model.createIfcDirection(ref.tolist()))
        profile = model.createIfcCircleProfileDef("AREA", None, None, radius)
        args = (profile, frame, model.createIfcDirection(Z.tolist()), depth)
        if end_radius is None:
            return model.createIfcExtrudedAreaSolid(*args)
        end = model.createIfcCircleProfileDef("AREA", None, None, end_radius)
        return model.createIfcExtrudedAreaSolidTapered(*args, end)

    def port(name, point, normal, flow="SOURCEANDSINK"):
        ends[tuple(np.round(point, 8))].append((name, point, normal, flow))

    def part(name, kind, subtype, items, ports, representation="SweptSolid"):
        obj = root.create_entity(model, ifc_class=kind, predefined_type=subtype, name=name)
        obj.Tag = name
        obj.GlobalId = guid(name)
        owners[name] = obj
        spatial.assign_container(model, products=[obj], relating_structure=storey)
        geometry.edit_object_placement(model, product=obj, matrix=np.eye(4))
        rep = model.createIfcShapeRepresentation(body, "Body", representation, items)
        geometry.assign_representation(model, product=obj, representation=rep)
        if kind not in finishes:
            rgb = {"IfcPipeSegment": (.20, .43, .69), "IfcPipeFitting": (.31, .49, .57),
                   "IfcValve": (.80, .14, .09)}[kind]
            finishes[kind] = style.add_style(model, name=kind)
            style.add_surface_style(model, style=finishes[kind], ifc_class="IfcSurfaceStyleShading",
                                    attributes={"SurfaceColour": dict(zip(("Red", "Green", "Blue"), rgb))})
        style.assign_representation_styles(model, shape_representation=rep, styles=[finishes[kind]])
        for i, (point, normal) in enumerate(ports):
            flow = "SOURCEANDSINK"
            if name.startswith("D-"):
                flow = "SOURCE" if i and i == len(ports)-1 else "SINK"
            port(name, point, normal, flow)

    def line(name, a, b, axis, radius, subtype="RIGIDSEGMENT"):
        if (b-a) @ axis <= 1e-6:
            raise ValueError("Insufficient run for "+name)
        kind = "IfcPipeSegment"
        items = [cylinder(a, b, radius)]
        rep = "SweptSolid"
        if subtype == "ISOLATING":
            kind = "IfcValve"
            mid = (a+b)/2
            stem = X if axis[2] else Z
            items = [cylinder(a, b, radius+.055), cylinder(mid, mid+.42*stem, .035),
                     cylinder(mid+.42*stem, mid+.46*stem, .16)]
        elif subtype == "CHECK":
            kind = "IfcValve"
            items = [cylinder(a, b, radius+.045), cylinder(a+.04*axis, a+.09*axis, radius+.08)]
        elif subtype == "CONNECTOR":
            kind = "IfcPipeFitting"
        elif subtype == "TRANSITION":
            kind = "IfcPipeFitting"
            items = [cylinder(a, b, radius, .12*s)]
            rep = "AdvancedSweptSolid"
        part(name, kind, subtype, items, [(a, -axis), (b, axis)], rep)

    def elbow(name, corner, u, v, radius=r):
        a, b = corner+bend*u, corner+bend*v
        mid = corner+bend*(1-1/np.sqrt(2))*(u+v)
        points = model.createIfcCartesianPointList3D([p.tolist() for p in (a, mid, b)])
        arc = model.createIfcIndexedPolyCurve(points, [model.createIfcArcIndex((1, 2, 3))], False)
        sweep = model.createIfcSweptDiskSolid(arc, radius, None, None, None)
        part(name, "IfcPipeFitting", "BEND", [sweep], [(a, u), (b, v)], "AdvancedSweptSolid")

    stations = []
    for m in tanks:
        x, y, _ = m.origin
        outlet = np.array([x, y-m.parameters["BodyRadius_m"], z])
        if z+r >= m.parameters["BodyHeight_m"]:
            raise ValueError("Tank outlet above body")
        node = np.array([x, header_y, z])
        stations.append((x, node, Y, m.name))
        port(m.name, outlet, -Y, "SOURCE")
        a, b, c = (outlet-d*Y for d in (.08, .35, .85))
        line(m.name+"-Flange", outlet, a, -Y, r+.055, "CONNECTOR")
        line(m.name+"-Stub", a, b, -Y, r)
        line(m.name+"-Valve", b, c, -Y, r, "ISOLATING")
        line(m.name+"-Feed", c, node+bend*Y, -Y, r)

    for m in pumps:
        inlet = np.array(m.origin) - 1.30*s*X + z*Z
        turn = inlet-1.10*X
        node = np.array([turn[0], header_y, z])
        stations.append((turn[0], node, -Y, m.name))
        port(m.name, inlet, -X, "SINK")
        a, b = node-.8*Y, node-1.3*Y
        line(m.name+"-Branch", node-bend*Y, a, -Y, r)
        line(m.name+"-Valve", a, b, -Y, r, "ISOLATING")
        line(m.name+"-Run", b, turn+bend*Y, -Y, r)
        elbow(m.name+"-Elbow", turn, Y, X)
        a, b = inlet-.48*X, inlet-.08*X
        line(m.name+"-Tail", turn+bend*X, a, X, r)
        line(m.name+"-Reducer", a, b, X, r, "TRANSITION")
        line(m.name+"-Flange", b, inlet, X, .19*s, "CONNECTOR")

    previous = None
    for i, (_, node, side, tag) in enumerate(sorted(stations, key=lambda row: row[0])):
        left, right, branch = node-bend*X, node+bend*X, node+bend*side
        if i:
            line("Header-"+str(i), previous, left, X, r)
        if i in (0, len(stations)-1):
            elbow(tag+"-End", node, X if i == 0 else -X, side)
        else:
            part(tag+"-Tee", "IfcPipeFitting", "JUNCTION",
                 [cylinder(left, right, r), cylinder(node, branch, r)],
                 [(left, -X), (right, X), (branch, side)])
        previous = right

    network = root.create_entity(model, ifc_class="IfcDistributionSystem", name="Suction header",
                                 predefined_type="WATERSUPPLY")
    network.GlobalId = guid("Suction header")
    system.assign_system(model, products=list(owners.values()), system=network)
    if rack_level is not None:
        from .discharge import route, attach_supports
        route(pumps, rack_level, port, part, cylinder, line, elbow)
        attach_supports(model, guid)
        discharge = root.create_entity(model, ifc_class="IfcDistributionSystem",
                                       name="Discharge header", predefined_type="WATERSUPPLY")
        discharge.GlobalId = guid("Discharge header")
        members = [o for k, o in owners.items() if k.startswith("D-") or o.is_a("IfcPump")]
        system.assign_system(model, products=members, system=discharge)
    for pair in ends.values():
        if len(pair) != 2 or not np.array_equal(pair[0][2], -pair[1][2]):
            raise ValueError(f"Unmatched ends: {pair}")
        ports = []
        for name, point, normal, flow in pair:
            obj = owners[name]
            p = system.add_port(model, element=obj)
            axis = int(np.argmax(np.abs(normal)))
            p.Name = name + ("-Pos" if normal[axis] > 0 else "-Neg") + "XYZ"[axis]
            p.GlobalId = guid(p.Name)
            p.PredefinedType, p.SystemType, p.FlowDirection = "PIPE", "WATERSUPPLY", flow
            matrix = np.eye(4)
            ref = X if normal[2] else Z
            matrix[:3, :3] = np.column_stack((ref, np.cross(normal, ref), normal))
            matrix[:3, 3] = point
            geometry.edit_object_placement(model, product=p, matrix=matrix)
            ports.append(p)
        if ports[0].FlowDirection == "SINK":
            ports.reverse()
        model.createIfcRelConnectsPorts(guid(ports[0].Name+"/"+ports[1].Name), None, None, None, *ports, None)
    return set(owners) - {m.name for m in machines}


def verify_network(model, names, bounds):
    """Check reopened ownership, port alignment, continuity and product clearances."""
    from itertools import combinations
    systems = {s.Name: {o.Name for rel in s.IsGroupedBy for o in rel.RelatedObjects}
               for s in model.by_type("IfcDistributionSystem") if s.PredefinedType == "WATERSUPPLY"}
    members = set.union(*systems.values())
    discharge = {n for n in names if n.startswith("D-")}
    if discharge and systems.get("Discharge header") != discharge | {p.Name for p in model.by_type("IfcPump")}:
        raise ValueError("Unexpected discharge system members")
    equipment = {o.Name for k in ("IfcPump", "IfcTank") for o in model.by_type(k)}
    if members != names | equipment or systems["Suction header"] != members-discharge:
        raise ValueError("Unexpected system members")
    graph = defaultdict(set)
    outgoing = defaultdict(list)
    used = set()
    for rel in model.by_type("IfcRelConnectsPorts"):
        a, b = rel.RelatingPort, rel.RelatedPort
        if a.PredefinedType != "PIPE" and b.PredefinedType != "PIPE":
            continue
        if a == b or a in used or b in used:
            raise ValueError("Reused port")
        used.update((a, b))
        first, second = (p.Nests[0].RelatingObject.Name for p in (a, b))
        if first in discharge or second in discharge:
            if (a.FlowDirection, b.FlowDirection) != ("SOURCE", "SINK"):
                raise ValueError("Discharge flow mismatch")
            outgoing[first].append(second)
        if a.FlowDirection == "SINK" or b.FlowDirection == "SOURCE":
            raise ValueError("Reversed equipment endpoint")
        if first == second or second in graph[first]:
            raise ValueError("Duplicate or self connection")
        graph[first].add(second)
        graph[second].add(first)
        u, v = (get_local_placement(p.ObjectPlacement) for p in (a, b))
        if not (np.allclose(u[:3, 3], v[:3, 3], atol=1e-7, rtol=0)
                and np.allclose(u[:3, 2], -v[:3, 2], atol=1e-7, rtol=0)):
            raise ValueError(f"Misaligned ports: {first}, {second}")
    if used != {p for p in model.by_type("IfcDistributionPort") if p.PredefinedType == "PIPE"}:
        raise ValueError("Open port")
    for name in members:
        obj = model.by_guid(guid(name))
        count = 1 if name in equipment else 3 if obj.PredefinedType == "JUNCTION" else 2
        if discharge and obj.is_a("IfcPump"):
            count = 2
        if name == "D-Cap":
            count = 1
        if len(graph[name]) != count:
            raise ValueError(f"Unexpected degree: {name}")
    if discharge:
        from .discharge import check_supports
        check_supports(model, bounds)
        for pump in model.by_type("IfcPump"):
            current, seen = pump.Name, set()
            while current != "D-Cap":
                if current in seen or len(outgoing[current]) != 1:
                    raise ValueError("Invalid discharge path")
                seen.add(current)
                current = outgoing[current][0]
            if not {f"D-{pump.Name}-Check", f"D-{pump.Name}-Valve"} <= seen:
                raise ValueError("Missing valve")
    reached, stack = set(), ["TK-01"]
    while stack:
        name = stack.pop()
        if name not in reached:
            reached.add(name)
            stack.extend(graph[name] - reached)
    if reached != members:
        raise ValueError("Disconnected suction network")
    for a, b in combinations(bounds, 2):
        if a not in names and b not in names and not (a.startswith("Rack-") or b.startswith("Rack-")):
            continue
        low, high = bounds[a]
        other_low, other_high = bounds[b]
        overlap = np.minimum(high, other_high) - np.maximum(low, other_low)
        if np.all(overlap > .001):
            raise ValueError(f"Bounding box clash: {a}, {b}, {overlap}")
        if b in graph[a] and min(overlap) < -.001:
            raise ValueError(f"Geometry gap: {a}, {b}")
