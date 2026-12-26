# Mission implementation

run.sh dispatches the simulator, estimator, observer and tracker in separate processes. prepare.py configure(source, gait, destination) validates a known vendor launch expression, writes an experimental YAML and launch copy, and returns implicitly. It reuses prepare_go2.adapt for TF ownership. The original gait remains on disk.

route.py holds the ordered commissioning prior. angle(x) wraps radians. projected(anchor, initial, current) returns estimated x, y and yaw. steer(pose, goal, terrain=False, face=None) returns forward speed, yaw rate and completion. The actual expression angle(anchor[2]-initial[2]) computes the orientation offset. A face command turns in place. drive.py main() checks simulation identity and runs a single sequence. read() rejects stale or invalid measurements. drive(label,target,face=None) commands Twist through CHAMP and stops on deviation or timeout. capture(label) stores sensor evidence via np.savez_compressed(dest/(label+".npz"),**out). The node does not consume simulator pose. observe.py pose(output) parses independent XYZ from Gazebo for offline review. test_mission.py uses artificial inputs. It does not emulate dynamics.

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Swing parameter | Custom configuration | prepare.py | configure | 7-18 | YAML, CHAMP |
| Heading and speed | Custom | route.py | steer | 17-29 | math |
| Planar frame alignment | Custom | route.py | projected | 32-36 | math |
| Sensor checks and deviation | Custom | drive.py | read, drive | 67-133 | rclpy, NumPy |
| Timestamp association | Custom | drive.py | capture | 134-176 | TF2, sensor_msgs_py |
| Independent height change | Custom evaluation | observe.py | main | 14-38 | Gazebo CLI |
| Ideal motion | Synthetic test | test_mission.py | test_kinematic | 24-33 | unittest |

## Scan callback correction

In scan_odom.py main, line 76 now uses lambda msg: latest.append(msg). Jazzy can inspect the one-argument Python callable before passing LaserScan samples. The offline check bound one argument and verified queue insertion.

### Lab publication recheck

The lab received a nav_msgs/Odometry sample after the callback change. The covariance arrays are unpopulated defaults. Use the independent mission01/observe.py height trace for offline assessment of vertical motion.

## First stair attempt

drive.py lines 56–57 open a line-buffered CSV. Line 130 records published requests, not exceptions. Line 180 assumes a fresh spawn. Compare the travel file with observe.py output independently. Neither CSV proves why a process stopped.

## Stair stop diagnostics

inspect_stop.py distances(scan) returns valid and forward counts plus two minima in metres. reason(stats, terrain, moving) returns a rejection string or an empty string. The live main samples up to 20 messages without publishing velocity. drive.py records the same checks and separates timeout reasons. The stop handler raises KeyboardInterrupt so cleanup can request zero velocity.

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Range minima | Custom | inspect_stop.py | distances | 7–12 | NumPy |
| Threshold comparison | Custom | inspect_stop.py | reason | 15–23 | Python |

### Post-stop lab evidence

The lab ran inspect_stop.py independently. The 20 clear classifications describe stationary data only. The updated drive.py calls the same functions during motion and logs the stop reason. Use a fresh simulator launch because projected resets its origin on every invocation.

## Flat diagnostic implementation

Custom launch() takes no arguments and replaces the process with ROS launch after checking stock gait and generating a temporary launch file. tilt_of(q) returns radians from an IMU quaternion. run() takes no arguments and returns None on normal completion. It verifies the launch process, ROS endpoints, fresh sensor inputs and clearance before commanding straight motion. It exits the loop at 0.25 m estimated displacement or three wall seconds and attempts eight zero commands in finally. This is a stopping trigger, not a physical distance bound. Gazebo truth stays in observe.py.

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Swing height | Stock value check | flat_check.py | launch | 15–33 | Custom validation, PyYAML, CHAMP |
| Inclination | Normalized vertical projection | flat_check.py | tilt_of | 36–40 | Custom, Python math |
| Planar distance | Complex modulus and peak guard | flat_check.py | run | 43–119 | Custom, rclpy transport |

Actual Python expressions from the measurement and control functions

```python
return math.acos(max(-1., min(1.,1-2*(q.x*q.x+q.y*q.y)/norm)))
```

```python
delta = abs(check()-initial)
```


## Extended approach and ascent attempt

Custom control(initial, current) converts scan poses (x, y, yaw) to nominal coordinates and returns pose plus (v, w, done). run() checks the isolated simulation, previews the plan, waits for Enter and streams commands with a zero-command cleanup. It returns None normally. RViz renders the two nav_msgs/Path streams using ascent.rviz. No simulator truth enters steering.

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Planar rotation | projected and steer | ascent.py | control | 9–13 | Custom route.py |
| Plan and displacement | Path publication and progress check | ascent.py | run | 16–160 | Custom with rclpy and RViz |

Actual source excerpt

    line = [(x,y),(x+4.25*math.cos(a),y+4.25*math.sin(a))]



## Preview input correction

In ascent.py line 6 imports sys. Inside run() lines 97–103, select polls sys.stdin and draw(plan,line) runs while waiting. Mocked readiness and input verified Enter, unexpected text and excessive resting tilt without ROS. The implementation map ranges above remain unchanged.

## Stationary diagnostic

Custom profile(x, y, z) consumes three equal-length vectors and returns two N by 3 arrays with independent row counts. The first contains range, bearing in degrees and height. The second contains local XYZ. main() returns None after printing scan classifications and cloud summaries. ROS supplies subscriptions and sensor_msgs_py decodes XYZ. No velocity publisher is created.

    r = np.hypot(x, y)
    angle = np.arctan2(y, x)

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Polar projection | Custom masking | step_profile.py | profile | 7–12 | NumPy |
| Sector statistics | Custom sampling and binning | step_profile.py | main | 15–53 | rclpy, sensor_msgs_py, NumPy |

## Alternative simulated ascent entry point

ascent_hold.py preserves the original approach script. Hold.wait(self, block, stamp, now) returns a Boolean wait decision or raises on a hard stop. run() uses the existing ROS stack and returns None on normal completion. Its nested check publishes zero before JSON capture, returns False while held and None for unavailable odometry. Missing ranges are encoded as null. The loop checks the pose again before motion.

    elif stamp > self.last:
        self.count += 1

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Corridor projection | Custom steering wrapper | ascent_hold.py | control | 9–13 | route.py |
| Count and deadline | Custom state transitions | ascent_hold.py | Hold | 16–40 | Python |
| Scan geometry and velocity | Custom capture and command loop | ascent_hold.py | run | 43–207 | rclpy, json |

## RViz offset persistence

The RViz Path plugin reads the nested Offset fields including Z: 0.3. The custom publisher still sends planar poses. No Python interface changes.

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Track translation | Estimated display | ascent.rviz | rviz_default_plugins/Path | 24–36 | RViz |
| Plan translation | Plan display | ascent.rviz | rviz_default_plugins/Path | 37–49 | RViz |

## Stationary profile code

Custom levels(points) turns N by 3 XYZ samples into rows of start x, end x and median z. candidate(bands) returns the first matching rise pair or None. transform(points, tr) returns rotated and translated XYZ. main() reads the latest two independent ROS streams and prints separate results, returning None. External ROS packages decode clouds and supply frame transforms.

    rises = np.diff(triple[:,2])
    gaps = triple[1:,0]-triple[:-1,1]

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Bilateral quantiles | Custom grouping | tread_check.py | levels | 6–25 | NumPy |
| Height increments | Custom candidate test | tread_check.py | candidate | 28–36 | NumPy |
| Quaternion rotation | Custom vector calculation | tread_check.py | transform | 39–43 | NumPy |
| Frame lookup | Custom read-only sampling | tread_check.py | main | 46–82 | rclpy, tf2_ros |

## Repeatable capture and replay

Custom main() reads available ROS clouds and stores finite samples and transform metadata with np.savez_compressed. replay(path) opens the archive with pickle disabled. report(key, xyz) accepts a label and an N by 3 array. All three functions print results and return None. The original tread test is unchanged.

    grid,_,_ = np.histogram2d(z[mask],x[mask], bins=(40,55),range=((-0.8,.8),(.1,2.3)))

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Side projection | Custom window and display | capture_treads.py | report | 9–20 | NumPy |
| Array selection | Custom replay | capture_treads.py | replay | 23–27 | NumPy |
| Rigid transforms | Custom capture with tread_check.transform | capture_treads.py | main | 30–83 | ROS 2, TF2 |


## Offline riser profile

Custom faces(points) consumes an N by 3 XYZ array and returns sorted center x, visible bottom and visible top rows. spacing(rows) returns median run and rise or None for insufficient or inconsistent rows. The command line loads d455_base and prints both results. No ROS command publisher is present.

    slope,pos = np.polyfit(y[wall],x[wall],1)
    diff = np.diff(rows[:,[0,2]],axis=0)

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Vertical face regression | Custom peak filtering and fit | riser_profile.py | faces | 6–28 | NumPy |
| Robust increments | Custom consistency gate | riser_profile.py | spacing | 31–38 | NumPy |

## Experimental controller overlay

terrain.sh selects the isolated environment and dispatches build, start, mapping, view, observe and test. Custom terrain_overlay.prepare(repo, stage) checks Git revision and source status before copying. patch(text, old, new) returns a replacement only for one exact match. Generated C++ changes the copied controller input and adds a Vector3 subscription. Its x, y and z fields encode front lift, rear lift and descent bias in metres. The watchdog zeros requests if either channel ages beyond 350 ms. CHAMP owns leg phase, inverse kinematics and downstream joint commands.

stair_walk.register(points, p) returns a three-vector of edge y, run and rise or None. offsets(stage,p,model) returns the three adjustments. matches(scan, cloud, p, model, pitch) returns a Boolean for guarded scan exceptions during ascent only. main() checks the graph, samples sensors, publishes Path messages and dispatches route segments. Its stop block sends zero commands on exit. test_terrain.py covers isolated Python decisions without ROS.

    first = np.median(rows[:,0]-(index-1)*run)
    remaining = p[1]-edge+np.arange(6)*run-foot

Generated C++ excerpt

    target_foot_positions[i].Z() += lift*wave*wave;

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Edge indexing | Custom registration | stair_walk.py | register | 19–36 | NumPy, riser_profile |
| Foot proximity | Custom lift envelope and ramp gain | stair_walk.py | offsets | 39–51 | NumPy |
| Ray association | Custom height and distance checks | stair_walk.py | matches | 54–81 | NumPy |
| Pose and path | Custom subscriptions and route loop | stair_walk.py | main | 84–259 | rclpy, TF2 |
| Phase interpolation | Custom pre-IK adjustment template | terrain_overlay.py | ADJUST | 28–40 | CHAMP, C++ |
| Command expiry | Custom subscription and timer templates | terrain_overlay.py | SUB, MEMBERS, GUARD | 8–27 | rclcpp |
| Version control | Custom source adaptation | terrain_overlay.py | patch, prepare | 43–66 | Git, Python |
| Build isolation | Mode dispatch | terrain.sh | build through test | 11–29 | Bash, colcon |

## Synchronized trial entry point

stair_sync.py is an alternative to stair_walk.py. The new pair_scan(scan, lidar, stamp, spin, stop) returns the nearest cached cloud after a bounded wait. rejection(scan, cloud, p, model, pitch, lag, frame) returns a reason or an empty string. matches retains the Boolean interface. The custom main loop rechecks inputs and saves raw scan ranges and angles, body-frame cloud, pose, pitch, model, frame and timestamps on rejection. test_sync.py covers late arrival, absent data after waiting, immediate pairing, frame and lag errors and inherited geometry cases.

    lag = (stamp(cloud)-stamp(scan))/1e6

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Timestamp distance | Custom bounded wait | stair_sync.py | pair_scan | 57-68 | Python |
| Geometric filtering | Custom rejection classification | stair_sync.py | matches, rejection | 71-107 | NumPy |
| Evidence capture | Custom motion loop | stair_sync.py | main | 110-316 | rclpy, NumPy |


## First-edge anticipation trial

The custom offsets(stage,p,model) changes the first front edge gap only on approach. test_sync.py tests the envelope and unchanged later examples.

    gap[0] = max(0.,gap[0]-.0425)

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| First-edge lead | Custom approach offset | stair_sync.py | offsets | 39-54 | NumPy |


## Clock and pose checks

advance(last, previous, read, clock, spin, stop, wall=time.monotonic) returns raw pose, pitch and the advancing timestamp. It invokes stop on equal time and continues processing callbacks. Exceptions reach the existing zero-command cleanup. The input freshness tests remain active.

    jump = math.dist(raw[:2],previous)

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Time ordering and displacement | Custom bounded wait | stair_sync.py | advance | 319-334 | Python math and time |


## Scan-time attitude replay

align(key, samples, stamp, initial) returns projected pose, pitch and the two selected timestamps. timing_issue(key, imu_ns, odom_ns) returns a reason or an empty string. The live safety check still uses current IMU data. The saved evidence adds both selected timestamps and the latest pose and pitch.

    sync_pose,sync_pitch,imu_ns,odom_ns = paired[key]

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Time offset | Custom freshness bounds | stair_sync.py | timing_issue | 337-342 | Python |
| Nearest timestamp | Custom geometry inputs | stair_sync.py | align | 345-355 | Python, NumPy |


## Run 2948137

The tilt guard interrupted logging before the trip sample. The evaluation plot outputs/evaluation/mission01/go2_2948137.svg separates the observer and controller clocks. NumPy expressions g["y"][26]-g["y"][80] and np.degrees(t["pitch"][-6:]) use independent CSV arrays. No control logic changed.

## V2 implementation map and execution order

The shell entry point v2.sh uses the same workspace and mission directory. build checks the Contacts message and runs test_v2, then builds a separate pinned champ_base copy. start sources only that overlay over the existing installation. mapping, view and observe reuse the earlier tools. check validates the stationary graph and exits without publishing a motion request. test enters the preview loop.

### Planning in gait_v2.py

smooth(x) returns a clipped cubic gain. attitude(q) returns roll and pitch from a unit quaternion. foothold(progress, run, rise) returns requested reach, extra lift and stance residual in metres. route_speed(stage,p,goal,model,attitude_error,contacts) returns forward speed, yaw rate and the completion flag. Feedback.update(now,stage,p,goal,model,feet,contacts,angles,rates) maintains support timers and returns speed, yaw rate, completion and a 5 by 3 correction matrix. Each new stage resets the state.

    centroid = feet[contacts].mean(axis=0)
    desired = np.clip(.15*centroid+bias,-.023,.023)
    self.shift += np.clip(desired-self.shift,-.08*dt,.08*dt)

### Simulation interface in overlay_v2.py

build(repo,stage) delegates the pinned checkout check and copy to terrain_overlay.prepare, then replaces unique code blocks in the staged source. wrapper(model) creates Xacro text, validate(xml) checks each converted SDF sensor against its collision and raises on failure. launch() generates local launch and world files, starts the ROS contact bridge and replaces the process with ROS launch. The custom C++ template consumes a private Polygon as an array of five Point32 values. Each leg row contains forward reach, extra swing lift and vertical bias. The last row carries the body shift. The CHAMP gait and inverse kinematics remain external. The command watchdog from the base template clears stale goals after 350 ms.

    target_foot_positions[i].X() += x_v2_[i]-shift.x;
    target_foot_positions[i].Y() -= shift.y;
    target_foot_positions[i].Z() += f.z;

### Mission node in walk_v2.py

main() loads ROS only at execution time. store caches scans and synchronized measurements. touch records the last nonempty contact per foot, using receipt time if the header is zero. state queries foot transforms and returns a four by three XYZ matrix and contact mask. send publishes corrections and velocity, defaulting to zero. read validates endpoints, measurement age and inclination. draw publishes the paths. The loop retains stair_sync registration, bounded time handling and geometric checks. It serializes proposed commands separately from published commands and retains the final IMU reading before cleanup. test_v2.py exercises Python logic and synthetic configuration fixtures without requiring a live robot.

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Gain and orientation | Custom cubic and quaternion equations | gait_v2.py | smooth, attitude | 10–18 | math, NumPy |
| Edge-relative placement | Custom foot target | gait_v2.py | foothold | 21–33 | Python |
| Speed and yaw | Custom route feedback | gait_v2.py | route_speed | 36–57 | NumPy, route.angle |
| Support, shift, attitude | Custom state and bounded corrections | gait_v2.py | Feedback.update | 69-129 | NumPy |
| Swing and stance | Custom C++ templates | overlay_v2.py | HEADER, SUB, ADJUST | 12–56 | rclcpp, CHAMP |
| Overlay generation | Custom source adaptation | overlay_v2.py | build | 59–69 | terrain_overlay, Python |
| Collision association | Custom model generation and checks | overlay_v2.py | wrapper, validate, launch | 72–131 | Xacro, SDFormat, Gazebo |
| Contact timing and feet | Custom contact mask and transform lookup | walk_v2.py | main.touch, main.state | 70–88 | ros_gz_interfaces, tf2_ros |
| Command and pose checks | Custom graph and freshness guards | walk_v2.py | main.send through main.read | 89–123 | rclpy |
| Closed loop | Custom route, logging and stop | walk_v2.py | main | 138–284 | ROS 2, CHAMP |
| Regression cases | Custom synthetic tests | test_v2.py | TestV2 | 11-129 | unittest |
| Mode selection | Custom dispatch | v2.sh | case | 10–33 | Bash, colcon |


## Flat approach isolation

In gait_v2.py lines 100-109 the custom Feedback.update method returns a zero correction matrix before the terrain terms. The stage-local check uses retreat = p[1]-self.best_y. test_flat_isolation verifies speed, the matrix and a retreat after initial progress.

## Reverse motion audit for run 3141502

Replay v2_state_3141502.jsonl with Python and NumPy. Skip the terminal stop event. Iterate in file order with one Feedback instance, elapsed ns converted to seconds, estimated pose, feet, Boolean contacts and angles as arrays. Supply goal (19.85,16.3), model None and zero rates because this branch ignores rates. No observer input is required. The first 19 outputs had zero corrections and speed at most 0.105 m/s. Sample 20 triggered the retreat guard. Replay cannot predict the new physical trajectory.

~~~python
def update(self,now,stage,p,goal,model,feet,contacts,angles,rates):
    # Excerpt from the approach branch
    retreat = p[1]-self.best_y
    if retreat>.12:
        raise RuntimeError(f"Approach retreat {retreat:.3f} m in scan odometry")
~~~

### Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Running minimum and velocity cap | Track best y and return zero correction matrix | gait_v2.py | Feedback.update | 100-109 | Python and NumPy
Mission feedback and lateral rejection | Call feedback and check corridor | walk_v2.py | main | 184-195 | ROS 2 and Python


## Pump 01 flat bypass

Run python3 -B -m unittest test_bypass from this directory. The shell selects the standard simulator and project mapping launch. ROS supplies messages and timestamped transforms. Custom Python projects the green plan, records the orange trajectory and checks progress. RGB conversion respects row padding. The standard library encodes PNG and bundles the four views with the command log. No VLM or observer data enters the controller.

~~~python
def local(initial, xy):
    return projected(initial, START, (*xy,0.))[:2]
~~~

### Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Planar inverse alignment | Nominal waypoint to local XY | bypass.py | local | 16-17 | Python
Path sampling | Publish route and estimated trace | bypass.py | draw | 69-82 | ROS 2
Progress and deviation | Remaining distance and cross product | bypass.py | drive | 132-191 | Python
Temporal spread and RGB | Select batch and encode image | bypass.py | capture | 192-271 | TF2 and NumPy
Viewing angle | Aim at nominal pump centre | bypass.py | main | 293-302 | math


## Bypass lateral correction

Run python3 -B -m unittest test_bypass from mission01. The custom function def follow(p,start,target,face=None) computes a temporary steering target using Python math. The existing steer function generates velocity requests. Explicit camera turns retain their heading target. Progress and deviation remain relative to the full segment.

### Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Bounded projection | along-track dot product and lookahead | bypass.py | follow | 329-340 | Python math
Lateral deviation | distance to segment line and stop | bypass.py | drive | 132-191 | Python math


## Early west corner revision

Run python3 -B -m unittest test_bypass from mission01. The controller finishes the approach, sends stop commands and invokes the existing heading controller before translation. The scan guard still checks the next forward request. The regression test exercises yaw direction, zero translation and obstacle refusal.

~~~python
heading = -math.pi/2 if label=="west_return" else 0.
drive("turn_"+label,(x,y),heading)
~~~

### Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Segment coordinates | Early corner and merge | bypass.py | PLAN | 12-13 | Python
Heading setpoint | Stop and rotate | bypass.py | main | 293-302 | ROS 2 and math
Projection | Current location of follow(p,start,target,face=None) | bypass.py | follow | 329-340 | Python math


## Onboard variant and Mathematics-to-Code Implementation Map

The optional main(inspection=False) flag preserves ordinary bypass behavior. In inspection mode, ROS supplies D455 images and transforms, the route tracker performs the original motion checks and the separate onboard program handles inference after shutdown. The archive is also attempted after a stop. See the go2_inspection subdirectory for replay results, execution and limitations.

```python
if inspection and batch[color].header.stamp != batch["/d455/points"].header.stamp:
    continue
```

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Route prefix | Station selection and isolation | bypass.py | main | 31-58 | Python |
| Plan coordinates | Shared RViz goal list | bypass.py | draw | 69-82 | ROS 2 |
| Camera time | Pair acquisition and frame checks | bypass.py | capture | 192-271 | ROS 2 |
| Station angles | Aim at assembly before capture | bypass.py | main | 293-302 | Python |
| Lookahead | Segment projection | bypass.py | follow | 329-340 | Python |


## VLM-guided navigation

In main(inspection=False, navigator=None), guided mode requires the isolated tagged world and invokes the supplied navigator after preflight. Existing fixed-route callers keep their station loop.

~~~python
route = [] if guided else (PLAN[:6] if inspection else PLAN)
~~~

### Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Turn drift | Bound planar displacement | bypass.py | drive | 153-156 | math
Directional clearance | Stop and request replanning | bypass.py | drive | 170-182 | NumPy and ROS 2
Local route | Dispatch after preflight | bypass.py | main | 272-279 | Python

See [guided navigation](guided_nav/CODE_WALKTHROUGH.md) for policy details.

## V2 sensor readiness

The V2 entry point attaches a startup callback. ROS delivers the messages and the callback checks ages before the existing read guard. No other navigator requires this callback.

~~~python
navigate.startup = startup
~~~

### Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Time progression | Require three advancing samples | inspection_v2/pilot.py | startup | 195-229 | Python and ROS 2
Initial pose | Optional readiness callback | bypass.py | main | 274 | Python

