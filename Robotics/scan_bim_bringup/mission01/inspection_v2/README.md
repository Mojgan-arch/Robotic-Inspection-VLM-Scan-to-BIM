# Closed-loop autonomous inspection V2

The lab recorded three length-limited replies on choice 14. A separate Instruct replay completed three replies. V2 uses qwen3-vl:4b-instruct for motion decisions and qwen3-vl:4b for blind plate reading and joint visual assessment. It requires the existing tagged hall, stock Go2 controller, ROS Jazzy, Gazebo, NumPy, Ollama and a previous scan-odometry trail. The remembered landmark is a hypothesis. No evaluation poses or observer cameras drive decisions.

## Laptop

From this source directory use the project environment to run python -B -m unittest and python -B pack_guided.py. The packer reads outputs/vlm/spatial_memory/memory.json and outputs/vlm/active_perception/hall_v07_tagged.sdf. It includes shared modules in outputs/vlm/inspection_v2/inspection_v2.zip. Run python -B regression.py only with the original onboard.zip and onboard_20261222_024105.zip in Downloads/Telegram Desktop. The first archive is the wall run with choice_07.png. The regression decoder assumes the original unfiltered single-block RGB PNGs.

## Lab only

Extract inspection_v2 under ros2_ws/src/scan_bim_bringup/mission01. Stop old ROS and Gazebo sessions. Use isolated simulation only. Verify the Data volume is mounted before starting the existing local server. In five fresh terminals under inspection_v2 run in order, waiting for each service. Skip model when already listening on 127.0.0.1 port 11542.

~~~bash
bash guided.sh model
bash guided.sh start
bash guided.sh mapping
bash guided.sh view
bash guided.sh dry
~~~

Wait for stable standing and scan odometry. Dry sends stop commands only. After DRY_NO_MOTION inspect the decision. In terminal five use bash guided.sh live and type SIM only at the nominal spawn. Ctrl+C interrupts. Green represents one local translation. LOOK and CHECK need no green line.

## Outputs and limits

Read the printed output folder under outputs/robotics/unitree_go2/guided_TIMESTAMP. onboard.zip contains observations, travel.csv, events.log and saved JSON. Each recorded decision includes model, options, completion reason, token counts and total_duration in nanoseconds when returned by Ollama. On normal finish see status.json and, when usable geometry exists, report.json. TAG_MATCH verifies two views. COMPLETE requires three images and supported visual coverage. A conflicting label requires HUMAN_REVIEW. Missing views or incomplete assessment require REINSPECT. These results concern simulated visual coverage only.

Nineteen V2 unit tests passed. The tuned texture filter flagged choice 07 alone among eight archived navigation images. Three stored inspection views produced TAG_MATCH and COMPLETE when replaying saved labels and assessment with recomputed geometry. These are development samples. Next validate live completion, false stops on plain floors, odometry drift and missed textured walls across independent runs.

## V2 sensor readiness

The dry run guided_20261222_142628 stopped before preflight. Run bash guided.sh dry with Gazebo playing and mapping active. The V2 callback waits up to 30 wall seconds for three advancing samples. WAIT reports simulation time, signed ages in milliseconds and odometry publisher count. Missing messages can reflect discovery, mapping or transport failures. Check mapping output if timestamps stall. No motion is requested while waiting. Twenty V2 tests and six driver tests passed locally. Verify on the lab simulator next.
