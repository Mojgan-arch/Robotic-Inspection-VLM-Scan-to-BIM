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

# Closed-loop autonomous inspection – Code Walkthrough

[Stage overview](README.md) · [Mathematics](MATH_EXPLANATION.md) · [Implementation](CODE_WALKTHROUGH.md)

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

The packer copies onboard_io.py from the go2_inspection module. All source ranges refer to the packaged files. The controller source lives in the sibling guided_nav directory.

## Stationary recovery revision

The current packer produces guided_recovery.zip. See [decision recovery](../guided_recovery/CODE_WALKTHROUGH.md) for the attempt budget, deployment and validation. Previous package names refer to earlier runs.
