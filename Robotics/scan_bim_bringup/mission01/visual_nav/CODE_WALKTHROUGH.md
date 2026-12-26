# Implementation walkthrough

Run the README replay before moving to the lab dry check. Ollama provides visual-language inference. SSH transports newline-delimited frames and replies using the existing user login. The project implements the prompt, state checks, bounded motion and termination. ROS 2 provides scan odometry, IMU, D455 RGB, laser data and Twist transport. Gazebo and CHAMP implement physics and joint actuation.

~~~mermaid
flowchart LR
  A[Stationary D455 frame] --> B[Local image policy]
  B --> C[Validate against fresh laser options]
  C --> D[Bounded motion or hold]
  D --> A
  C --> E[Stop or candidate]
~~~

The Ubuntu process listens only on SSH standard input. No new network listener is required on the lab host. The model server stays on Windows loopback. A sequence check rejects mismatched replies. A fresh scan after inference and a pose stability check protect against stale commands. Examples from the controller follow.

~~~python
allowed=set(options(r))&set(context["allowed"])
action=accept(reply["answer"],allowed,history[-1] if history else None)
~~~

### Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Constrained action alphabet | Validate typed JSON and membership | policy.py | validate(reply, allowed) | 11-19 | Python
Image-conditioned decision | One anonymous frame and state | policy.py | propose(api,image,context) | 21-52 | Ollama
Range sectors | Valid beam minima and offer set | guard.py | scan_state(scan), options(ranges) | 8-29 | NumPy
Local coordinate rotation | Tracking and turn correction | guard.py | command(action,start,current,ranges,step) | 31-46 | NumPy and math
Temporal confirmation | Two inspection decisions | guard.py | accept(answer,allowed,prior) | 48-53 | Python
Sensor timing | Clock age and orientation checks | lab.py | snapshot(), state() | 53-80 | ROS 2
Discrete loop | Check response, execute and stop | lab.py | main(live) | 85-204 | ROS 2
Request sequence | Transport and record individual actions | laptop.py | remote(out,host,live) | 18-51 | OpenSSH

Six Python tests cover rotation, signed progress, obstacle refusal, reply validation, RGB packaging and an idealized loop using mocked decisions. They do not execute CHAMP, network transport or model reasoning. Real local replay results are recorded in the README. Next test the stationary link and then observe the first actual turn under supervision.

## On-host execution

Python http.client connects only to loopback. Ollama provides inference. The custom bridge starts the existing lab process through local pipes and logs an image plus proposed action for each request. ROS retains control of command publication. A receipt indicates a controller decision, not completed displacement. Test fixtures cover round trip, incorrect index, forbidden action and missing acknowledgment.

~~~python
answer = propose(infer, image, frame["context"])
exchange(child.stdout,child.stdin,out)
~~~

### Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Loopback inference | POST JSON | local_nav.py | api(endpoint, payload) | 14-24 | Python HTTP
Sequence invariant | One outstanding image | local_nav.py | exchange(reader, writer, out, infer=api) | 26-58 | Python
Elapsed time | Reject slow responses | local_nav.py | exchange | 45-49 | monotonic clock
Local supervision | Select check, dry or live | local_nav.py | main() | 60-84 | subprocess

## Bounded timing hold

ROS 2 delivers the four latest messages independently. The custom snapshot validates freshness, orientation, pose and scan before raising Skew. The wrapper catches only this exception, calls halt once, then services callbacks in 40 ms intervals. It returns a new snapshot to the existing motion checks or aborts. Logging uses stderr to preserve the frame protocol. No Gazebo truth enters the decision.

```python
def state():
    return synchronized(snapshot,halt,spin)
```

### Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Timestamp spread | Compare four timestamps | lab.py | snapshot() | 53-78 | ROS 2 Python
Signed age | Convert ns to ms | nav_sync.py | Skew | 6-10 | Python
Bounded wait | Stop, poll and check clock | nav_sync.py | synchronized(snapshot, halt, spin, clock=time.monotonic) | 13-36 | Python

## Turn feedback diagnostics

ROS supplies stamped odometry and IMU orientation. The controller samples both at each validated state. Python computes wrapped increments and reports the previous commanded rate. Repeated unchanged poses at the same stamp are valid. A conflicting stamp or jump raises before another command, invoking the existing final stop. No evaluation data enters control.

```python
current=measured()
check_delta(recent,current,action,last_w,t)
recent=current
```

### Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Quaternion yaw | Read latest IMU and odometry stamp | nav_motion.py | sample(odom, imu, pose) | 6-10 | Python math
Planar norm and angle wrapping | Compare sampled states | nav_motion.py | check_delta(old, new, action, w, now) | 13-27 | Python math
Turn saturation | Time dependent cap | nav_motion.py | turn_limit(w, elapsed) | 30-32 | Python
Feedback loop | Check before publishing | lab.py | main(live) | 134-197 | ROS 2

## Laser cancellation

ROS 2 supplies LaserScan. NumPy filters advertised ranges. The shared guard raises LaserFault for proximity or sparse returns. The standalone subscriber never creates a velocity publisher. The live motion loop stops before abandoning a forward command. The outer loop waits stationary for 1.3 seconds and validates a new snapshot. The existing allowed-set intersection checks the decision again. A continuing fault at rest propagates. No evaluation pose is used.

```python
if interrupted:
    restrict(context)
```

### Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Valid count and angle | Report nearest beam | laser_check.py | describe(scan, r, a, good) | 11-18 | NumPy
Time ordering | Check 20 samples | laser_check.py | main() | 21-51 | ROS 2
Action set subtraction | Suppress forward | laser_check.py | restrict(context) | 57-59 | Python
Interruption state | Stop and request new decision | lab.py | main(live) | 85-198 | ROS 2

## Stationary recheck integration

The ROS callback cache supplies stamps. The custom loop calls the existing snapshot validator while holding zero velocity. A repeated fault propagates. Forward receives at most two rear rechecks per primitive before cancellation. A turn gets one displacement recheck. The original start, goal and deadline persist. No evaluation pose is queried.

```python
p,r,t=recheck(action,fault,halt,read_checked,spin,stamps())
```

### Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Polar sector | Single valid near beam | nav_hold.py | rear_single(scan) | 8-16 | NumPy
Ordered pairs | Require three advancing pairs | nav_hold.py | settled(read, spin, initial, clock) | 19-32 | Python
Zero velocity hold | Halt then sample | nav_hold.py | recheck(action, cause, halt, read, spin, stamps) | 35-40 | Python
Displacement bound | Preserve primitive origin | lab.py | main(live) | 134-197 | ROS 2

## Structured inference and one retry

Ollama receives an RGB image and the current action schema. Python validates the completion reason before decoding. Only a length finish or malformed content after a normal stop permits one retry. A disallowed action fails immediately. The parent writes a reply to the controller only after validation. The child remains stationary while awaiting that reply and checks pose, clock and permitted actions again.

```python
if attempt or time.monotonic()-started>=180:
    raise RuntimeError("Incomplete inference "+info)
```

### Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Finite action set | Dynamic enum and token budget | policy.py | propose(api,image,context) | 21-35 | Ollama and Python
Elapsed time and retry bound | Reject late or incomplete answers | policy.py | propose(api,image,context) | 36-52 | Python
