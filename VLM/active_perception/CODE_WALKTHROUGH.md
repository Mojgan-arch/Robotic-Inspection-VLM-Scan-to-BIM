# Code walkthrough

Run the README sequence from the project root. Python XML constructs a separate SDF. Gazebo supplies rendering, ROS transports images and NumPy performs color selection. Qwen3-VL transcribes the pixels. Custom code chooses views and routes disagreements. Expected tags enter benchmark scoring only after inference.

1. build() creates visual boxes and anonymous camera topics. fixture(text, angle=0) rasterizes the same rectangles for laptop calibration. package() validates object counts and packages Linux files with LF endings.
2. capture.py receives one nonuniform frame per topic, converts BGR when needed and writes a single compressed archive. Static geometry is assumed. The cameras need no time synchronization for this test.
3. isolate(rgb) extracts the candidate patch. read(image, infer=api) preserves the raw text and rejects invalid syntax. search(frames, infer=read, target="P-01") requests a second reading on demand. All cameras are captured in advance.
4. linked(folder, evidence) requires the accepted image digest. main(folder) invokes the existing review validation and mission decision. This step is separate from simulator calibration.

```python
if len(votes)==1 and votes[0] not in (None,target):
    break
```

## Mathematics-to-Code Implementation Map

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Glyph grid | Metric rectangles | plates.py | rectangles | 31-37 | Python |
| Orthographic projection | Pixel inclusion | plates.py | fixture | 40-46 | NumPy |
| Camera yaw and pose | SDF generator | plates.py | build | 49-90 | XML and Gazebo |
| Layout validation | Object counts | package_lab.py | package | 12-35 | ElementTree |
| RGB dimensions | Capture and reshape | capture.py | main | 7-37 | ROS and NumPy |
| Occupancy | Mask and crop | acquire.py | isolate | 11-24 | NumPy |
| Adaptive voting | Second look and conflict handling | acquire.py | search | 27-58 | Python |
| Token validation | Constrained transcription | reader.py | read | 19-28 | Ollama |
| Exact match | Fixture scoring | benchmark.py | benchmark | 6-14 | Python |
| Proof membership | Review link | finalize.py | linked | 12-26 | hashlib |

Eight tests passed. The two synthetic target views were correctly read. The next validation is a Gazebo recording with attention to the lower image window and shadows.

## Recorded-session extension

session_review.py uses NumPy for archive loading, local Qwen3-VL for independent transcription calls and the existing mission decision module for disposition. The first run reused the eight recorded per-crop responses for the decision pass. The command in README.md reproduces both phases. Within a run each unique crop is read once.

1. assess(path, reader=read) binds the output directory to the archive digest and checks distinct frame hashes. It calls adaptive search and then reads the remaining cameras.
2. pairs(tags) checks all four pairs including distractors. The original three RGB images and up to two target crops enter the decision prompt along with the later-scene warning. Neither the IFC result nor an automatic reviewer signature enters inference.
3. render(folder, rows, result) writes the gallery with full-frame links. Current review status remains separate from the OCR result.

```python
if candidate["action"] == "HUMAN_REVIEW":
    result["final"] = "HUMAN_REVIEW"
```

### Mathematics-to-Code Implementation Map

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Pair agreement | Detect missing or repeated codes | session_review.py | pairs | 13-23 | Python |
| Evidence binding and fusion | Cache observations and adjudicate | session_review.py | assess | 26-72 | NumPy and Ollama |
| Decision display | Eight camera links | session_review.py | render | 75-92 | HTML |

Eleven software tests passed including new pair-conflict, missing and repeated-code cases. All four recorded pairs agreed. Generalization to another installation remains unmeasured.
