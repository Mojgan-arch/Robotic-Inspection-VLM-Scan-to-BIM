"""Reference discharge layout in metres. Final downstream destination is unknown."""
import numpy as np

X, Y, Z = np.eye(3)
RACK_X = (5.5, 9., 12.5, 16., 19.5, 23., 26.5)


def rack_boxes(level):
    """Return post, crosshead, longitudinal beam and bearing envelopes."""
    if not 3.8 <= level <= 6.5:
        raise ValueError("Rack centreline elevation outside fixture range")
    boxes = {}
    top = level-.15
    for i, x in enumerate(RACK_X, 1):
        prefix = f"Rack-{i:02}"
        for side, y in (("S", 3.), ("N", 5.)):
            boxes[prefix+"-"+side] = ("IfcColumn", (x-.10, y-.10, 0.), (.20, .20, top-.40))
            if i < len(RACK_X):
                boxes[prefix+"-Rail-"+side] = (
                    "IfcBeam", (x+.12, y-.08, top-.40), (RACK_X[i]-x-.24, .16, .22))
        boxes[prefix+"-Cross"] = ("IfcBeam", (x-.12, 2.85, top-.40), (.24, 2.30, .25))
        boxes[prefix+"-Shoe"] = ("IfcBuildingElementProxy", (x-.20, 3.8, top-.15), (.4, .4, .15))
    return boxes


def route(pumps, level, port, part, cylinder, line, elbow):
    """Send each discharge up, south and east to a capped common header."""
    previous = None
    for i, pump in enumerate(pumps, 1):
        s = pump.parameters["Scale"]
        r = .10*s
        prefix = "D-"+pump.name
        outlet = np.array(pump.origin) - .63*s*X + 1.4*s*Z
        port(pump.name, outlet, Z, "SOURCE")
        a = outlet+.08*Z
        line(prefix+"-Flange", outlet, a, Z, .17*s, "CONNECTOR")
        for name, length, kind in (("Stub", .20, "RIGIDSEGMENT"), ("Check", .36, "CHECK"),
                                   ("Spacer", .18, "RIGIDSEGMENT"), ("Valve", .50, "ISOLATING")):
            b = a + length*Z
            line(prefix+"-"+name, a, b, Z, r, kind)
            a = b
        corner = np.array([outlet[0], outlet[1], level])
        line(prefix+"-Riser", a, corner-.30*Z, Z, r)
        elbow(prefix+"-Bend", corner, -Z, -Y, r)
        node = np.array([outlet[0], 4., level])
        a, b = corner-.30*Y, node+1.30*Y
        line(prefix+"-Run", a, b, -Y, r)
        c = b-.40*Y
        part(prefix+"-Expander", "IfcPipeFitting", "TRANSITION",
             [cylinder(b, c, r, .15)], [(b, Y), (c, -Y)], "AdvancedSweptSolid")
        branch, left, right = node+.30*Y, node-.30*X, node+.30*X
        line(prefix+"-Approach", c, branch, -Y, .15)
        if previous is None:
            elbow(prefix+"-Turn", node, Y, X, .15)
        else:
            line(f"D-Header-{i-1}", previous, left, X, .15)
            part(prefix+"-Tee", "IfcPipeFitting", "JUNCTION",
                 [cylinder(left, right, .15), cylinder(node, branch, .15)],
                 [(left, -X), (branch, Y), (right, X)])
        previous = right
    end = np.array([27.5, 4., level])
    line("D-Header-4", previous, end, X, .15)
    part("D-Cap", "IfcPipeFitting", "OBSTRUCTION",
         [cylinder(end, end+.08*X, .19)], [(end, -X)])


def attach_supports(model, guid):
    """Record the bearing chain separately from the fluid ports."""
    for i in range(1, len(RACK_X)+1):
        prefix = f"Rack-{i:02}"
        for support, load in (("-S", prefix+"-Cross"), ("-N", prefix+"-Cross"),
                              ("-Cross", prefix+"-Shoe"), ("-Shoe", f"D-Header-{(i+1)//2}")):
            name = prefix+support
            model.createIfcRelConnectsElements(guid(name+"/"+load), None, "Supports", None,
                                               None, model.by_guid(guid(name)), model.by_guid(guid(load)))


def check_supports(model, bounds):
    """Check that the 28 declared bearing interfaces touch in world coordinates."""
    pairs = {(rel.RelatingElement.Name, rel.RelatedElement.Name)
             for rel in model.by_type("IfcRelConnectsElements") if rel.Name == "Supports"}
    if len(pairs) != 4*len(RACK_X):
        raise ValueError("Incomplete rack supports")
    for lower, upper in pairs:
        a, b = bounds[lower]
        c, d = bounds[upper]
        if abs(b[2]-c[2]) > .001 or np.any(np.minimum(b,d)[:2] <= np.maximum(a,c)[:2]):
            raise ValueError(f"Unsupported bearing: {lower}, {upper}")
