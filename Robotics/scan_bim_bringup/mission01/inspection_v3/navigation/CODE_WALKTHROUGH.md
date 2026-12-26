# Navigation implementation

Guide.options(self,p,r,a,history) enumerates motions. The model chooses a key and visual cue. Invalid replies trigger a stationary retry. The driver monitors posture independently.

~~~python
if err>.32:
    break
if self.s[j]-self.s[i]<.18 or err>.28:
    continue
~~~

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Polar projection | Filter scan and measure corridor | choices.py | beams, clearance | 24–39 | NumPy
Nearest sample | Euclidean distance | choices.py | Guide.nearest | 49–52 | NumPy
Path sampling | Enumerate and constrain segments | choices.py | Guide.options | 54–102 | Python, NumPy
Discrete visual choice | Validate actions and cues | choices.py | select | 105–139 | Ollama
Observation retry | Restrict moves and log decisions | choices.py | observe_decide | 146–172 | Python
Stability | Stop on deviations and limit commands | ../bypass.py | main.drive | 132–198 | rclpy, custom monitor

Run the parent tests before packaging. The policy supplies constraints and history. Ollama supplies the selection. ROS transports measurements and Gazebo simulates contact. Inspect the event stream for drift before changing thresholds.

## Recorded V3.1 run 214855

To audit the run, read status.json and choice_00.json through choice_49.json from the onboard archive. For each history row and corresponding choice, check membership, termination and execution separately.

~~~python
assert choice["done_reason"] == "stop"
assert choice["answer"]["action"] in choice["context"]["options"]
assert choice["outcome"] == row["outcome"]
~~~

All 50 choices matched. A completed inference can still lead to an obstacle outcome. See choices.py lines 105-139 for model constraints and ../bypass.py lines 156-198 for command monitoring.
