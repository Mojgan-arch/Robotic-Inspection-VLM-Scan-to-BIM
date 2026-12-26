# Stage 3.1 | Industrial realism

Stage 3 previews showed a bright floor, a low-contrast robot shell and uniformly orange equipment. This pass varies surface roughness and overhead power while retaining camera positions for paired comparisons. It uses procedural shaders only. Keep this synthetic presentation separate from VLM evidence, survey geometry and evaluation.

## Lab execution

Extract beside 03_lighting in blender/03_1_realism. Run with Blender 5.3 and Cycles on the lab computer. No ROS, plugins or texture downloads are needed.

    bash run.sh

The launcher selects the most recently modified Hall_Go2_Lit.blend in the Stage 3 Light_* folders. To select a specific source use HALL_LIT=/absolute/path/Hall_Go2_Lit.blend bash run.sh. Use bash run.sh --final only after preview review. Every run creates a new Realism_* directory. The source remains intact.

Look for REALISM READY and inspect Go2.png, Pump01.png and Hall.png beside the corresponding Stage 3 renders. Verify foot shadows, the front logo, P-01 visibility and floor line scale. Hall_Go2_Realism.blend stores the robot view. realism.json records the actual AgX look, panel powers, samples and transform count. Preview uses 960 by 540 at 24 samples. Final uses 1920 by 1080 at 128 samples.

## Evidence and limits

Run python -B check.py PATH_TO_LAB_ZIP from this stage inside the repository with the sibling hall and lighting sources. The Windows check verified 13 surface presets, 16 area powers totalling 5466 W and 4928 classified pump faces. Blender execution and visual improvement await lab review. No physical reflectance measurements are available. The rig lights stay at the start pose. Revisit them during trajectory playback.
