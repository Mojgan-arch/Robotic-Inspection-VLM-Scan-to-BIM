# Code walkthrough

Run bash probe.sh from this directory. The launcher selects isolated ROS discovery. Python validates the source, ROS supplies time and transforms, and custom NumPy operations compare occupancy. No VLM predictions or evaluation truth are consumed.

~~~python
ref=world(*reference(root))
result=match(ref,world(xyz,lidar))
~~~

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Reference binding | Check digest and sensor frame | probe.py | reference | 10–18 | hashlib, NumPy
Rigid transformation | Apply quaternion and range filters | probe.py | world | 21–32 | NumPy
Discrete translation | Compare 49 offsets | probe.py | match | 35–47 | NumPy
Time association | Match odometry within 50 ms and look up exact cloud TF | probe.py | main | 50–114 | rclpy, tf2_ros

Five samples at least 200 ms apart are stored. The offline synthetic translation passed. The experiment requires a fresh lab capture to assess real overlap and rotational error.

## ROS Jazzy callback correction

In probe.py main, lines 69–70, rclpy receives Python callbacks such as `lambda msg: clouds.append(msg)`. Both accept one argument and preserve message identity in the appropriate bounded queue. Offline checks exercised inspect.signature and dispatch without ROS.

## Offline implementation map

Run compare.py with the specified probe as described in README. The script is specific to this capture. NumPy supplies eigenvectors and least squares. Custom logic selects near-vertical planes, associates neighbors and maps corrections back to the route. Each fit vector contains dx and dy in metres at the pivot, yaw in degrees, correspondence count and median absolute normal residual in metres.

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Point neighborhoods | Packed spatial bins | compare.py | index | 15–26 | NumPy
Surface normals | Local covariance eigenvectors | compare.py | make | 27–36 | NumPy
Weighted registration | Repeated nearest matches and incremental solve | compare.py | fit | 37–49 | NumPy
Route distance | Point and segment minima | compare.py | calc | 56–59 | NumPy
Sensitivity | Five scans and nine configurations each | compare.py | module | 60–77 | Python, NumPy
