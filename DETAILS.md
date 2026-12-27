# Robotic inspection project • Decisions and troubleshooting

[Project overview](README.md) · [Inspection evidence](VLM/inspection.json) · [IFC4 model](Scan-to-BIM/P01.ifc)


## From a simulated pump hall to an IFC model, film and project archive

We used a Unitree Go2 quadruped to inspect pump P-01 in simulation. A vision-language model (VLM) guided inspection decisions. RGB-D observations supported the geometric reconstruction.

**Outcome.** View A supplied useful geometry. Confirming the asset required two more views. The first run stopped during a turn. We recovered in the same simulated world, captured B and C, and obtained **TAG_MATCH** and **COMPLETE**. We produced an IFC4 model and reduced mean absolute dimensional error from 5.80 to 2.84 mm. These results cover one resumed mission. The equipment received no formal engineering approval.

This record follows the dependencies between stages. Observations describe recorded events. Where the evidence leaves a cause uncertain, the text identifies that uncertainty. Suggested checks describe how to investigate a recurrence. Sources include project notes, lab archives and implementation records. Complete logs were unavailable for some early trials.

### Reading guide

| Sections | Questions |
|---|---|
| 1–3 | Why label the pump? What did we simulate and how did we check the sensors? |
| 4–6 | Why did guidance change? What stopped the robot and how did we recover? |
| 7–10 | What did the images establish? How did we reconstruct and evaluate geometry and connections? |
| 11–13 | Why did we change the gait, cameras, overlays and rendering process? |
| 14–16 | How did we publish and archive the project? What remains to be tested? |
| Appendices | Evidence files, resuming work and all 37 measurements |

### From observation to the building model

```mermaid
flowchart TD
 H["Hall and plates"] --> G["Gazebo and Go2"]
 G --> S["Camera, LiDAR and odometry"]
 S --> T{"Fresh and valid data?"}
 T -- No --> Z["Stop and log evidence"]
 Z --> S
 T -- Yes --> V["VLM decision and motion checks"]
 V --> A["Capture A"]
 A --> R["Odometry stop and recovery"]
 R --> B["Capture B and C"]
 B --> Q{"Identity and coverage sufficient?"}
 Q -- No --> V
 Q -- Yes --> F["RGB-D fusion and fitting"]
 F --> I["IFC4 and geometry checks"]
 I --> E["Reference comparison"]
 B --> M["Replay and film"]
 I --> M
 M --> P["Publication and archiving"]
```



## 1. Defining success before choosing tools

The hall contained four similar pumps. A sharp photograph of an adjacent pump could yield an accurate model of the wrong asset. We split the problem into three questions.

| Question | Decision | Reason | Acceptance evidence |
|---|---|---|---|
| Which asset? | Label pumps P-01 through P-04. P stands for pump. | Colour and shape recur across units. | Matching plate readings from distinct viewpoints |
| What did the robot see? | Track component coverage and viewing direction. | The nameplate may be legible while the casing hides the shaft. | Visual and spatial support for each required group |
| How close is the model? | Compare dimensions, centres and connections after fitting. | Visual resemblance cannot establish geometric accuracy. | Errors with units, sample counts and unresolved discrepancies |

We kept reference geometry and observer cameras out of the decision policy. Global registration used explicit wall and floor controls. That dependency limits how independently we can assess placement.

### Phases 0–1.7 • Why the hall changed

We preserved the earlier multi-robot navigation and mapping project under the local tag `baseline-published-df1abf2`. The long-term research question concerned complementary observations from multiple robots. This report covers Go2 in one hall. Earlier experiments and the Waffle clearance study belong to separate evaluations.

| Revision | Change and rationale | Offline tests passed |
|---|---|---:|
| Baseline | Established a Windows baseline with Python 3.12.10 | 37 |
| Initial shell | Generated IFC from specified dimensions and reopened it to check geometry | 39 |
| Frame | Added 12 columns, 6 girders, 35 joists and a flat roof | 41 |
| 1.3 | Added 3 tanks and 4 pumps to test identification among similar assets | 43 |
| 1.4 | Connected seven units to a suction header. Low pipes crossed the former aisle at 0.8 m. | 45 |
| 1.5 | Added the discharge line and elevated rack, then reviewed access | 46 |
| 1.6 | Added ventilation, cable containment and four boards. Minimum checked margins at closed cabinets were 0.14 m for Go2 and 0.24 m for Waffle. | 48 |
| 1.7 | Completed 308 IFC4 products, two stair assemblies, a landing, ramp and obstacle lane | 50 |

The counts describe successive test suites. Adding them would count reused tests repeatedly.

| Early issue | Evidence | Response and verification |
|---|---|---|
| Windows installation probe stopped | The environment lacked `ament_index_python`. | Separated geometry tests from ROS execution. Offline success did not verify a full ROS installation. |
| Only the exterior appeared in Gazebo, with material warnings | The closed shell obstructed the view. OBJ materials also required investigation. | Defined materials and supplied an open preview. The open view had no separate collision test. |
| Pose unavailable | The CLI separated coordinates with spaces. The parser expected another format. | Tested the recorded pose and a pipe-delimited fixture. The lab rerun passed. |
| Potential false collisions or missing obstacles | Mesh appearance alone could not verify collision behaviour. | On 18 December we checked 11 sampled contacts and 7 free controls. Free travel ranged from 7.35 to 8.21 m. Maximum errors were 0.5 mm at the obstacle and 0.2 mm at the ramp. |

[Baseline](README.md) · [Geometry generation](Simulation%20Rviz_Gazebo/hall/README.md) · [Collision checks](Simulation%20Rviz_Gazebo/simulation_validation/README.md)

## 2. Building the world and choosing the robot

| Layer | Choice | Responsibility | Interpretation risk |
|---|---|---|---|
| Environment | hall_v07 with tanks, stairs, supports, valves and pipes | Create occlusion, restricted sightlines and corridors | Visual and collision surfaces may differ. |
| Dynamics | Gazebo and the simulated Go2 controller | Execute motion and produce sensor observations | The edited film cannot verify simulator dynamics. |
| Messaging | ROS 2 Jazzy | Exchange timestamped data and commands | A topic name alone does not establish healthy delivery. |
| Observation | RViz | Inspect clouds, coordinate frames and paths | Changing the viewer leaves raw data unchanged. |
| Decisions | Qwen3-VL through Ollama | Interpret images and propose actions | Motion still requires geometric checks. |
| Digital construction | Python, NumPy and IfcOpenShell | Fit geometry, export and reopen the model | An IFC file can open despite dimensional errors. |
| Presentation | Blender, Cycles and FFmpeg | Explain the mission visually | Animated legs and rays provide no new measurements. |

### Why use two computers?

The laptop handled packaging, offline tests, documentation and output preparation. The live simulator, mapping services and intensive rendering ran on the lab workstation. Moving a ZIP file could not transfer a running simulation state. That distinction became critical after stop A.

**Hall diagnostics.** If the robot stops beside an apparently clear space, inspect collision geometry at that location. Then inspect the sensor pose and returns in a fixed frame. Rule out model obstructions before changing the controller.

## 3. Sensor setup and preflight

| Input | Purpose | Required checks | Response to a mismatch |
|---|---|---|---|
| D455 image | Plate reading and visual evidence | Resolution, colour channels and topic | Open the exact archived frame. |
| D455 depth points | Reconstruct the pump surface | Image and point timestamps, frames and calibration | Exclude invalid pairs from fusion. |
| Velodyne | Observe obstacles and check clearance | Timestamp, finite points and body transform | Preserve the raw cloud before filtering. |
| /go2_scan_odom | Estimate motion | Latest timestamp and clock progress | Stop and distinguish missing messages from slow simulation time. |
| /clock | Provide simulation time | Confirm time advances during playback | Keep wall time separate from simulation time. |

**Recorded event.** Dry run `guided_20261222_142628` stopped before preflight. We added a wait of up to 30 wall-clock seconds for three advancing samples. WAIT reported simulation time, signed message ages and the odometry publisher count. The first stop's root cause remains uncertain.

```bash
# Read-only checks in the lab ROS environment
ros2 topic list
ros2 topic info /go2_scan_odom
ros2 topic hz /go2_scan_odom
ros2 topic echo /clock --once
```

A healthy rate observed later cannot establish freshness at the moment of failure. Record message times alongside the last command.

## 4. How navigation and model decisions evolved

| Version | Motivation | Main change | Trade-off |
|---|---|---|---|
| go2_inspection | Establish whether plate reading and capture were feasible | Waypoints for travel, image assessment at stops | Did not measure independent search |
| visual_nav | Ground decisions in onboard observations | Stationary image, laser options and six recent actions | A wall and floor contain little context without memory |
| guided_nav | Reuse a traversed aisle | Prior trail and a tentative landmark | Observations must confirm the landmark |
| guided_closed | Limit sideways drift during large turns | Smaller looks with fresh observations | More decisions and possible stops |
| guided_recovery and guided_compact | Isolate model-response faults from motion | Replay the saved image and context offline | Replay alone cannot verify motion |
| V2 | Address truncated replies | Separate motion selection from plate reading and joint assessment | Log both model roles separately |
| V3 and V3.1 | Handle missing coverage | Request a new viewpoint and prepare recovery | Two frames from the same position may share the same blind spot |

### Decision and motion failures on 22 December

| Run | Symptom | Evidence or uncertainty | Decision and test |
|---|---|---|---|
| guided_20261222_121838 | Turn drift at step 10 during a 63.59° LOOK_LEFT | Translation exceeded the turn guard. | Limit looks to 30°, observe again and retain the 0.22 m displacement stop. |
| guided_20261222_125109 | Seven actions executed, then Incomplete decision | Frame eight mostly showed wall and floor. Response metadata was unavailable. | Replay while stationary. Token exhaustion remains a hypothesis for this run. |
| guided_20261222_131527 | Three truncated replies at choice_14 | Length limits were recorded here. | Tested the three images and contexts offline. Instruct returned three complete replies. |
| V2 | Motion replies needed to be compact and checkable. | Control decisions and image interpretation had different requirements. | Used qwen3-vl:4b-instruct for motion and qwen3-vl:4b for blind plate reading and joint review. |
| Texture test | Low-information frames could invite unsupported decisions. | The tuned filter flagged only choice_07 among eight development images. | Nineteen V2 unit tests passed. Eight images cannot establish generalisation. |

The two incomplete-response incidents looked similar. Only the later incident had direct evidence of a length limit.

## 5. Recovering after view A

Run `guided_20261223_170637` saved view A. At turn 32 the state changed to ABORTED with `Missing or stale /go2_scan_odom`. The last recorded command at 757.145 s was a turn. The guard prevented further motion on an invalid pose estimate. The underlying reason for the delay or interruption remains unknown.

### Mission recovery after a stop

```mermaid
flowchart TD
 A["Preserve A"] --> T{"Same simulation and mapping?"}
 T -- No --> N["Preserve the archive and start a new run"]
 T -- Yes --> D["Stationary pose check"]
 D --> C{"Inside the corridor?"}
 C -- No --> L["Compare five scans with A"]
 L --> W["Inspect position and heading offsets"]
 W --> D
 C -- Yes --> G{"Fresh cloud and clear route?"}
 G -- No --> H["Request zero velocity and save cloud"]
 G -- Yes --> R["Controlled recovery and capture of B and C"]
```



| Problem | Risk | Action and limits |
|---|---|---|
| Resuming from an archive | A reset could invalidate the old coordinate frame. | Resume only in the uninterrupted session, preserve the original archive and check DRY_NO_MOTION. |
| Corridor rejection | Applying a diagnostic offset directly could introduce a false pose. | Compared five current scans with A. Translation candidates and overlap scores were diagnostic only. |
| Python deque access | A deque does not support ordinary list slicing. | Convert the queue to a list before slicing. Also check sample count and timestamps. |
| Tipping or slipping | An apparently normal image cannot establish balance after a large pose change. | Check body orientation and contact first. After a simulator reset, abandon the old recovery sequence. |

The following example retrieves the latest five observations without mutating the queue.

```python
from collections import deque
history = deque(range(8), maxlen=10)
last_five = list(history)[-5:]
assert last_five == [3, 4, 5, 6, 7]
```

Five offline recovery checks passed, including preservation of A and simulated sensor faults. A mocked CHECK sequence generated B and C. We assessed the actual resumed run separately using status.json.

## 6. Why the corridor guard stopped repeatedly

| Run | Evidence | Response | Remaining uncertainty |
|---|---|---|---|
| resume_oi25pfj5 | Four samples spanning 0.169 s. The rejected cloud was missing. | Request zero velocity first, then save blocked_cloud.npz. | The missing cloud prevented diagnosis of the original rejection. |
| resume_ybet6ea0 | One of 7,040 finite returns lay 0.48866 m to the rear left. The forward strip contained 397 points. | Allow one zero-velocity hold and require two distinct fresh frames during forward entry. | The return could have come from the robot or an obstacle. |
| resume_3d5fgu4u | Two returns triggered the guard. | Extend the same hold to a compact rear pair, retaining both points. | The hall-specific thresholds have not been validated elsewhere. |
| resume_0bm2glkz | The continuation ended with COMPLETE and TAG_MATCH. | Keep the initial and resumed outcomes separate. | No measured trajectory covers the gap. |

The single-return version passed 11 offline tests. The pair extension passed 13. Both recorded clouds triggered a hold in replay. Artificial repetition 100 ms later triggered an abort. Actual subsequent frames were unavailable for these incidents. Neither rule discarded returns simply because they were behind the robot.

![Reconstructed route](https://raw.githubusercontent.com/Mojgan-arch/Robotic-Inspection-VLM-Scan-to-BIM/main/Robotics/route.svg)

[Trajectory data](Robotics/track.csv) · [Recovery logic](Robotics/scan_bim_bringup/mission01/inspection_resume/) · [Corridor re-entry](Robotics/scan_bim_bringup/mission01/corridor_reentry/README.md)

## 7. Pump identification, observation quality and the final decision

### Images from the final mission

| View A | View B | View C |
|---|---|---|
| ![A](https://raw.githubusercontent.com/Mojgan-arch/Robotic-Inspection-VLM-Scan-to-BIM/main/VLM/view_A.png) | ![B](https://raw.githubusercontent.com/Mojgan-arch/Robotic-Inspection-VLM-Scan-to-BIM/main/VLM/view_B.png) | ![C](https://raw.githubusercontent.com/Mojgan-arch/Robotic-Inspection-VLM-Scan-to-BIM/main/VLM/view_C.png) |
| 1 of 3 votes, inconclusive | 3 of 3 votes for P-01 | 3 of 3 votes for P-01 |
| 6,100 LiDAR returns | 6,125 returns | 6,187 returns |

![Plate reading votes](https://raw.githubusercontent.com/Mojgan-arch/Robotic-Inspection-VLM-Scan-to-BIM/main/VLM/votes.svg)

![LiDAR return counts](https://raw.githubusercontent.com/Mojgan-arch/Robotic-Inspection-VLM-Scan-to-BIM/main/Robotics/returns.svg)

**Decision.** We retained A despite its weak plate reading because it supplied useful pipe geometry. In addition to agreeing on identity, B and C had to pass checks for distinct images, camera displacement and pedestal consistency. More LiDAR returns alone do not establish better plate recognition.

### Why the acceptance rule changed

In the separate archive 214855, A and C verified the identity while B was inconsistent. The view letters refer to positions within each run. Across three joint assessments, the model proposed COMPLETE while marking all six components UNCLEAR. In 024105 the repeat check also changed the result to REINSPECT despite agreement on identity. A systematic prompt or response-schema problem was plausible but unconfirmed.

We examined two sources of evidence for each component. One used the full frame with component bounds. The other used a close-up. We checked the visual evidence against geometry.

| Archive | Full frame | Close-up | Both | Union with geometry | Revised coverage decision |
|---|---:|---:|---:|---:|---|
| 214855 | 4 | 3 | 1 | 6 | COMPLETE |
| 024105 | 5 | 3 | 2 | 6 | COMPLETE |

In the first row, 4 + 3 − 1 = 6. Neither archive would pass a requirement for agreement on every part. We preserved the earlier REINSPECT reports. Complete coverage under the union rule establishes neither full cross-method agreement nor mechanical health.

### Negative and inconclusive results

| Question | Finding | Interpretation |
|---|---|---|
| Did combining memory and images improve the small test set? | Each of the four variants, both, image, memory and reason, matched 2 of 4 cases. | This set showed no advantage. |
| How many inputs passed? | 12 of 17, approximately 70.6% | Five were excluded. Performance on accepted readings cannot represent all inputs. |
| What did the reused combinations yield? | 8 TAG_MATCH, 12 OTHER_ASSET, 16 REINSPECT and 4 HUMAN_REVIEW | Forty combinations shared observations. They represent fewer than 40 independent missions. |
| How many calls did the two-archive repeat experiment use? | 84 OCR calls and 24 perception calls | Repeated calls on the same scenes do not increase environmental diversity. |

[Identity](VLM/robust_identity/README.md) · [Component checks](VLM/component_grounding/README.md) · [Evaluation](Evaluation/README.md)

## 8. From a robot observation to the P-01 model

[Project overview](README.md) · [Archived inspection](VLM/inspection.json) · [Reconstructed IFC4](Scan-to-BIM/P01.ifc)

| Stage | Evidence | What it establishes |
|---|---|---|
| Navigation | [Trajectory](Robotics/track.csv) and [events](Simulation%20Blender/blender_film/evidence.json) | The edited route joins two sessions. The gap after A has no measured trajectory. |
| Identity | [A](VLM/view_A.png), [B](VLM/view_B.png), [C](VLM/view_C.png) | A contributed pipe geometry. B and C agreed on the plate and passed separation checks. |
| Reconstruction | [Fusion](VLM/pump_review/) and [registration](Scan-to-BIM/global_registration/) | D455 points support the solids. Wall controls place them in the hall. LiDAR arcs illustrate obstacles. |
| Verification | [Reference comparison](Evaluation/bim_accuracy/) | We checked corresponding solids, dimensions and internal connections after fitting. |

### Geometric decisions

| Challenge | Decision | Example or verification |
|---|---|---|
| Colour and depth correspondence | Check timestamps, frames, RGB8 and calibration before projection. | For forward, left and up coordinates, use u = cx − fx·y/x and v = cy − fy·z/x with positive x and 640 × 480 bounds. |
| Dense views dominating fusion | Use 10 mm voxels and give each camera one centroid and vote per occupied cell. | 49,260 cells, 7 without a strict majority and 49,253 labelled cells |
| Evaluating on fitted points | Withhold one fifth per component, rounding down, with seed 42. | 9,848 samples. Median surface distance 0.259 mm and 95th percentile 2.339 mm. Alignment and segmentation were shared. |
| Partial cylinder arcs | Fit the cross-section by least squares with at least 30 samples, rank three and seven filtering passes. | Accept residuals up to the greater of 3 mm and 2.5 times the median. Collinear points cannot define the arc. |
| Extreme end points | Use the 0.2 and 99.8 percentiles for bounds. | Less sensitive to isolated points. Missing coverage can still shorten the estimate. |
| Centre versus profile origin | Subtract half the length along the unit axis from the centre. | Centre −627.75 mm and length 499.40 mm give start −877.45 mm. |
| Overclassification | Represent the IfcPump assembly with six proxy products and eleven swept solids. | Reopen and verify the schema and six product bounding boxes. Products and solids have different counts. |

[Fusion code](VLM/pump_review/fusion.py) · [Fitting](VLM/pump_review/parametric.py) · [Export and readback](Scan-to-BIM/scan_to_bim/export.py)

## 9. Hall registration, pipe geometry and refinement

![Hall registration](https://raw.githubusercontent.com/Mojgan-arch/Robotic-Inspection-VLM-Scan-to-BIM/main/Scan-to-BIM/plan.svg)

We placed the local origin at the midpoint of the front edge of the pedestal top. The floor and inner west and south wall faces supplied a control intersection at (0.2, 0.2, 0) m. We located dominant wall bands using 50 mm bins and a ±90 mm neighbourhood. The local-to-hall transformation applies vertical-axis rotation followed by translation. The estimated origin was (4.49941, 7.50264, 0.16007) m with yaw 0.01052°. The coordinate system is local to the hall.

**East wall check.** For 564 samples with x above 29.3 m and a reference of 29.8 m, the median error was 17.18 mm and the 95th percentile was 376.18 mm. The band may include non-wall objects. Global registration remains provisional.

![Pipe sections](https://raw.githubusercontent.com/Mojgan-arch/Robotic-Inspection-VLM-Scan-to-BIM/main/Scan-to-BIM/sections.svg)

Let d point from the face centre to a sample and let u be the unit axis. The axial distance is a = d·u and the radial distance is r = ‖d − au‖. We computed median radius in 10 mm bins containing at least 20 points. Changes in radius helped distinguish flanges, the transition and pipe segments.

| Run | Surveyed length | Estimated diameter | Limitation |
|---|---:|---:|---|
| Side | 850 mm | 297.82 mm | Only A showed the straight part. |
| Upper | 270 mm | 194.68 mm | Based on A and B. The first 40.19 mm were inferred. |

We added two flanges, one transition and two pipe segments. We evaluated connections as unordered pairs. Flow remained NOTDEFINED in the reconstruction. Open ends mark the survey boundary.

| Refinement | Source of discrepancy | Method | Absolute error before → after, mm |
|---|---|---|---:|
| Drive saddle height | Partial occlusion | Use edge evidence and preserve the lower face when changing height. | 39.212 → 0.197 |
| Casing foot height | Visible extent differed from the true boundary. | Inspect the front and check agreement across views. | 25.283 → 0.062 |
| Straight run before elbow | Bend location affected length. | Fit the start of curvature on a 1 mm grid. | 50 → 4.56 |

For the support we examined a 12 mm front strip across the middle 90% of the width. We took the median of the final five heights before the first gap exceeding 8 mm. The estimates 98.949, 99.803 and 100.194 mm span 1.245 mm, below the 5 mm limit. We shifted the centre by half the height change to keep the base fixed. For the elbow, 795.44 − 480 gave a straight length of 315.44 mm, 4.56 mm from the 320 mm reference.

## 10. Simulation results and error interpretation

![Geometry before and after refinement](https://raw.githubusercontent.com/Mojgan-arch/Robotic-Inspection-VLM-Scan-to-BIM/main/Evaluation/errors.svg)

Orange shows the initial error and turquoise shows the refined error. Values are in millimetres. Lower is better.

| Measurement | Before | After | Reduction |
|---|---:|---:|---:|
| Centre RMSE across 16 solids | 8.49 mm | 3.11 mm | 63.4% |
| Dimension MAE across 37 sizes | 5.80 mm | 2.84 mm | 51.1% |
| Largest dimensional error | 50.00 mm | 14.35 mm | 71.3% |

All five internal connections matched as undirected pairs. The **casing foot width** had the largest remaining error, even though its height improved. The simulation recorded **TAG_MATCH** and **COMPLETE**. Formal approval remains **false**.

[All 37 measurements](Evaluation/dimensions.csv) · [Machine-readable results](Evaluation/results.json) · [Ablation and reliability](Evaluation/README.md)

### Interpreting the errors

- For centre RMSE, square each three-dimensional distance between estimated and reference centres, sum, divide by 16 and take the square root. Larger discrepancies carry more weight.
- For dimension MAE, sum absolute differences from reference sizes and divide by 37. Each dimension receives equal weight, so components contributing more sizes count more.
- The largest error in each column may belong to a different dimension. A lower maximum does not identify which part improved.

Using the rounded centre errors gives **100 × (1 − 3.11 / 8.49) = 63.37%**.

```python
print(round(100 * (1 - 3.11 / 8.49), 2))
```

Run this example from the publication repository root to reproduce the dimensional metrics from the raw table.

```python
import csv
from statistics import mean
with open("Evaluation/dimensions.csv", encoding="utf-8-sig") as f:
    rows = list(csv.DictReader(f))
assert len(rows) == 37
for field in ("original_mm", "refined_mm"):
    errors = [abs(float(r[field])-float(r["reference_mm"])) for r in rows]
    worst = rows[errors.index(max(errors))]
    print(field, mean(errors), max(errors), worst["part"], worst["quantity"])
```

### Limitations and a delivery failure

Refinement and evaluation shared the same development scene and one resumed simulation. Registration used wall geometry. The east wall's 95th-percentile residual of about 376 mm prevents extrapolating component accuracy to the entire building. Flow direction, downstream piping and hardware operation remain unverified. A useful next test would use an unseen layout with independently labelled assets.

**Recorded failure during offline replay.** An IFC file existed despite the FAILED status. Python rejected byte 0xb7 while decoding line 25 of deliver.py as UTF-8. We isolated the delivery stage for diagnosis. The message alone cannot establish the original encoding. Inspect the character in the source encoding, save correctly as UTF-8, check with `python -m py_compile deliver.py`, replay the pipeline and verify both terminal status and the final report.

**Replay.** In the publication repository, [replay.py](replay.py) creates a fresh temporary directory under .work and reconstructs the expected layout. Keep onboard.zip intact because the replay checks its digest. [charts.py](charts.py) regenerates figures from archived data. Neither script performs a fresh live mission.

## 11. Building the Blender scene and animating Go2

| Stage | Goal or problem | Implementation | Check when repeating |
|---|---|---|---|
| 1. Hall | Preserve the hall and scale. | 221 visual parts, 25,212 vertices and 46,302 faces. Footprint 30 × 20 m, vertical extent −0.2 to 9 m. | Check floor and walls. Avoid overlapping visual and collision surfaces. |
| 2. Robot | A static model lacked independent knee motion. | Eight mesh sources, 187,123 triangles and a hierarchy of 12 joints across four legs. | Rotate one knee and confirm the torso stays fixed. |
| 3. Lighting and materials | The editing viewport looked flat. | Configure materials and area lighting in Cycles. | Render one fixed frame with F12. |
| 3.1. Realism | Low contrast made floor, shell and walls look similar. | Adjust reflection and roughness, distinguish exposed shaft metal from paint, use 13 material presets and 16 area lights totalling 5,466 W of configured power. | Compare plate legibility, foot shadows and body reflections from a fixed camera. |
| 4. Trajectory | Two captures with an unmeasured gap | 5,242 and 527 rows, motion compressed up to sixfold, 1,996 frames at 24 fps. | A at 1604, continuation at 1690, B at 1730 and C at 1925. The presentation extends beyond the last telemetry. |
| 5. Walking | Body motion lacked natural steps. | Inverse kinematics with a swing arc reaching about 43 mm. | Check for foot sliding during stance. |
| 5.1. Heading and camera | Go2 appeared to travel backwards and filled the frame. | Check signed displacement relative to the head and create Rear and WholeHall views. | Verify heading from above before checking the rear camera. |

### Two problems that looked similar in the viewport

**Reverse motion.** We projected displacement onto the forward and lateral body axes. For a step outside the allowed region, we selected the closest presentation step with nonnegative forward motion and a maximum lateral-to-forward ratio of 0.55. A 10 mm forward and 20 mm lateral step became approximately 16.12 and 8.87 mm. This edit belongs to the film. We excluded the adjusted path from navigation evaluation.

**Leg angles.** For two 0.213 m links, a 0.0955 m hip offset and a left-side target of (0, 0.0955, −0.237292) m, the hip, thigh and knee angles are approximately (0, 0.98, −1.96) radians. A planar distance greater than 0.426 m is unreachable. Clamping the inverse cosine argument cannot make an impossible target reachable.

| Question during production | Resolution |
|---|---|
| Where did the scene go? | Hover over the viewport and press Home or choose View → Frame All. Check Local View and collection visibility if the hall remains hidden. |
| How do I pan and orbit? | Shift and middle mouse to pan, middle mouse alone to orbit, wheel to zoom. |
| What if the keyboard has no number pad? | Use View → Cameras → Active Camera for Numpad 0 and View → Frame Selected to focus. |
| How do I recover after closing Blender? | File → Open Recent or Recover → Auto Save. Check the stage name before overwriting. |
| Will the film look like the grey viewport? | Judge quality from a test render. Solid mode also shows camera and tool overlays. |

[Trajectory](Simulation%20Blender/blender_trajectory/) · [Gait code](Simulation%20Blender/blender_walk/gait.py) · [Corrected motion](Simulation%20Blender/blender_forward/)

## 12. Sensor visualisation and the 8.4 edit

![Mission overview](https://raw.githubusercontent.com/Mojgan-arch/Robotic-Inspection-VLM-Scan-to-BIM/main/Simulation%20Blender/mission.png)

| Review comment | Diagnosis | Design response |
|---|---|---|
| The camera hugged the robot and clipped the pump. | Framing favoured the torso over the space ahead. | Move back and use an oblique angle showing the floor, pump base, route and robot. |
| Viewers could not identify the VLM sequence. | The model name was buried in a status panel. | Show VLM from frame 1 and separate the decision from the camera image. |
| The upper-right image lacked context. | The D455 inset had no clear attribution. | Label the onboard camera and station letter. |
| The arrow pointed at the robot's rear. | Its endpoint did not follow the projected sensor mount. | Project the mount into the oblique A and C views. Use a label in B because the robot is tiny at hall scale. |
| The text was first oversized and then too small. | Text and scene competed for space. | Review an intermediate size before full rendering. |
| LiDAR points looked faint, then slightly too large. | Low contrast against the bright floor | Increase contrast and slightly reduce diameter while retaining plate legibility. |
| The reconstruction transition was unclear. | Showing the pump alone did not identify the stage. | Introduce SCAN TO BIM at frame 769, exactly 32 seconds in, then show the cloud, fitting, components and IFC. |
| The displayed subset could be mistaken for all input points. | The film shows 16,521 selected samples. | Frames 1081–1152 compare the subset with eleven meshes for three seconds without changing IFC coordinates. |

Stages 6 and 7 supplied the evidence and reconstruction scenes. Stage 8 shortened travel through cuts. Version 8.1 rendered successfully, but review exposed poor environmental visibility. Wider shots followed, then the final 8.4 graphics. The edit makes no claim of measured motion during the gap after A.

**Pre-render checks.** Seven laptop checks included synthetic encoding, projection and centroid tests. No sampled building sightline was blocked among 1,800 tested segments. The mount projected inside the image across 144 A/C frames. These tests cannot guarantee rendered visibility or exact calibration. Review frames 553, 651, 747, 816 and 1093.

## 13. Rendering on the lab workstation

| Event | Diagnosis and response |
|---|---|
| Should the ZIP be extracted? | Extract scripts at the expected directory level. A nested duplicate folder changes relative paths. |
| Should the previous Blender window be closed? | Save changes first. Closing unused windows can free memory for the background job. |
| Missing executable on PATH: ffmpeg | Check ffmpeg, ffprobe and libx264 support in the same terminal. Switching terminals alone does not establish the cause. |
| HIPEW warning | The same log showed DEVICE OPTIX, an RTX 5070 Ti and advancing frames. Rendering continued. |
| The terminal appeared to have closed. | The frame counter later progressed from 938 to 1152, followed by FILM READY. Avoid starting a duplicate job. |
| partial.png files appeared. | These are intermediate saves. A temporary file alone does not indicate completion. |
| A revised design needed a new render. | Resume only identical jobs with unchanged inputs. Reusing an earlier frame cache can mix overlay versions. |

Run these checks and the preview in the prepared lab environment. Start the final render only after reviewing the preview.

```bash
cd "$HOME/projects/GitHub_Robotic_VLM/blender/08_4_film"
command -v blender ffmpeg ffprobe
ffmpeg -encoders | grep libx264
df -h .
bash run.sh preview
# After preview approval, check for duplicate jobs before starting
bash run.sh final
```

| Output | Specification |
|---|---|
| Preview | 15 frames at 960 × 540 and 8 samples |
| Main render | 1920 × 1080, up to 96 samples, denoising and 1,152 frames |
| Master copy (archived separately) | H.264, CRF 16 |
| [Publication copy](Simulation%20Blender/P01_GitHub.mp4) | 1280 × 720, CRF 21, average 24 fps, 48 seconds |

[Rendering guide](Simulation%20Blender/blender_film/README.md) · [Gazebo and RViz recording](Simulation%20Rviz_Gazebo/Go2_Gazebo_RViz.mp4)

## 14. GitHub publication and privacy

| Issue | Decision | Rationale and outcome |
|---|---|---|
| Go2 was unfamiliar to some readers. | Name the repository Robotic-Inspection-VLM-Scan-to-BIM. | State the research topic in the name and explain the quadruped model in the text. |
| The landing page felt crowded. | Add VLM beside the full term, reduce title size, remove the timeline and use a technology table. | Explain each tool's role. |
| Readers needed context for P-01. | Introduce the four labelled pumps before the mission. | Connect the target, plate reading and reconstructed model. |
| Viewers might assume the whole project was animated. | Rename Blender to Simulation Blender and Simulation to Simulation Rviz_Gazebo. | Separate the two workflows and update links containing spaces and code paths. |
| Plain MP4 links did not produce the desired player. | Put each GitHub attachment URL on its own line in vertically stacked sections. | The owner confirmed playback of both videos. |
| Results made the overview too long. | Move simulation results into DETAILS.md beside the README. | Keep this project record separate from the public evidence page. |
| Saving topics failed. | Remove redundant or overly general items to meet the 20-topic limit. | The interface accepted the list. Removing one of six profile pins leaves the repository intact. |
| Social preview | Omit ROS 2 from the cover and emphasise VLM and SCAN TO BIM on a 2:1 image. | Show the robot, pump, points and model together. |

**Git workflow.** We created an empty private repository. The local publication package lived under outputs/github. Untracked files and No commits yet indicated that no snapshot existed. After setting origin and checking author details, we committed the initial package, added videos and reorganised folders. A clean working tree only describes local changes.

**Privacy incident.** Both author and committer addresses needed correction in three earlier commits. We configured the account-specific noreply address, created a recovery bundle containing 587 objects and checked it with git bundle verify. Rewriting three commits corrected six email fields. Files, dates and messages stayed unchanged, but identifiers changed. The resulting divergence of three commits on each side was expected. An automatic merge could have restored the old history.

After synchronisation, the local and remote main branches matched. The owner published the existing repository. Keep recovery bundles private because old commits may still contain personal addresses.

[Public repository](https://github.com/Mojgan-arch/Robotic-Inspection-VLM-Scan-to-BIM) · [File index](FILE_INDEX.md)

## 15. External drive migration and long-term storage

| Copy | Recorded evidence | Decision |
|---|---|---|
| Laptop | Internal storage was low. The original project path was unavailable when the record was prepared. | Resume from the external project root using the local guide. |
| External copy | At migration, SHA-256 matched 9,504 project files plus two additional files totalling 39,435,324,165 bytes. Both repositories passed git fsck. | This historical check excludes later additions such as this record. |
| Small lab archive | Lab_External_Backups contained Go2_Final_Lab_Backup_20261225_183116.zip at 99,584,168 bytes and P01_Master.mp4. | part00 through part09 are transfer pieces of that archive. The part06 fragment is distinct from full backup 06. |
| Full lab backup | The 7.3 GiB project included about 6.8 GiB of Blender work. The lab reported a 7.1 GiB archive with 11 scenes and 6 videos. | Lab verification succeeded. The full archive was absent from the personal backup folder during review. |
| Cloud storage | Google Drive was full. | Use direct disk transfer. Two folders on one disk share the same risk of disk failure. |

Reported lab location and filename

```text
Backup_06_Final_Complete/
Backup_06_Full_Project_20261227_184946.tar.gz
```

Keep the archive, .sha256 checksum and .files.txt manifest together. Run the following in their directory on Linux.

```bash
a=Backup_06_Full_Project_20261227_184946.tar.gz
sha256sum -c "$a.sha256"
tar -tzf "$a" | grep -Ei '\.(blend|mp4)$'
```

Check externally stored Ollama weights and system dependencies separately. If the drive letter changes, update the path. Rebuild virtual environments tied to the previous location from project dependency files. A new session can resume work from the project directory and handover guide.

## 16. What the evidence supports and what to test next

| Supported finding | Unresolved claim | Next test |
|---|---|---|
| Pump identification succeeded in a resumed mission. | Continuous operation through every stop | Record multiple complete missions, failures and recovery rates. |
| Combining visual methods improved coverage. | Agreement on all six parts | Freeze acceptance rules before inspecting new observations. |
| Five internal connections matched. | Flow direction and external network continuity | Compare with facility records and independently inspect ports. |
| Mean absolute dimensional error was 2.84 mm. | Every size falls within 10 mm | Report the worst case and recheck casing foot width. |
| The film explains the process. | Every frame represents a measured pose or live inference | Display event ID, sensor time and edit time together. |
| The migration copy was checked at transfer. | All dependencies and the full lab archive are present | Restore from a second copy and test independent replay. |

### Appendix A. Evidence and documentation

- [File index](FILE_INDEX.md) · [Mathematical methods](MATH_EXPLANATION.md) · [Code walkthrough](CODE_WALKTHROUGH.md)
- [Robot acquisition](Robotics/README.md) · [Visual decisions](VLM/README.md) · [Reconstruction](Scan-to-BIM/README.md) · [Evaluation](Evaluation/README.md)
- [Gazebo and RViz](Simulation%20Rviz_Gazebo/README.md) · [Blender replay](Simulation%20Blender/README.md)

### Appendix B. All dimensional measurements

Values are in millimetres, shown to three decimal places. Part and quantity names match the CSV so each row can be traced to its source. Absolute errors were calculated before rounding.

| Row | Part | Quantity | Reference | Original | Refined | Final absolute error |
|---:|---|---|---:|---:|---:|---:|
| 1 | base | x | 2600.000 | 2590.493 | 2590.493 | 9.507 |
| 2 | base | y | 1000.000 | 996.667 | 996.667 | 3.333 |
| 3 | base | height | 160.000 | 160.307 | 160.307 | 0.307 |
| 4 | drive_foot | x | 900.000 | 899.184 | 899.184 | 0.816 |
| 5 | drive_foot | y | 500.000 | 495.040 | 495.040 | 4.960 |
| 6 | drive_foot | height | 260.000 | 260.771 | 260.771 | 0.771 |
| 7 | drive_saddle | x | 900.000 | 903.302 | 903.302 | 3.302 |
| 8 | drive_saddle | y | 360.000 | 356.022 | 356.022 | 3.978 |
| 9 | drive_saddle | height | 100.000 | 139.212 | 99.803 | 0.197 |
| 10 | drive_housing | length | 1120.000 | 1116.910 | 1116.910 | 3.090 |
| 11 | drive_housing | diameter | 600.000 | 599.275 | 599.275 | 0.725 |
| 12 | shaft_candidate | length | 320.000 | 320.312 | 320.312 | 0.312 |
| 13 | shaft_candidate | diameter | 180.000 | 179.331 | 179.331 | 0.669 |
| 14 | pump_casing | length | 500.000 | 499.398 | 499.398 | 0.602 |
| 15 | pump_casing | diameter | 880.000 | 879.241 | 879.241 | 0.759 |
| 16 | casing_foot | x | 420.000 | 420.655 | 420.655 | 0.655 |
| 17 | casing_foot | y | 400.000 | 385.648 | 385.648 | 14.352 |
| 18 | casing_foot | height | 220.000 | 245.283 | 219.938 | 0.062 |
| 19 | side_neck | length | 340.000 | 339.204 | 339.204 | 0.796 |
| 20 | side_neck | diameter | 240.000 | 239.333 | 239.333 | 0.667 |
| 21 | side_rim | length | 80.000 | 79.007 | 79.007 | 0.993 |
| 22 | side_rim | diameter | 380.000 | 379.254 | 379.254 | 0.746 |
| 23 | upper_neck | length | 120.000 | 115.008 | 115.008 | 4.992 |
| 24 | upper_neck | diameter | 200.000 | 197.819 | 197.819 | 2.181 |
| 25 | upper_rim | length | 60.000 | 60.158 | 60.158 | 0.158 |
| 26 | upper_rim | diameter | 340.000 | 339.252 | 339.252 | 0.748 |
| 27 | P-01-Flange | length | 80.000 | 90.000 | 90.000 | 10.000 |
| 28 | P-01-Flange | diameter | 380.000 | 379.189 | 379.189 | 0.811 |
| 29 | P-01-Reducer | length | 400.000 | 390.000 | 390.000 | 10.000 |
| 30 | P-01-Reducer | near_OD | 240.000 | 240.296 | 240.296 | 0.296 |
| 31 | P-01-Reducer | far_OD | 300.000 | 297.820 | 297.820 | 2.180 |
| 32 | P-01-Tail | length | 320.000 | 370.000 | 315.440 | 4.560 |
| 33 | P-01-Tail | diameter | 300.000 | 297.820 | 297.820 | 2.180 |
| 34 | D-P-01-Flange | length | 80.000 | 80.000 | 80.000 | 0.000 |
| 35 | D-P-01-Flange | diameter | 340.000 | 340.007 | 340.007 | 0.007 |
| 36 | D-P-01-Stub | length | 200.000 | 190.000 | 190.000 | 10.000 |
| 37 | D-P-01-Stub | diameter | 200.000 | 194.679 | 194.679 | 5.321 |
