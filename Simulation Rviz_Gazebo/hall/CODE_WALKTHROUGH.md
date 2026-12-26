# Reference generation walkthrough

The package initializer has no runtime side effects. In reference.py the following steps construct and inspect a synthetic model.

1. `envelope(length, width, height, thickness)` rejects invalid dimensions and returns a dictionary keyed by name. Values hold the IFC class, minimum corner and size.
2. `build(boxes)` returns an in-memory IFC4 file. Its helper `entity(kind, name)` assigns repeatable product IDs. The project owns a site, building and storey. The external extrusion helper builds each rectangular solid, including the slab. The product class comes from the box definition.
3. The translation described in the [geometry notes](MATH_EXPLANATION.md) is assigned directly.

```python
matrix = np.eye(4)
matrix[:3, 3] = origin
geometry.edit_object_placement(model, product=product, matrix=matrix)
```

4. `verify(path, boxes)` reads back the model, invokes external EXPRESS and geometry engines, checks containment and compares the vertex bounds. It returns names mapped to IFC IDs or raises an exception.
5. `main()` reads a CLI destination, writes exclusively and prints the result. It returns None.
6. ReferenceTests uses temporary files. Its round trip checks IDs across builds and rejects a 10 m expectation for 9 m walls. The second test rejects zero, degenerate and nonfinite widths.

## Framed hall execution

The CLI keeps the original shell available. With `--framed` it selects the new layout.

```python
boxes = framed_hall() if args.framed else envelope()
```

In `src/scan_bim/reference.py`, `framed_hall(length, width, height, thickness)` takes metres and returns the original dictionary extended with named structural boxes. It rejects insufficient room before placing six frames. Each iteration creates two posts and a girder. Only the first five iterations add joists to the next frame.

```python
x = t + i*pitch
y = t + j*span/(rows+1) - 0.08
```

The first expression locates the west face of a frame. The second centres a 160 mm joist on its row. In `build`, the custom classification assigns BEAM or JOIST and FLAT_ROOF. IfcOpenShell extrudes the rectangular profiles and assigns shared presentation styles. Colours are visual aids only. `verify(path, boxes)` returns IDs after checking serialized geometry. Test methods take no external arguments and raise on failed assertions. Contact tests operate on design boxes, while the IFC test reopens the serialized solids.

## Equipment in hall_v03

The CLI accepts `--equipment` to select the framed hall and adds the equipment before serialization. The legacy shell and frame commands still work. The separate module `src/scan_bim/equipment.py` has no runtime perception inputs.

1. `equipment(radius, height, scale)` returns a list of seven frozen Machine records. Each record carries a stable name, IFC class, floor centre, bounding size and generator parameters. The two distances are metres. Scale is dimensionless.
2. `layout(boxes, machines)` returns a copy extended with expected bounds. It rejects duplicate names, unsupported placements and positive penetrations. The horizontal offset converts a centre to a minimum corner while keeping the base elevation.

```python
low = np.array(m.origin) - size * [0.5, 0.5, 0.]
high = low + size
```

3. `solids(model, machine)` returns two tank solids or eleven pump solids. The nested `solid(position, depth, width, breadth=None, horizontal=False)` selects a circle by diameter or a rectangle by two dimensions. Its local extrusion direction becomes world X for the motor, coupling, casing and inlet. The remaining solids are vertical.
4. `add_equipment(model, machines)` modifies and returns the IFC model. It uses deterministic UUIDs, storey containment, swept profiles, display colours and the ReferenceGeometry property set. To change the model regenerate it from parameters. Editing metadata alone does not resize solids.
5. The CLI writes exclusively to a new file. `verify` compares tessellated world bounds with design bounds using 1 mm for equipment and 1 micrometre for structural boxes. The larger tolerance accommodates curved profiles.
6. The two new unittest methods take only self and report failures by assertion. They compare IFC entities after two builds, and exercise invalid dimensions and clashes.

## Phase 1.4 — suction network

In `src/scan_bim/reference.py`, main enables the framed hall and equipment for `--piping`. It passes the in-memory IFC and machine records to `src/scan_bim/piping.py`. The latter contains the following custom logic.

1. `guid(key)` returns a repeatable compressed UUID. `add_piping(model, machines, diameter, header_y)` modifies the reference file and returns new product names. It assumes the existing three-tank, four-pump layout with uniform scale and SI units.
2. The pump inlet is located on the negative X face. The last bend lies 1.10 m farther west. The first line below includes the pump's scaled elevation.

```python
inlet = np.array(m.origin) - 1.30*s*X + z*Z
turn = inlet-1.10*X
node = np.array([turn[0], header_y, z])
```

3. `cylinder(a, b, radius, end_radius)` returns a swept solid along a coordinate axis. A second radius creates a tapered solid. `line(name, a, b, axis, radius, subtype)` rejects reversed runs and picks straight, valve, reducer or flange geometry. `elbow(name, corner, u, v)` sweeps a disk along a three-point circular arc.
4. `part(name, kind, subtype, items, ports, representation)` assigns IFC class, storey and style. `port(name, point, normal, flow)` groups endpoints by position rounded to eight decimals. These helpers modify the model or endpoint registry and return None. Products use hall coordinates. Equipment ports use the same world frame via the external placement API.
5. The station loop sorts branches by X. End stations turn through bends. Internal stations use three-port tees. Matching outward normals must be opposite. IfcOpenShell nests each port under its product. A single IfcRelConnectsPorts records each physical interface. Intermediate ports are bidirectional. Tank and pump endpoints carry SOURCE and SINK.
6. After reopening, `verify(path, boxes, piping)` returns element IDs. `verify_network(model, names, bounds)` checks port use, alignment, node degrees, reachability and tessellated bounding boxes. It returns None on success and raises for invalid topology. The tests deliberately move a port by 10 mm and delete a link to demonstrate detection.

## Phase 1.5 — discharge and access

1. `reference.main` parses `--discharge` and `--rack-level`, enables piping and merges the dictionary from `discharge.rack_boxes(level)` into the hall before building it. The elevation is in metres. Out-of-range levels raise ValueError.
2. `piping.add_piping` calls `discharge.route(pumps, level, port, part, cylinder, line, elbow)`. These callbacks reuse the existing swept geometry. For each pump the flange centre follows the scale of its top outlet.

```python
outlet = np.array(pump.origin) - .63*s*X + 1.4*s*Z
port(pump.name, outlet, Z, "SOURCE")
```

3. The route adds a check valve and then an isolation valve on each vertical run. The first run turns east. Later runs merge through tees with two sinks and one source. The terminal cap has one sink. The helper modifies the model via callbacks and returns None.
4. `attach_supports(model, guid)` creates physical bearing relationships. `check_supports(model, bounds)` checks their count, paired elevations and plan overlap. Both return None. The network verifier follows directed links from each pump, rejects cycles and checks for its two valve names before reaching the cap.
5. In `access.py`, `read_bounds(path)` returns world-space bounds keyed by product name. `clearance(bounds, points, radius, height)` computes the distance from each orthogonal segment to every retained XY box. The two components below are zero on overlapping axes.

```python
gap = np.maximum(0., np.maximum(low[:2]-hi, lo-high[:2]))
best = min(best, (float(np.linalg.norm(gap)-radius), name))
```

6. `audit(bounds)` returns (margin, obstacle) by robot and route or raises if blocked. `plan(bounds, path)` writes a new SVG with north up and returns None. The access module is an offline evaluation tool. Never import its reference routes into robot navigation.
7. The regression test builds a 5 m variant, reverses a pump port, introduces a 20 mm bearing gap and exercises a blocked crossing. Each negative control must be detected.

## Phase 1.6 — ventilation and containment

1. In reference.py, main enables the complete hall when passed `--services`. The call below supplies the bottom elevation in metres and receives three collections of expected products, port links and bearing links.

```python
services = add_services(model, args.service_level)
```

2. In services.py, `add_services(model, level)` checks the range and defines five local helpers. `product(name, kind, subtype, parts, color, group)` accepts boxes as minimum corners and positive extents. It uses IfcOpenShell profiles and extrusions to build one selectable product, assigns a deterministic ID and records the union bounds. `channel(x, end, y, closed)` returns a bottom plate and sides between the two X stations. Only a duct receives the fourth plate.

```python
if closed:
    parts.append((x, y-.25, z+.30-t, length, .50, t))
```

3. `join(a, b, point, normal, service)` nests a port on each owner. For opposite outward axes it builds right-handed frames at the same point. Both use bidirectional connections. `support(a, b)` creates a separate physical relationship from supporting element to supported element. These helpers and product modify the model in place and return None.
4. The air loop joins four duct sections with sleeves and adds terminal grilles. The cable loop connects boards to drops, bends or tees, and horizontal runs. The support loop attaches two rods to each crossbar and the existing girders. The electrical graph describes cable carrier interfaces only.
5. On reload, `verify_services(model, bounds, services)` raises on mismatched membership, broken links, reused ports, misalignment, missing supports, unsupported contacts or intersecting boxes. Success returns None. The pipe verifier restricts its port checks to PIPE so that each network is checked by its own verifier.
6. In access.py, `routes_for(bounds)` returns the four legacy routes plus a board route when DB-01 exists. The projection shows the closed cabinet bounds in purple. The tests raise the service line to 6.4 m, inject a cabinet obstruction and delete a carrier link. They also reject invalid heights.

## Phase 1.7 — from hall_v06 to the final offline model

1. In terrain.py, `finalize(source, destination, rise, run)` reads the existing IFC4 fixture, calls `add_terrain(model, rise, run)` and returns the verified product count. The latter returns a name-to-class dictionary. It rejects invalid experimental dimensions. A temporary serialization passes schema, identity, geometry and route checks before exclusive creation of the output file.
2. `prism(x, width, yz)` closes the YZ outline and sweeps it along world X. `box(x, y, z, dx, dy, dz)` supplies a rectangular outline. Both return IFC solids. The following code maps local profile X to hall Y and local extrusion Z to hall X.

```python
frame = model.createIfcAxis2Placement3D(model.createIfcCartesianPoint((float(x), 0., 0.)),
                                       model.createIfcDirection((1., 0., 0.)),
                                       model.createIfcDirection((0., 1., 0.)))
```

3. `flight(x, width, y, sign, bottom, count, step, tread)` builds one stair solid, changing the sign of the horizontal increment for the return flight. The adjacent landing supplies the final riser. `rail(name, x, y, dx, dy, base, end, steps)` locates two rail bands and posts along the edge. Step indices set upright bases. `item(name, kind, subtype, solids, finish)` assigns IFC tags, material, appearance and containment. Both helpers modify the model in place.
4. `verify_terrain(model, expected, bounds)` checks profile validity and intersections. It rejects new-to-old box overlaps. For two new products it compares individual extrusion intervals and polygon intersections through Shapely. This refinement avoids falsely rejecting the post in the gap between flights. Success returns None.
5. In access.py, `routes_for(bounds)` also selects the four approach spurs. `terrain_margins(bounds)` returns Go2 width allowances. `flight_path()` returns hall XYZ waypoints. `flight_audit(bounds, path, radius)` returns the nearest product and signed margin per leg. It rejects diagonal legs or nonpositive margins. These waypoints are independent evaluation data.
6. In export_hall.py, `meshes(path)` returns coloured world vertices and indexed triangles per product. `world(parts, destination)` groups by colour, reindexes OBJ triangles and writes zipped SDF visual and collision geometry. `tag(parent, key, value)` sets XML text. `publish(path, folder)` embeds the reference geometry and paths in viewer.html. These writers return None. The Gazebo archive omits IFC identifiers and route data.
7. In viewer.html, `shader(type, src)` compiles the browser shader. `draw()` applies an orthographic transform and renders selected layers. `preset(mode)` selects overview, terrain or plan. The optional route layer is drawn over other objects. Use the numerical clearance report to assess separation.
8. The final regression test builds a 0.72 m variant, checks a blocked flight and a diagonal leg, and verifies mesh references in a temporary archive. Parameter tests also reject invalid heights and lengths.

## Gazebo material repair

The world writer now groups by colour and shell visibility. It computes face normals with NumPy, rejects degenerate triangles and writes matching mtllib, usemtl and newmtl names. The full SDF is serialized before removing shell visuals for the inspection copy. The regression test checks material references and identical collision lists.

~~~python
normals = np.cross(triangles[:,1]-triangles[:,0],triangles[:,2]-triangles[:,0])
~~~

## Mathematics-to-Code Implementation Map

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| YZ profile extrusion | Custom frame, external solid | src/scan_bim/terrain.py | prism | 29–37 | IfcOpenShell |
| Rectangular sweep | Custom | src/scan_bim/terrain.py | box | 39–40 | Python |
| Materials and placement | Custom selection, external API | src/scan_bim/terrain.py | item | 42–57 | IfcOpenShell |
| Guardrail slopes | Custom | src/scan_bim/terrain.py | rail | 59–82 | NumPy |
| Stair profile | Custom | src/scan_bim/terrain.py | flight | 84–96 | Python |
| Assembly | Custom | src/scan_bim/terrain.py | add_terrain | 15–142 | IfcOpenShell |
| Profile intersections | Custom filtering, external polygons | src/scan_bim/terrain.py | verify_terrain | 145–171 | Shapely |
| Round trip | Custom checks and EXPRESS | src/scan_bim/terrain.py | finalize | 174–204 | IfcOpenShell |
| Flight waypoints | Custom | src/scan_bim/access.py | flight_path | 77–81 | Python |
| XYZ segment clearance | Custom | src/scan_bim/access.py | flight_audit | 84–99 | NumPy |
| Width margins | Custom | src/scan_bim/access.py | terrain_margins | 102–115 | Python |
| Tessellation | External, custom grouping | src/scan_bim/export_hall.py | meshes | 15–34 | IfcOpenShell |
| Mesh reindexing | Custom | src/scan_bim/export_hall.py | world | 37–103 | ElementTree, zipfile |
| XML node | Custom | src/scan_bim/export_hall.py | tag | 41–42 | ElementTree |
| Review bundle | Custom | src/scan_bim/export_hall.py | publish | 106–117 | Python |
| Camera projection | Custom basis | src/scan_bim/viewer.html | draw | 42–58 | WebGL |
| Variant and collision controls | Custom | tests/test_reference.py | test_final_hall | 248–293 | unittest |
| Domain guards | Custom | tests/test_reference.py | test_terrain_limits | 295–299 | unittest |
| Service layout | Custom | src/scan_bim/services.py | add_services | 12–137 | Python |
| Extrusions and bounds | Custom assembly, external solids | src/scan_bim/services.py | product | 22–46 | NumPy, IfcOpenShell |
| Opposing port frames | Custom transforms | src/scan_bim/services.py | join | 48–63 | NumPy, IfcOpenShell |
| Bearing links | Custom topology | src/scan_bim/services.py | support | 65–68 | IfcOpenShell |
| Open and closed sections | Custom | src/scan_bim/services.py | channel | 74–81 | Python |
| Interface and clearance checks | Custom checks, external placements | src/scan_bim/services.py | verify_services | 140–185 | NumPy, IfcOpenShell |
| Cabinet route selection | Custom | src/scan_bim/access.py | routes_for | 50–60 | Python |
| Variant and negative controls | Custom | tests/test_reference.py | test_services_and_cabinet_access | 203–240 | unittest |
| Elevation domain | Custom | tests/test_reference.py | test_service_limits | 242–246 | unittest |
| Post grid and levels | Custom | src/scan_bim/discharge.py | rack_boxes | 8–23 | Python |
| Routing and joining | Custom callbacks | src/scan_bim/discharge.py | route | 26–64 | NumPy |
| Support links | Custom topology | src/scan_bim/discharge.py | attach_supports | 67–75 | IfcOpenShell |
| Support contact | Custom | src/scan_bim/discharge.py | check_supports | 78–88 | NumPy |
| Tessellated extents | External geometry, custom reduction | src/scan_bim/access.py | read_bounds | 20–30 | IfcOpenShell, NumPy |
| Segment to box distance | Custom | src/scan_bim/access.py | clearance | 33–47 | NumPy |
| Profile comparison | Custom | src/scan_bim/access.py | audit | 63–74 | Python |
| Plan projection | Custom | src/scan_bim/access.py | plan | 118–169 | SVG |
| Negative controls | Custom tests | tests/test_reference.py | test_discharge_and_access | 167–201 | unittest |
| Box partition | Custom | src/scan_bim/reference.py | envelope | 14–25 | Python, NumPy |
| Frame grid and roof | Custom | src/scan_bim/reference.py | framed_hall | 28–51 | Python |
| Extrusion and translation | Custom layout calling external geometry API | src/scan_bim/reference.py | build | 54–95 | IfcOpenShell |
| Stable product identity | Custom name convention | src/scan_bim/reference.py | entity | 58–61 | uuid, IfcOpenShell |
| World bounds | Custom comparison on external tessellation | src/scan_bim/reference.py | verify | 98–137 | NumPy, IfcOpenShell |
| Reference export | Custom CLI | src/scan_bim/reference.py | main | 140–194 | argparse |
| Stable identifiers | Custom key convention | src/scan_bim/piping.py | guid | 13–14 | uuid, IfcOpenShell |
| Header routing and port pairing | Custom | src/scan_bim/piping.py | add_piping | 17–182 | NumPy, IfcOpenShell |
| Axial and tapered extrusion | Custom profiles, external solids | src/scan_bim/piping.py | cylinder | 33–47 | IfcOpenShell |
| Endpoint grouping | Custom | src/scan_bim/piping.py | port | 49–50 | NumPy |
| Component representation | Custom assembly | src/scan_bim/piping.py | part | 52–72 | IfcOpenShell |
| Signed run length | Custom | src/scan_bim/piping.py | line | 74–95 | NumPy |
| Quarter-circle sweep | Custom arc, external sweep | src/scan_bim/piping.py | elbow | 97–103 | NumPy, IfcOpenShell |
| Graph traversal and overlaps | Custom | src/scan_bim/piping.py | verify_network | 185–262 | NumPy, IfcOpenShell |
| Variant and corrupted topology | Custom | tests/test_reference.py | test_suction_system | 122–158 | unittest, IfcOpenShell |
| Parameter domain | Custom | tests/test_reference.py | test_piping_limits | 160–165 | unittest |
| Equipment parameters | Custom data record | src/scan_bim/equipment.py | Machine | 11–16 | dataclasses |
| Size and centre coordinates | Custom layout | src/scan_bim/equipment.py | equipment | 19–29 | Python |
| Bounding box penetration | Custom comparison | src/scan_bim/equipment.py | layout | 32–48 | NumPy |
| Local geometry | Custom assembly | src/scan_bim/equipment.py | solids | 51–80 | IfcOpenShell |
| Profile extrusion | Custom frame, external entities | src/scan_bim/equipment.py | solid | 53–61 | IfcOpenShell |
| Product placement | Custom parameters, external IFC API | src/scan_bim/equipment.py | add_equipment | 83–107 | IfcOpenShell |
| Parametric round trip | Custom regression | tests/test_reference.py | test_equipment_parameters | 79–112 | unittest, IfcOpenShell |
| Dimension and clash guards | Custom regression | tests/test_reference.py | test_equipment_rejections | 114–120 | unittest |
| Face contacts and overlap | Custom tests | tests/test_reference.py | test_frame_contacts | 30–55 | NumPy, unittest |
| IFC types, extrusions and IDs | Custom tests | tests/test_reference.py | test_frame_ifc | 57–77 | IfcOpenShell, unittest |
| Positive and negative controls | Custom tests | tests/test_reference.py | test_round_trip | 10–22 | unittest |
| Domain restrictions | Custom tests | tests/test_reference.py | test_invalid_dimensions | 24–28 | unittest |
