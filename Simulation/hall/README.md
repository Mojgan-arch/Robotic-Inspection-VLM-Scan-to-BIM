# Phase 1 — reference hall

A controlled IFC4 fixture lets us detect scale, placement and serialization errors before comparing robot observations. The default outside footprint is 30 m by 20 m. Four 9 m walls sit on a slab. The provisional wall and slab thickness is 0.20 m. The floor surface defines z = 0.

```mermaid
flowchart LR
Dimensions --> Boxes --> Extrusions --> IFC4 --> Reopen --> Validation
```

With the [root installation](../../README.md) complete, run from the project root using a fresh destination.

```sh
python -B -m scan_bim.reference --framed industrial_environment/reference_ifc/hall_v02.ifc
python -B -m unittest discover -s tests -p test_reference.py
```

The command prints the checked element identifiers. Choose another filename if the destination exists. Omit `--framed` to reproduce the five-element shell. A validation failure after writing leaves the file for diagnosis. Only use verified files for evaluation.

Windows validation of hall_v01.ifc passed the IfcOpenShell 0.9.0.post1 schema and EXPRESS checks and NumPy bounds comparisons for all five elements. Both new tests passed. The external EXPRESS reader emitted a ResourceWarning about an unclosed rule file. pytest supplies its assertion support.

## Phase 1.2 — hall_v02.ifc

Two perimeter rows keep the central floor available for pumps. Overhead beams introduce occlusion for future scanning experiments. The 9 m dimension is the top elevation. Hide the roof in an IFC viewer to inspect the grid.

| Component | Count | Dimensions in metres |
|---|---:|---|
| IfcColumn | 12 | 0.40 × 0.40 × 8.05 |
| IfcBeam BEAM | 6 | 0.40 × 19.60 × 0.80 |
| IfcBeam JOIST | 35 | 5.44 × 0.16 × 0.30 |
| IfcRoof FLAT_ROOF | 1 | 29.60 × 19.60 × 0.15 |

The generated IFC4 file passed EXPRESS validation and world bounds checks for 59 elements. The suite passed 41 tests including two new tests covering contact geometry, insufficient clearance, classifications, stable original IDs and editable extrusions. The original file remained unchanged. The external rule reader warning persists.

These are provisional rectangular solids for simulation. Structural capacity, joints, trusses, drainage, openings, equipment and Gazebo integration remain outside this iteration. Contacts are geometric only. Keep reference geometry inaccessible to perception.

## Phase 1.3 — hall_v03.ifc

The reference scene now contains repeated industrial shapes for future instance association and dimensional error studies. The positive X axis follows the 30 m side. Coordinates below are floor centres in metres. Hide the roof in your viewer and select by tag.

| Tags | IFC4 class and type | X coordinates | Y | Default outer dimensions |
|---|---|---|---:|---|
| TK-01 to TK-03 | IfcTank STORAGE | 6, 15, 24 | 15 | 3.20 m diameter, 5.20 m including hatch |
| P-01 to P-04 | IfcPump ENDSUCTION | 4.5, 11.5, 18.5, 25.5 | 8 | 2.60 × 1.00 × 1.40 m |

Each teal vessel has a cylinder and hatch. Each orange pump has a base, seats, motor, coupling, casing, axial inlet and vertical outlet with flanges. Each assembly is a single selectable product. Display colours are independent of material.

```sh
python -B -m scan_bim.reference --equipment industrial_environment/reference_ifc/hall_v03.ifc
python -B -m scan_bim.reference --equipment --tank-radius 1.25 --tank-height 4 --pump-scale 1.2 industrial_environment/reference_ifc/variant.ifc
```

Use fresh paths. Dimensions apply to the entire class. Default body radius and height are 1.6 and 5 m. Pump scale defaults to 1. The CLI uses the installed BIM extra described above.

The default output passed IFC4 EXPRESS and world bounds checks for 66 elements. All 59 original element IDs matched the previous file. All 43 offline tests passed, including a resized variant and invalid layouts. The external rule reader still emits a ResourceWarning.

The shapes are synthetic exterior approximations. Component solids within a pump overlap at mounting interfaces. The placement check compares bounding boxes between products. Internal volume, pressure ratings, operating clearances, pipe connections and robot accessibility remain unverified. Only the simulator and independent evaluator should receive reference data.

## Phase 1.4 — suction network

The shared header provides known branch connectivity for future Scan-to-BIM evaluation. Use this file only for world generation and independent evaluation. Keep its system and port graph away from runtime inference.

```mermaid
flowchart LR
  T[3 storage tanks] --> V[3 isolation valves] --> H[Shared header]
  H --> W[4 isolation valves] --> R[4 reducers] --> P[4 pump inlets]
```

From the root with the BIM extra installed, choose a fresh path for each run.

```sh
python -B -m scan_bim.reference --piping industrial_environment/reference_ifc/hall_v04.ifc
python -B -m scan_bim.reference --piping --pipe-diameter 0.32 --header-y 11.0 industrial_environment/reference_ifc/variant_pipes.ifc
python -B -m unittest discover -s tests
```

The default outer diameter is 0.30 m and header Y is 11.4 m. For pump scale s between 0.8 and 1.2 choose diameter greater than 0.24s and at most 0.36 m. Header Y must lie between 10.6 and 12 m. Tank and pump dimensions remain configurable. The generator rejects insufficient straight lengths. Use a fresh destination after any failed validation.

| IFC product | Count | Role |
|---|---:|---|
| IfcPipeSegment | 24 | Straight branches and header sections |
| IfcPipeFitting | 22 | 6 bends, 5 tees, 7 flange connectors, 4 reducers |
| IfcValve | 7 | One isolating valve per unit |

The reopened file passed IFC4 EXPRESS, port alignment and product bounding box checks. All 66 previous element IDs persisted. The 119 elements include 60 distribution system members. The 118 ports form 59 links. An independent graph check on the default export found all 12 tank-pump paths. Removing each valve node individually isolated its unit while preserving the other paths. All 45 offline tests passed. The external EXPRESS reader warning persists.

The synthetic water supply system models exterior geometry up to pump suction. Tank outlets sit on the cylinder surface. Wall bores, pipe interiors, supports, discharge piping, pressures and flow rates are outside this model. Bounding boxes are a coarse geometric check. The low header interrupts the previous aisle. Robot access requires separate validation.

## Phase 1.5 — discharge and rack

The overhead network adds occlusion, repeated supports and directional connections for later BIM evaluation. The four risers originate at the existing top flanges. Each carries a check valve followed by an isolation valve. Each branch expands to 0.30 m exterior diameter before the shared line. A removable model cap marks the unknown downstream destination. This capped reference is unsuitable for operating a pump.

```mermaid
flowchart LR
  P[Four pump outlets] --> C[Check valves] --> V[Isolation valves] --> R[Risers and bends] --> E[Expanders] --> H[Elevated header] --> B[End cap]
  S[Seven rack frames] --> F[Seven bearing shoes] --> H
```

In the activated BIM environment, use new paths for both outputs. The generator needs NumPy and IfcOpenShell with EXPRESS support. The SVG writer uses Python alone after geometry extraction.

```sh
python -B -m scan_bim.reference --discharge --rack-level 4.6 industrial_environment/reference_ifc/hall_v05.ifc
python -B -m scan_bim.access industrial_environment/reference_ifc/hall_v05.ifc --svg industrial_environment/reference_ifc/hall_v05_access.svg
python -B -m unittest discover -s tests
```

The header runs east at Y = 4 m. Centreline elevation is adjustable from 3.8 to 6.5 m. The rack has 14 posts, 7 crossheads, 12 longitudinal beams and 7 simplified bearing shoes. The discharge adds 24 segments, 17 fittings and 8 valves. The reopened IFC4 contains 208 elements, 222 ports, 111 port links and 28 declared bearing links. All 119 previous element IDs persisted. EXPRESS, directed paths, bearing checks and product bounds passed. All 46 offline tests passed with the existing external EXPRESS reader warning.

### Ground access

These connected centrelines are evaluation geometry only. Green lines on the [plan](../../industrial_environment/reference_ifc/hall_v05_access.svg) show tested paths. The 1.30 m minimum vertical exclusion band deliberately blocks underpasses beneath low suction pipes for both robots. A circular footprint allows in-place rotation in the static model.

| Segment in metres | Go2 residual margin | Waffle residual margin |
|---|---:|---:|
| Rack, X 2 to 28.2 at Y 4 | 0.25 m | 0.35 m |
| Pump front, X 2 to 28.2 at Y 6.3 | 0.55 m | 0.65 m |
| East connector, Y 4 to 18.2 at X 28.2 | 0.75 m | 0.85 m |
| Tank rear, X 28.2 to 2 at Y 18.2 | 0.55 m | 0.65 m |

Use the east connector. The direct crossing at X 8 from Y 10 to 13 intersects Header-2 under this policy. The project Waffle planning radius is 0.55 m in src/robotics/ugv_nav2.py. The assumed Go2 radius of 0.65 m includes a provisional allowance beyond the [Unitree standing dimensions](https://www.unitree.com/go2/) of 0.70 × 0.31 × 0.40 m. Neither envelope has been validated against the loaded simulation assets. Recheck gait, sensor overhang, actual turning, localization error and traffic in the lab. These single-robot checks exclude simultaneous passing, hydraulic analysis, structural loads and detailed clamps.

## Phase 1.6 — building services

The southern aisle now contains two parallel 500 × 300 mm service runs with matching underside colour and width. A low view can hide the difference between the open tray and the closed duct. Future experiments can request an elevated view to test this hypothesis. No VLM has been evaluated here.

Use the activated BIM environment with NumPy, IfcOpenShell and pytest. Supply fresh output paths. The common base elevation is adjustable from 5.4 to 7.4 m above the floor.

```sh
python -B -m scan_bim.reference --services --service-level 6.0 industrial_environment/reference_ifc/hall_v06.ifc
python -B -m scan_bim.access industrial_environment/reference_ifc/hall_v06.ifc --svg industrial_environment/reference_ifc/hall_v06_access.svg
python -B -m unittest discover -s tests
```

| Group | IFC4 representation | Count |
|---|---|---:|
| Ventilation at Y = 2 m | IfcDuctSegment, IfcDuctFitting CONNECTOR, IfcAirTerminal GRILLE | 4 + 3 + 2 |
| Cable containment at Y = 0.95 m | IfcCableCarrierSegment runs and drops, IfcCableCarrierFitting bends and tees | 3 + 4 + 2 + 2 |
| DB-01 to DB-04 | IfcElectricDistributionBoard at X = 4, 10, 16, 25 m | 4 |
| Suspended supports | IfcDiscreteAccessory brackets and IfcMember rods | 8 + 16 |

```mermaid
flowchart LR
  G[Girder] --> R[Hanger pair] --> B[Bracket]
  B --> C[Tray or duct]
  CT[Tray] --> F[Bend or tee] --> D[Drop] --> DB[Board]
```

The reopened file passed IFC4 EXPRESS verification. All 208 previous product IDs and bounds persisted. There are now 256 products, 266 ports and 133 port links across four systems. The new 44 support relationships include four floor contacts. The 48 offline tests passed. The existing external EXPRESS reader warning persists.

### Cabinet aisle

The [ground plan](../../industrial_environment/reference_ifc/hall_v06_access.svg) adds a route from (2, 4) through (2, 2.11) to (26.5, 2.11) m. With doors closed, remaining lateral margins are 0.14 m for Go2 and 0.24 m for Waffle. The four previous margins were unchanged. Header-2 still blocks the direct crossing at X = 8 m. Use the east connector for this study.

The fixture uses simplified plates and terminals. It does not model live circuits, individual cables, air handling equipment, flow calculations, structural loads or open-door clearances. Product boxes provide a conservative static check. Validate the installed robots and actual motion separately in Gazebo. Keep IFC truth and these evaluation routes outside runtime inference.

## Phase 1.7 — final offline hall

The two bays between tanks test how observation height and terrain affect the observable parts of an industrial facility. Use the existing hall_v06.ifc reference as input. For a fresh checkout, regenerate that file with the Phase 1.6 command above. Install the BIM extra in a Python 3.12 environment. The new profile tests use Shapely. Give each run new destination paths.

```sh
python -B -m scan_bim.terrain industrial_environment/reference_ifc/hall_v06.ifc industrial_environment/reference_ifc/hall_v07.ifc --rise 0.10 --run 3.0
python -B -m scan_bim.access industrial_environment/reference_ifc/hall_v07.ifc --svg industrial_environment/reference_ifc/hall_v07_access.svg
python -B -m scan_bim.export_hall industrial_environment/reference_ifc/hall_v07.ifc outputs/phase_1_7
python -B -m unittest discover -s tests
```

Open hall_v07_viewer.html locally in a WebGL browser. Select Go2 zone for the platforms alone. Toggle Plant, Shell and Routes to review context. Shift-drag pans, dragging rotates and the wheel zooms. The HTML embeds the model and reference paths. Keep it with evaluation data.

| Bay | Reference geometry | Research use |
|---|---|---|
| Between TK-01 and TK-02 | 4 m steel deck, bridge, 2 m landing, 24 risers in two flights, 0.30 m treads | Elevated inspection and occlusion |
| Between TK-02 and TK-03 | 0.60 m landing, six 0.10 m risers, 0.32 m treads, 1.80 m wide ramp with 3 m run | Compare ramp and stair approaches |
| East edge of test bay | Three 1.30 m wide blocks at 50, 75 and 100 mm | Controlled obstacle trials |

The model adds four slabs, seventeen columns, six beams, two IfcStair products, one IfcRamp, nineteen IfcRailing products and three test proxies. Material names and high-contrast rail colours are synthetic. Each new product has an IFC tag. The tags provide metadata only.

```mermaid
flowchart LR
  IFC6[Hall 06] --> Add[Add extruded profiles]
  Add --> Reopen[Reopen and validate IFC4]
  Reopen --> Ground[Ground and approach checks]
  Reopen --> Air[3D swept sphere checks]
  Ground --> Publish[Hall 07]
  Air --> Publish
  Publish --> Review[Reference viewer and SVG]
  Publish --> World[Static Gazebo archive]
```

### Results and constraints

The saved file passed EXPRESS validation. All 256 previous product IDs and world bounds persisted. The final model has 308 elements. The 50 offline tests passed including a 0.72 m variant. The external EXPRESS reader warning persists. The new-to-new clash check uses profile intersections. The new-to-old check uses enclosing boxes. The model is a research fixture with no load certification.

The five previous routes retain their reported margins. The board aisle remains narrowest at 0.14 m for Go2 and 0.24 m for Waffle. Additional approaches from the north stop before the terrain. The direct crossing at X = 8 m remains blocked.

| Approach only | Go2 residual margin | Waffle residual margin |
|---|---:|---:|
| Main stair | 0.20 m | 0.30 m |
| Ramp | 0.20 m | 0.30 m |
| Test stair | 0.35 m | 0.45 m |
| Obstacle lane | 0.20 m | 0.30 m |

Go2 centred lateral fit gives 0.21 m on the ramp, 0.11 m on the test stair, 0.105 and 0.11 m on the main flights, 0.13 m at the turn and 0.15 m in the obstacle lane. These are width checks only. Keep Waffle on the planar routes. No controller has traversed these features in this run.

The 14-leg X500 reference sweep is 150.16 m long including its return. It starts and ends at (28.2, 10, 1) m and cruises at 7.18 m. A 0.60 m planning sphere retains 0.27 m at the closest girder. The sweep excludes floor-to-hover takeoff, landing, tracking dynamics, winds and moving vehicles. It must not be sent to a robot. The calculation uses reference geometry strictly for independent evaluation.

### Gazebo visibility update

The original lab run reported a valid SDF and missing OBJ materials. The replacement hall_v07_fixed.zip contains explicit MTL files and normals. The 21 full visual groups and 17 preview groups share 21 collision meshes. All 45,108 faces passed offline index checks and all 50 tests passed. Lab screenshots confirm rendering. All 11 [collision probes](simulation_validation/README.md) passed on the full world.

On Ubuntu, extract into /home/tidop/projects/GitHub_Robotic_VLM/hall_v07_fixed and run from there.

~~~bash
cd /home/tidop/projects/GitHub_Robotic_VLM/hall_v07_fixed
export GZ_SIM_RESOURCE_PATH="$PWD${GZ_SIM_RESOURCE_PATH:+:$GZ_SIM_RESOURCE_PATH}"
gz sdf -k hall_v07_preview.sdf && gz sim -v 4 hall_v07_preview.sdf
~~~

Use the preview only for visual inspection. It hides walls, roof, columns and overhead framing while retaining their collisions. Use hall_v07.sdf for sensor and navigation trials.

### Original laboratory handoff

Transfer only the static world ZIP to the simulator. The geometry is grouped by colour into 19 visual and 19 collision meshes, with 45,108 triangles. OBJ indices, archive integrity and XML references were checked offline. The archive contains no robots, ROS bridges, PX4 plugins for vehicles, IFC IDs or inspection routes. Use a fresh directory on the lab machine with Gazebo Sim available.

```bash
mkdir hall07_check && cd hall07_check
unzip ../hall_v07_gazebo.zip
export GZ_SIM_RESOURCE_PATH="$PWD${GZ_SIM_RESOURCE_PATH:+:$GZ_SIM_RESOURCE_PATH}"
gz sdf -k hall_v07.sdf
gz sim -v 4 hall_v07.sdf
```

Check scale, mesh loading, lighting, ramp contact and stair edges first. Only then validate actual robot collision models and estimated-pose navigation. Keep the original room mission files separate. No Gazebo or ROS2 validation was performed on the laptop.

[Mathematics](MATH_EXPLANATION.md) · [Walkthrough](CODE_WALKTHROUGH.md)
