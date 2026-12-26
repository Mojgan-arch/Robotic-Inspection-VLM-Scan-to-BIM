# Stage 6 | LiDAR and VLM visualization

Show the recorded Qwen3-VL decisions and three simulated Velodyne snapshots during the edited Go2 walk. This presentation does not run inference, command a robot or provide new inspection evidence.

## Lab playback

Extract the release beside 05_1_forward in blender/06_evidence. Run bash run.sh with Blender 5.3 and Cycles. The script selects the latest matching pair of Rear.blend and WholeHall.blend. Set VIEWS_DIR to override the source folder. Both originals remain unchanged. No ROS runtime, Ollama or large ZIP is required during playback.

After EVIDENCE READY open Replay_*/Rear_VLM.blend or WholeHall_VLM.blend. Press Space in camera view. Use F12 for rendered camera textures. Inspect Rear_164.png for navigation, Rear_1628.png for the sweep, WholeHall_1780.png for the plan view and Rear_1980.png for the recorded result. Previews are 1440 by 810. The saved files retain the original output resolution and packed images.

## Reproduction on the laptop

From the repository stage folder run python -B prepare.py ARCHIVE and python -B test_evidence.py with NumPy installed. Use the pinned lab ZIP and the earlier blender_forward and blender_trajectory outputs. Generated files under outputs/blender_evidence are evidence.json and three pairs of NPY and PNG files. Deploy those beside replay.py.

Three offline tests passed. The log contains 44 decisions, including the successful retry for 38. Actions 13, 16 and 23 have obstacle outcomes. The three recorded tags read P-01. The resumed simulation reported COMPLETE and TAG_MATCH with formal approval false. Retained points within eight metres numbered 6100, 6125 and 6187. The angular sweep is an illustration of each static cloud. Its presentation pose uses edited odometry. Material visibility, label readability and frame timing require lab review. Keep rendered frames isolated from quantitative evaluation. Next, review the handoff to BIM visualization.
