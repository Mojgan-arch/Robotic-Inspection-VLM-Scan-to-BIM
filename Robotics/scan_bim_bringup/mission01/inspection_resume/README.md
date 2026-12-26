# Odometry recovery and inspection resume

This Gazebo-only extension continues guided_20261223_170637 after a stale odometry stop at turn_32. It requires the original onboard.zip under outputs/robotics/unitree_go2, its original active_m01 launcher, uninterrupted mapping and simulation, ROS Jazzy, NumPy, the sibling inspection_v3_1 package and both existing local Ollama models. Never use on hardware or after reset. The original archive is read only.

## Lab execution

Extract inspection_resume beside inspection_v3_1 under mission01. Leave the model, simulation, mapping and RViz running. With the robot stationary and no other driver, use terminal five inside inspection_resume.

~~~bash
bash resume.sh dry
~~~

Dry sends only zero velocities. Review RESUME READY, measured offsets, the camera decision and DRY_NO_MOTION. Stop on any failure, unexpected pose or simulator restart. Only after a satisfactory check in the same isolated simulation run bash resume.sh live and type SIM. Ctrl+C interrupts. Live repeats all startup checks. A fresh proposal can differ. The policy may stop before receiving both views.

The Transfer line gives outputs/robotics/unitree_go2/resume_<unique>/guided_20261223_170637/onboard.zip. Check for scan_A, scan_B and scan_C NPZ files and status.json. An archive can also contain a partial attempt. The original A and episode ID are retained with resume.json linking the source. Never count this continuation as a new independent navigation run.

## Evidence and limits

The last archived command at 757.145 s was a turn. Later nominal topic rates do not explain the earlier interruption. Five offline tests passed including exact preservation of A and simulated sensor faults. A separate mocked CHECK sequence produced B then C and a readable bundle. It did not test locomotion, camera visibility or ROS timing. Live continuity after a long pause remains unverified. A launcher timestamp and pose checks cannot prove the simulator was never reset. Future runs should persist the original transform and a simulation session identifier.
