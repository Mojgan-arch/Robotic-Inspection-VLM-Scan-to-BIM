# V2 controller walkthrough

The packer assembles a standalone mission folder. Gazebo simulates stock Go2. ROS supplies scan, image, cloud, IMU and odometry. Custom code constructs choices, checks motion, collects views and arbitrates evidence. Ollama selects an allowed action. The prior model reads plate crops separately and reviews three views. The controller never parses scene text as a command.

~~~python
if blocked or context.get("low_texture"):
    context["options"] = {k:v for k,v in context["options"].items() if not k.startswith("MOVE")}
~~~

Each rejected decision can trigger two fresh observations. A conflicting cue suppresses translation during the remaining attempts. Changed paths exclude recent failed moves. Sensor errors still stop the run. CHECK requests another viewpoint until sufficient views or budget exhaustion. On normal termination, finish stops the robot before assessment. See README.md for launch instructions, outputs and remaining validation.

## Mathematics-to-Code Implementation Map

Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Directional projection | Filter strip | choices.py | clearance(r,a,theta) | 33-39 | NumPy
Trail progress | Sample local goals | choices.py | Guide.options | 54-102 | NumPy
Discrete action | Enforce cue and record tokens | choices.py | select | 105-139 | Ollama
Retry budget | Reobserve and veto | choices.py | observe_decide | 146-172 | Python
Texture fraction | Horizontal differences | choices.py | low_texture(rgb) | 174-177 | NumPy
Pose and scan | Capture and execute | pilot.py | navigate | 43-192 | ROS 2
Identity | Compare 3D positions | onboard_io.py | consensus(rows) | 60-70 | math
View selection | Distinct images and matching pair | assessment.py | assess(dest, rows, api) | 10-31 | NumPy
Grid sensitivity | Count passing origins | robust.py | passed through ensemble | 18-40 | NumPy
Coverage | Apply six component gates | onboard.py | evaluate | 16-57 | Ollama and NumPy
Archived input | Check wall frame and geometry | regression.py | replay(root) | 12-31 | Python

The three shared inspection files come from go2_inspection. Regression is laptop-only. Real-time results remain unmeasured.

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

