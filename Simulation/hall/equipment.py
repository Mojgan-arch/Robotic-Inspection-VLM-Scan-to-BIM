"""Synthetic equipment for the offline IFC4 reference hall. All distances in metres."""
from dataclasses import dataclass
from math import isfinite

from ifcopenshell.api import geometry, pset, root, spatial, style
import ifcopenshell as ifc
import numpy as np


@dataclass(frozen=True)
class Machine:
    name: str
    kind: str
    origin: tuple
    size: tuple
    parameters: dict


def equipment(radius=1.6, height=5.0, scale=1.0):
    """Return three vertical storage vessels and four horizontal pump sets."""
    if not all(isfinite(v) and v > 0 for v in (radius, height, scale)):
        raise ValueError("Positive finite equipment dimensions required")
    tanks = [Machine(f"TK-{i:02}", "IfcTank", (x, 15., 0.), (2*radius, 2*radius, 1.04*height),
                     {"BodyRadius_m": radius, "BodyHeight_m": height})
             for i, x in enumerate((6., 15., 24.), 1)]
    pumps = [Machine(f"P-{i:02}", "IfcPump", (x, 8., 0.), (2.6*scale, 1.*scale, 1.4*scale),
                     {"Scale": scale})
             for i, x in enumerate((4.5, 11.5, 18.5, 25.5), 1)]
    return tanks + pumps


def layout(boxes, machines):
    """Extend validation bounds and reject penetrations or unsupported equipment."""
    result = boxes.copy()
    _, floor, extent = boxes["Floor"]
    for m in machines:
        size = np.array(m.size)
        low = np.array(m.origin) - size * [0.5, 0.5, 0.]
        high = low + size
        if (m.name in result or not np.isfinite([low, high]).all() or min(size) <= 0
                or low[2] != floor[2]+extent[2] or np.any(low[:2] < floor[:2])
                or np.any(high[:2] > np.add(floor, extent)[:2])):
            raise ValueError(f"Invalid floor placement: {m.name}")
        for name, (_, p, d) in result.items():
            if np.all(np.minimum(high, np.add(p, d)) - np.maximum(low, p) > 1e-8):
                raise ValueError(f"Clash: {name} and {m.name}")
        result[m.name] = (m.kind, low, size)
    return result


def solids(model, machine):
    """Create local swept profiles. The pump shaft runs along positive X."""
    def solid(position, depth, width, breadth=None, horizontal=False):
        if breadth is None:
            profile = model.createIfcCircleProfileDef("AREA", None, None, width/2)
        else:
            profile = model.createIfcRectangleProfileDef("AREA", None, None, width, breadth)
        axis = model.createIfcDirection((1., 0., 0.) if horizontal else (0., 0., 1.))
        ref = model.createIfcDirection((0., 1., 0.) if horizontal else (1., 0., 0.))
        frame = model.createIfcAxis2Placement3D(model.createIfcCartesianPoint(position), axis, ref)
        return model.createIfcExtrudedAreaSolid(profile, frame, model.createIfcDirection((0., 0., 1.)), depth)

    if machine.kind == "IfcTank":
        r, h = machine.parameters["BodyRadius_m"], machine.parameters["BodyHeight_m"]
        return [solid((0., 0., 0.), float(h), 2.*r),
                solid((0., 0., float(h)), .04*h, .45*r)]
    s = machine.parameters["Scale"]
    return [
        solid((0., 0., 0.), .16*s, 2.6*s, 1.*s),                # base
        solid((.46*s, 0., .16*s), .26*s, .90*s, .50*s),       # motor seat
        solid((.46*s, 0., .42*s), .10*s, .90*s, .36*s),       # foot
        solid((-.06*s, 0., .80*s), 1.12*s, .60*s, horizontal=True),
        solid((-.38*s, 0., .80*s), .32*s, .18*s, horizontal=True),
        solid((-.88*s, 0., .80*s), .50*s, .88*s, horizontal=True),
        solid((-.63*s, 0., .16*s), .22*s, .42*s, .40*s),      # casing seat
        solid((-1.22*s, 0., .80*s), .34*s, .24*s, horizontal=True),
        solid((-1.30*s, 0., .80*s), .08*s, .38*s, horizontal=True),
        solid((-.63*s, 0., 1.22*s), .12*s, .20*s),            # discharge
        solid((-.63*s, 0., 1.34*s), .06*s, .34*s),
    ]


def add_equipment(model, machines):
    """Attach independent named products to the storey and return the model."""
    from uuid import uuid5, NAMESPACE_URL
    body = next(c for c in model.by_type("IfcGeometricRepresentationSubContext") if c.ContextIdentifier == "Body")
    storey, = model.by_type("IfcBuildingStorey")
    for m in machines:
        tank = m.kind == "IfcTank"
        obj = root.create_entity(model, ifc_class=m.kind, name=m.name,
                                 predefined_type="STORAGE" if tank else "ENDSUCTION")
        obj.GlobalId = ifc.guid.compress(uuid5(NAMESPACE_URL, "scan-bim/factory-01/"+m.name).hex)
        obj.Tag = m.name
        spatial.assign_container(model, products=[obj], relating_structure=storey)
        rep = model.createIfcShapeRepresentation(body, "Body", "SweptSolid", solids(model, m))
        geometry.assign_representation(model, product=obj, representation=rep)
        finish = style.add_style(model, name=m.name)
        rgb = (.12, .53, .52) if tank else (.94, .37, .08)
        style.add_surface_style(model, style=finish, ifc_class="IfcSurfaceStyleShading",
                                attributes={"SurfaceColour": dict(zip(("Red", "Green", "Blue"), rgb))})
        style.assign_representation_styles(model, shape_representation=rep, styles=[finish])
        matrix = np.eye(4)
        matrix[:3, 3] = m.origin
        geometry.edit_object_placement(model, product=obj, matrix=matrix)
        props = pset.add_pset(model, product=obj, name="ReferenceGeometry")
        pset.edit_pset(model, pset=props, properties=dict(m.parameters))
    return model
