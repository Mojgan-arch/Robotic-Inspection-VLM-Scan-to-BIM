## Compact decision recovery

The read-only checker passes each recorded image to the local model. ROS motion remains outside this test. The pilot continues to require a fresh pose and laser check.

~~~python
if not retry:
    fields["cue"] = dict(type="string",enum=cues)
~~~

### Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Finite response set | Constrain action and cue | choices.py | select | 105-139 | Ollama
Attempt limit | Reject incomplete output | choices.py | observe_decide | 146-169 | Python
Recorded observations | Three independent calls | retry_check.py | check(path) | 8-18 | zipfile

# Guided controller walkthrough

Run the packaged launcher as described in README.md. The custom packer extracts a decimated trail and removes observer models. ROS supplies images and scans. NumPy screens local options. Ollama selects one action. The controller checks again after inference and turning. CHAMP executes bounded velocity requests. An independent crop read gates identity.

~~~python
def snapshot():
    raw,_,stamp = read()
    p = bypass.projected(bypass.START,initial,raw)
    return p,stamp,beams(data["/scan"])
~~~

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Trail sampling | Decimate XY | pack_guided.py | build() | 12-41 | math
Directional strip | Project returns | choices.py | clearance(r,a,theta) | 33-39 | NumPy
Arc length | Cumulative distance | choices.py | Guide.__init__ | 43-47 | NumPy
Progress | Nearest sample and feasible goals | choices.py | Guide.nearest and Guide.options | 49-102 | NumPy
Discrete action | Validate model output | choices.py | select | 105-139 | Ollama
Pose alignment | Acquire fresh observation | pilot.py | snapshot and photo | 46-72 | ROS 2
Local goal | Recheck and dispatch | pilot.py | navigate | 76-168 | math and ROS 2
Approximate extrinsics | Offline choices | replay.py | replay() | 17-41 | NumPy

Replay exercises two recorded observations. See README.md for measured decisions and limitations. Validate repeated turns and sensor timing in Gazebo next.

## Closed-loop feedback

Guide.options(self,p,r,a,history) uses the latest CHECK location to request a new view. The policy receives intent, history and prior reads. OCR receives only the new crop. A normal stop writes the decision history. See README.md for launcher commands and measured test scope.

~~~python
verdict = consensus(evidence)
~~~

### Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Bounded yaw and baseline proposal | Limit looks and suppress duplicate checks | choices.py | Guide.options | 54-102 | math and NumPy
RGB-D association | Project pedestal points into the onboard image | onboard_io.py | locate(a) | 27-57 | NumPy
View consistency | Compare hashes, poses and labels | onboard_io.py | consensus(rows) | 60-70 | math
Evidence update | Capture, read and feed back verdict | pilot.py | navigate | 125-148 | ROS 2 and Ollama

The packer copies onboard_io.py from the adjacent go2_inspection module.

## Separate stage documentation

The laboratory packer includes the [closed-loop inspection guide](../guided_closed/CODE_WALKTHROUGH.md) from its own stage directory. Earlier navigation notes remain here for reproducibility.

## Stationary recovery revision

The current packer produces guided_recovery.zip. See [decision recovery](../guided_recovery/CODE_WALKTHROUGH.md) for the attempt budget, deployment and validation. Previous package names refer to earlier runs.
