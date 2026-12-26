# Stage 15 | VLM-guided navigation V3

The last recorded tilt stop occurred after a leftward detour. Its estimated y of 17.471 m was about 0.73 m from the initial aisle center. A scan estimate cannot establish the physical cause. V3 constrains the Instruct model to short options using the previous scan trail, current D455 image and lidar. The prior route is a hypothesis. No evaluation poses enter the policy.

Run the parent unit suite with Python and NumPy using python -B -m unittest. For ROS Jazzy and Gazebo use the parent launcher guide. Inspect choice JSON, PNG, events.log and travel.csv in the printed episode directory. A dry run records the proposal without translation. A live segment requires a fresh pose and a second clearance check after turning.

The offline suite rejected the recorded departure pose and the 1.6 m left detour in the nominal aisle example. The synthetic open-floor test reached four inspection positions using a deterministic option selector. This tests reachability only. Scan drift, obstacles below lidar height and controller lag remain possible. Next compare actual movement with logged proposals in isolated Gazebo.
