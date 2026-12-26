# Full hall collision checks

Run check_hall.py on the Ubuntu workstation in /home/tidop/projects/GitHub_Robotic_VLM/hall_v07_fixed with Python 3 and the Gazebo Sim CLI. The script requires the corrected full hall_v07.sdf and its meshes. It uses no ROS nodes or real vehicles.

```bash
cd /home/tidop/projects/GitHub_Robotic_VLM/hall_v07_fixed
python3 -B check_hall.py
```

The check first validates the SDF. Seven independent headless servers run successively on private Gazebo Transport partitions. A temporary copy changes gravity to probe each surface normal. The full scene stays unchanged. Two position samples per probe check response and stability. A free control must move over four metres. Screen output gives the world position, maximum error and verdict. An exception means the run is incomplete.

Offline triangle ray checks confirmed the intended first hit at 0.55 m for eleven paths. A sample CLI response passed the parser. Robot contact remains unverified. A passing run covers these points only. It does not measure friction, restitution, joints or walking. Inspect the complete world independently before robot integration.

References: [Gazebo model command](https://gazebosim.org/api/sim/8/model_command.html).

### Open roof inspection view

Place hall_v07_open.sdf alongside hall_v07.sdf in /home/tidop/projects/GitHub_Robotic_VLM/hall_v07_fixed and run gz sdf -k hall_v07_open.sdf && gz sim -r hall_v07_open.sdf there. Offline XML inspection found 20 visuals and 21 collisions. Lab screenshots show the complete exterior and the open view with visible beams, walls and equipment. Use the complete world for sensor acquisition because the roof visual is absent.

The first lab run reported Pose unavailable because the CLI separated coordinates with spaces. Offline replay of the displayed control pose and a pipe-separated fixture passed after the parser correction. The lab rerun succeeded.

### Lab collision results on 2026-12-18

The supplied Ubuntu log for hall_v07.sdf reports Valid and ALL PROBES PASSED. Seven free controls traveled 7.35 to 8.21 m. Maximum errors in metres at printed precision were 0.0005 for the obstacle, 0.0002 for the ramp and 0.0000 for the floor, deck, landing, step, roof and four walls. The open view was not separately probed.
