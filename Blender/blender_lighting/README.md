# Stage 3 | Photorealistic materials and lighting

Improve visual separation between coated equipment, steel, concrete and the robot while retaining the simulation layout. This is a presentation scene. Keep these renders out of the inspection benchmark and VLM input archive.

## Lab workflow

Extract the deployment ZIP to blender/03_lighting alongside 02_go2. Blender 5.3 with Cycles is the intended host. No online assets, packages, ROS session or live simulation are required.

    bash run.sh
    bash run.sh --final

The first command requests three 960 by 540 previews at 16 samples. Review them before requesting 1920 by 1080 at 96 samples with the second command. Each run creates a separate Light_* folder. If several rig files exist, select one explicitly.

    HALL_GO2="../02_go2/Rig_example/Hall_Go2.blend" bash run.sh

Inspect Go2.png for foot contact and logo contrast, Pump01.png for plate visibility and Hall.png for overhead occlusion. Hall_Go2_Lit.blend opens with the robot camera active. Use F12 for rendered shading. lighting.json records presets and the transform count. Keep the original Stage 2 file.

## Validation and limits

From the repository run python -B check.py PATH_TO_LAB_ZIP with NumPy and the sibling stage sources. The laptop check matched 20 hall parts and eight unique robot meshes to 17 presets. Nine sight lines to the plate cleared building geometry. The original centre ray hit part06. The interior centre ray also cleared the hall. Photometric accuracy, plate legibility and Blender execution remain unverified. These are artistic surface and power estimates. The robot accent lights stay at the start position. Review them before trajectory playback.
