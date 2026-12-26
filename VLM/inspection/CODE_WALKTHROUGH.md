# Inspection planner implementation

Run the README commands in order. The existing fusion stage supplies labelled geometry and overlap statistics. Earlier planning supplies the identity gate and evidence questions. The visual review supplies image references and reported gaps. No evaluation positions or ROS topics enter this module.

1. run(infer=api) checks the source images, accepted views and consistency of voxel counts. It excludes unknown points from the six review targets but retains them as possible occluders.
2. evidence(p) separates repeated geometry from semantic support. rank(points,mask,old) samples nine azimuths and three elevations before filtering camera locations. A custom NumPy depth buffer scores each candidate.
3. select(name,options,request,infer) sends only geometric statistics and the question to local Qwen3-VL. The model selects an offered index. An invalid reply leaves the proposal empty. No pixels are reclassified at this stage.
4. completion(parts,identified,verified) requires identity, support and an explicit verification record for every part. The current offline run supplies an empty verification set. It cannot certify inspection completion.
5. fixed_height(data) recomputes geometric options on the recorded height plane. render() embeds three images and both alternatives for each requested component. Section headings distinguish the VLM choice from the geometric fallback.

~~~python
score=.75*vis+.25*min(angle/45,1)
~~~

~~~python
return bool(identified and parts and all(p["supported"] and p["name"] in verified for p in parts))
~~~

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Semantic and geometric evidence | Two thresholds | inspect_plan.py | evidence | 15-19 | Python
Perspective depth | Projection and nearest depth | inspect_plan.py | visibility | 26-38 | NumPy
Spherical search | Novelty and visibility | inspect_plan.py | rank | 41-57 | NumPy
Finite selection | Constrained index | inspect_plan.py | select | 60-73 | Ollama
Conjunction | Completion gate | inspect_plan.py | completion | 76-77 | Python
Coordinate transform | Read cameras and fused points | inspect_plan.py | run | 80-118 | NumPy
Height plane | Horizontal radius and reranking | report.py | fixed_height | 7-29 | NumPy
Presentation | Bind evidence to the report | report.py | render | 32-44 | Python and HTML

Six tests cover boundary cases, single-view support, projection occlusion, invalid choices, completion and saved proposals. Three parts required new views. The next verification should measure actual visibility at achievable camera poses.
