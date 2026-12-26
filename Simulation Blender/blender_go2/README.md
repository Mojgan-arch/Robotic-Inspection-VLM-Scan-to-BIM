# Stage 2 | Go2 rigid-link rig

This stage adds a keyframe-ready forward kinematics hierarchy to a copy of the simulated industrial hall. It uses the original lab ZIP and the Stage 1 Hall.blend. Keep visualization separate from inspection evidence.

Extract into blender/02_go2 beside 01_industrial_hall. With Data mounted, run bash run.sh from that directory. Supply an alternate Stage 1 file as the first argument if needed. Blender requires its bundled NumPy and access to both inputs. No ROS session is needed. To check the archive offline run python -B check.py PATH_TO_ZIP with NumPy installed.

Each run writes Rig_*/Hall_Go2.blend, Go2.png and rig.json. Wait for GO2 READY. Check foot contact, orientation and LiDAR alignment in the portrait. In the Outliner expand Go2 FK. Move Go2 to reposition the entire rig. Select lf_thigh, rotate around local Y with R Y Y and keyframe Rotation. Undo the trial before saving. Hip controls rotate around local X. The other prefixes are rf, lh and rh.

Laptop tests passed for eight source meshes, 187123 retained triangles across unique meshes, twelve joint limits and four grounded lower legs. Blender rendering and interactive controls await lab verification. The first travel sample supplies planar position and yaw. The stance is synthetic. The D455 is a mount marker only. Materials are placeholders. Future work includes surface finishes, trajectory replay and foot IK.
