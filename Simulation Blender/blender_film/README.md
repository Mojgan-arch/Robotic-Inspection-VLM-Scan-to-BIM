# Stage 8 | Cinematic inspection film

A silent 48-second portfolio edit follows simulated Go2 navigation through the three inspection stops and ends with the recovered IFC geometry. The edit compresses transit by cuts. Sensor sweeps illustrate archived snapshots. No new inference, reference geometry or physical approval enters the film.

## Lab workflow

Extract Go2_Film_08_4.zip into ~/projects/GitHub_Robotic_VLM/blender/08_4_film. Keep the Stage 6 Rear_VLM.blend and WholeHall_VLM.blend together under ../06_evidence/Replay_*. The newest complete pair by rear file modification time wins. The latest ../07_scan_to_bim/BIM_*/P01_Reconstruction.blend supplies the insert. If absent, run.sh builds it from the embedded Stage 7 ZIP in temporary storage and copies the outputs to a new sibling BIM folder. Originals remain unchanged.

Use Ubuntu Bash, unzip, Python 3, Blender 5.3 with Cycles on PATH and, for final encoding, FFmpeg with libx264 and ffprobe. From the extracted directory run

    bash run.sh preview
    command -v ffmpeg ffprobe
    bash run.sh final

Review the preview before starting final. Check the first slate, side clearances on turns, tag readability, all three camera insets and BIM captions. The 15 preview stills are 960 x 540 at 8 samples. The final pass renders 1152 frames at 1920 x 1080 with up to 96 samples and denoising. Cycles tries OptiX, CUDA then CPU. Check DEVICE in the log. Allow several GB for PNGs. Repeat the same command after interruption with unchanged inputs. Avoid concurrent runs in the same folder.

| Output in final_* | Use |
|---|---|
| edit.json and numbered PNGs | Source and cut audit, lossless frame cache |
| P01_Master.mp4 | 1080p H.264 CRF 16 archive |
| P01_GitHub.mp4 | 720p H.264 CRF 21 web copy |

Both files use 24 fps and fast start. Size depends on content. No upload is performed. Three offline tests passed including five synthetic 1080p frames encoded and probed at both sizes. Lab render time, visual quality, file size and continuous camera clearance remain unmeasured. Next inspect the complete motion before publishing. Label the film as an edited simulation.


## Historical changes through 8.3 (superseded by 8.4 below)

## Revision 8.1 | Rear framing

Lab stills showed clipped feet during turning and approach and overlap with the scan panel. The revised 19 mm view increases setback and aims lower. The preview adds frames 431, 528 and 713. Run python3 -B -m unittest discover to include the new overlay check. Four offline tests passed. Check for nearby walls and foot clearance in Blender before committing to the full render.


## Revision 8.2 | Keep the pump in view

The submitted 8.1 movie frame at 21 seconds showed the plate and only a fraction of the pump. The earlier rear view aimed at the floor near the chassis. The new travelling camera follows the aisle, then switches to a three-quarter view of both subjects independent of robot yaw. It retains the original HUD, scan positions, WholeHall, BIM and edit timing.

Run bash run.sh preview from 08_4_film. The 16 new stills concentrate on changed shots. Compare 0505.png at 21 seconds, 0518.png at recorded pose 1593, 0553.png during A and 0747.png during C. Review obstacles and leg visibility before bash run.sh final. Keep ../08_1_film and its original final_* folder. With identical blend inputs and matching edit.json the script copies up to 648 unchanged PNGs and renders 504 new frames. Otherwise it renders missing frames normally. Allow space for another full sequence.

The local projection check covers all 504 changed poses using walk.csv XY from Stage 5.1. The assumed pump envelope spans roughly 26 to 28 percent of image width in the inspection shots. This estimate excludes overhead piping. The test checks framing, without evaluating wall occlusion, rendered motion or text contrast. Review those in Blender. No reference geometry is passed to the estimator.


## Revision 8.3 | Environmental views

Use the lab workflow above and keep the original 08_1_film cache. The Gazebo references guide composition only. Follow now travels at 0.69 m above the floor, off the robot axis. Turn uses a wider view along the aisle. Both place the decision panel on the right to open the stair side. Approach and A use a high oblique view, and C moves closer. Review 0144, 0370, 0505, 0553 and 0747 before final production. The previous 8.2 coordinates and projected spans are historical.

For an optional laptop check, run python -B src/scan_bim/blender_film/sightlines.py ARCHIVE from the repository with NumPy, the sibling blender_hall module and the pinned lab ZIP. Across 504 changed frames, 1800 sampled rays produced zero intersections with the static building before reaching the chosen targets. This presentation check does not evaluate reconstruction accuracy. It cannot certify full silhouettes, animated overlays or camera motion. The lab preview remains necessary.


## 8.4 | Front camera, VLM and scan-to-BIM

Run bash run.sh preview and bash run.sh final in 08_4_film. Preview is optional. Every scene has new graphics, so use a fresh render. Only completed frames from the identical 8.4 job can be resumed. The final_* folder contains both MP4s and edit.json. No changes to the earlier blend files are required.

The VLM heading begins at frame 1. Captures A and C use oblique views and a pointer to the rig mount. B retains the overview with a labelled D455 image because the mount is tiny at hall scale. The overlay uses recorded decisions from evidence.json and packed simulation images. The pointer describes the camera location, without implying live inference. LiDAR markers are illustrative. SCAN TO BIM starts at frame 769. Frames 1081-1152 compare the displayed cloud subset with the eleven IFC meshes. Display transforms leave the actual IFC unchanged.

Seven laptop checks passed, including synthetic encoding, projection and centroid tests. The sampled building sightline test returned zero blocked segments among 1800. Across 144 A/C capture frames the camera was in the front half-space and the mount projected inside the image. These checks do not test rendered visibility or exact sensor calibration. Review 0553, 0651, 0747, 0816 and 1093 in Blender before publishing. The approved artwork guides styling. The scene uses the actual project assets. Earlier cache reuse and camera descriptions are historical.
