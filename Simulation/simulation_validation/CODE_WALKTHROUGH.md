# check_hall.py

main validates the full SDF, runs all cases and returns the exit code. prepare receives the source path, direction and target dictionary. It returns temporary XML, starting positions and the gravity unit vector. shift returns the translated XYZ tuple. run_case starts a separate server for each direction and terminates only its own process group. pose uses the Gazebo CLI and returns the first XYZ triple. run_case returns a Boolean after the free-motion gate and both samples.

```python
target = shift(surface,unit,-RADIUS)
errors = [math.dist(frame[key],target) for frame in samples]
```

## Mathematics-to-Code Implementation Map

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Vector translation | Custom | check_hall.py | shift | 28–29 | Python |
| Unit normal and sphere inertia | Custom | check_hall.py | prepare | 32–61 | math, ElementTree |
| XYZ readback | Custom parsing | check_hall.py | pose | 64–71 | gz model |
| Contact and drift | External dynamics and custom scoring | check_hall.py | run_case | 74–117 | Gazebo Sim, math |
| Combined result | Custom | check_hall.py | main | 120–126 | Python |

### Open roof inspection view

The derived hall_v07_open.sdf omits only visual10 (meshes/part10.obj) from the fixed world link. The collision still references that mesh. No probe code changed. check_hall.py continues to target hall_v07.sdf.

The lab screenshot shows the open view with beams and walls retained. It does not show output from check_hall.py.

In pose (line 68), the custom separator (?:\s*\|\s*|\s+) accepts pipes or whitespace. The first bracketed numeric triple is XYZ in metres. The next triple is orientation and is ignored.

### Lab collision results on 2026-12-18

The supplied rerun reached ALL PROBES PASSED in main. All seven free-motion gates cleared 4 m. Each of the 11 PASS lines implies both the 20 mm position and 5 mm drift checks passed. Individual drift values were not printed.
