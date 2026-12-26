## Autonomous Robotic Inspection using Vision-Language Models (VLM) and Scan-to-BIM

A simulated Unitree Go2 searches an industrial pump hall, identifies **P-01** from its equipment plate and captures the pump from three positions. The pipeline combines the images and depth measurements to reconstruct the pump, its supports and nearby pipe connections as an **IFC4 model**.

One observation was ambiguous. The robot retained that capture after an odometry interruption, then collected two more views. Both confirmed the asset identity. Geometry refinement reduced the mean absolute error across 37 dimensions from **5.80 to 2.84 mm** in this scene.

[Robot navigation](Robotics/) · [VLM inspection](VLM/) · [Scan-to-BIM](Scan-to-BIM/) · [Results and data](Evaluation/) · [Download IFC4](Scan-to-BIM/P01.ifc)

## Mission Video

<!-- mission-media -->
[![Go2 approaching P-01 in the simulated pump hall](Blender/mission.png)](Blender/P01_GitHub.mp4)

**[Watch the mission film](Blender/P01_GitHub.mp4)** · 48 seconds · 720p · MP4
<!-- /mission-media -->

*Blender reconstruction of the Gazebo mission. The replay shows recorded decisions and edited motion. The inspection images below come from the simulated onboard camera.*

## 1. Go2 navigation and sensor capture

- **Locomotion.** The quadruped follows the aisle beside the stairs. The controller checks scan clearance, odometry freshness and body tilt before continuing.
- **Navigation.** Qwen3-VL selects from candidate moves generated with local geometry. The controller can cancel a proposal when a sensor check fails.
- **Recovery.** Stale odometry interrupted the run after A. The resumed session retained A and captured B and C. The 44 logged decisions include three obstacle outcomes.

| Estimated route and recovery | LiDAR observations |
|:---:|:---:|
| [![Edited odometry in hall coordinates](Robotics/route.svg)](Robotics/route.svg) | [![Velodyne returns per stop](Robotics/returns.svg)](Robotics/returns.svg) |

The path uses edited odometry and omits the gap between sessions. The chart counts recorded LiDAR returns within eight metres. The pump surfaces are fitted separately from D455 depth. [Inspect the navigation policy](Robotics/scan_bim_bringup/mission01/inspection_v3_1/navigation/) · [Recovery logic](Robotics/scan_bim_bringup/mission01/inspection_resume/) · [Decision log](Blender/blender_film/evidence.json)

## 2. Vision-language inspection

The local model reads the plate three times per image. A view needs two matching reads and no conflicting identity. Two distinct images must then agree on P-01, with at least 35 cm of camera separation and at most 30 cm disagreement between pedestal estimates.

| A · initial capture | B · resumed | C · resumed |
|:---:|:---:|:---:|
| ![Camera A](VLM/view_A.png) | ![Camera B](VLM/view_B.png) | ![Camera C](VLM/view_C.png) |
| Inconclusive | P-01 | P-01 |

![P-01 readings from three trials per image](VLM/votes.svg)

**Why keep A?** Its plate reading alone was insufficient, but it captured the straight pipe run needed to estimate the bend. The inspection gate also checked visual and geometric support for six groups: base, casing, drive housing, shaft or coupling candidate, side connector and upper connector.

[Inspection decision and evidence](VLM/inspection.json) · [Component verification](VLM/component_grounding/) · [Identity checks](VLM/robust_identity/)

## 3. Scan-to-BIM reconstruction

The pipeline registers the RGB-D views, groups surface samples and fits boxes, cylinders and connection profiles. It places the assembly in the hall using wall controls and writes an IFC pump with six component proxies, three fittings and two pipe segments.

| Hall registration | Pipe profiles |
|:---:|:---:|
| [![Registered hall plan](Scan-to-BIM/plan.svg)](Scan-to-BIM/plan.svg) | [![Observed and fitted radii](Scan-to-BIM/sections.svg)](Scan-to-BIM/sections.svg) |

[Point cloud to solids](Scan-to-BIM/scan_to_bim/) · [Pipe reconstruction](Scan-to-BIM/pipe_reconstruction/) · [Refinement method](Scan-to-BIM/geometry_refinement/)

## Simulation results

![Before and after geometry refinement](Evaluation/errors.svg)

| Measurement | Before | After | Reduction |
|---|---:|---:|---:|
| Centre RMSE · 16 solids | 8.49 mm | 3.11 mm | 63.4% |
| Dimension MAE · 37 sizes | 5.80 mm | 2.84 mm | 51.1% |
| Largest dimension error | 50.00 mm | 14.35 mm | 71.3% |

All five internal connections matched as undirected pairs. The largest remaining dimension error was the casing foot width. The inspection returned **TAG_MATCH** and **COMPLETE** under the simulation rules. Formal approval remains false.

[All 37 measurements](Evaluation/dimensions.csv) · [Machine-readable results](Evaluation/results.json) · [Ablation and reliability](Evaluation/)

## Technologies

| Technology | Version or configuration | Role in the project |
|---|---|---|
| [Unitree Go2](Robotics/robots/unitree_go2/) | Simulated quadruped with four legs and 12 joints, three per leg (hip, thigh and calf). Quad-Kinematics revision `3f25da7` | Carries the simulated sensors through the pump hall. The controller checks body tilt, clearance and odometry before moving. |
| ROS 2 | Jazzy on Ubuntu 24.04.4 | Connects the navigation policy to velocity commands, sensor streams and scan odometry. |
| Gazebo Sim | 8.11.0 | Simulates the robot, three tanks and four pump sets in a 30 m by 20 m hall. |
| Velodyne LiDAR | Simulated 3D scanner, 8 m display range | Provides point clouds for obstacle checks. The replay shows 6,100, 6,125 and 6,187 returns at A, B and C. |
| D455 RGB-D | Simulated camera, 640 by 480 pixel captures | Supplies plate images and depth samples for three-view pump reconstruction. |
| [Qwen3-VL](Robotics/scan_bim_bringup/mission01/inspection_v3_1/) | `qwen3-vl:4b-instruct` and `qwen3-vl:4b` | The instruction model proposes moves. The base tag handles plate transcription and visual review. |
| Ollama | Local model server, port 11542 | Runs both models during inspection. Offline replay uses the recorded decisions. |
| Python | 3.12.10 | Runs the offline reconstruction, benchmark and chart scripts. |
| NumPy | 2.5.5 | Transforms 3D points, groups samples into 1 cm cells and computes geometric errors. |
| IfcOpenShell | 0.9.0.post1, IFC4 schema | Writes the pump components, fittings and pipe segments and reads the models for comparison. |
| Blender | 5.3.1, Cycles with NVIDIA OptiX | Recreates the robot gait and overlays recorded decisions, LiDAR scans and reconstruction stages. |
| FFmpeg | H.264 via `libx264`, MP4 | Encodes the 1,152 rendered frames at 1280 by 720 pixels and 24 fps. |

The Python package versions describe the laptop replay. The simulation and rendering settings come from the lab. Exact Ollama and FFmpeg releases were not recorded.

## Installation and reproducibility

Use Python 3.12 in a virtual environment. From the repository root run

~~~bash
python -m pip install -r requirements.txt
python replay.py
python charts.py
~~~

The offline replay uses the [original capture archive](Robotics/onboard.zip) and its recorded inspection decision. It rebuilds and checks the IFC without a running simulator, model server or robot. Open the index.html printed after FINISHED. Each run has a separate folder under .work. The charts read the archived benchmark.

[Simulation assets](Simulation/) · [Film production](Blender/) · [Code walkthrough](CODE_WALKTHROUGH.md) · [Mathematics](MATH_EXPLANATION.md)

## Limitations

This development benchmark uses one resumed simulation. The same scene informed refinement and evaluation. Wall geometry supplied registration controls. The east wall band had a 376 mm 95th-percentile residual, so the component errors should not be interpreted as whole-building accuracy. Flow direction, downstream piping and hardware operation remain unverified. A useful next test would repeat acquisition in an unseen layout with independently labelled assets.

