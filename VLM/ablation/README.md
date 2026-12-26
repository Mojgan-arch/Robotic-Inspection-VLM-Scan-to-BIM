# Quantitative evaluation and ablation | Mission 01

This is a laptop pilot on one recorded episode. Four related images are not four independent missions. No training, robot motion, external service or simulator truth is used. The manually specified scoring rubric assumes no foreground pump at preflight, first candidate at A and the same provisional assembly at B and C. It does not assert an asset ID. The rubric was prepared from known project evidence before running these comparisons. It is not independent annotation or a held-out test.

## Execution

Use the repository Python environment and the previous outputs/vlm stage outputs. The report reads visual_reasoning/review.json, task_planning/plan.json, mission01/fusion/fusion.json, inspection/height_review.json, inspection/inspection.json, spatial_memory/memory.json and the saved ablation JSONL logs. For new inference only, start the existing loopback Ollama server on port 11542 with qwen3-vl:4b and keep the original PNGs. The first two commands replace inference logs. Skip both for a cached evaluation.

~~~powershell
.venv/Scripts/python.exe -B src/scan_bim/ablation/experiment.py
.venv/Scripts/python.exe -B src/scan_bim/ablation/projection.py
.venv/Scripts/python.exe -B src/scan_bim/ablation/report.py
.venv/Scripts/python.exe -B -m unittest discover -s src/scan_bim/ablation
~~~

Open outputs/vlm/ablation/index.html. Results are in results.json, paired.csv, calls.jsonl, projection.jsonl and readiness.json. The HTML embeds summary values. The saved raw logits are unavailable. Trial times mix cold loading, image encoding and caching.

## Results and scope

The 16 primary calls crossed prior memory with a reasoning instruction. Each arm yielded [0,1,1,1]. Foreground presence agreed on 4/4 and exact stage on 2/4. The eight exploratory calls added a projected location versus a matched null field. Only B and C had coordinates. Neither changed. This measures a compact prompt intervention, not removal of the full reasoning network. The existing reasoning output also used a different schema.

A separate replay of the actual hierarchical branch improved from 2/4 to 4/4 stage agreements when association memory was restored. The raw intent vocabulary lacks COMPARE. Its score is descriptive only. Mean voxel IoU improved from 16.95% to 58.02% with registration. Single-view-compatible evidence supported 6/6 parts. Requiring two views reduced this to 3/6. The additional geometry threshold did not change this count. At box thresholds of 55%, 60%, 65% and 70%, support was 4, 3, 3 and 2. Leaving out one semantic view keeps the three-view geometry fixed.

Mean projected visibility was 70.23% with geometric ranking, 72.52% with model selection and 66.74% at fixed height. Mean novelty fell from 37.6 to 34.0 degrees with model selection. These are projections on known points, not measured inspection success. Seven tests passed.

## Closing the evidence gates

Keep original results unchanged. New observations must update upstream component support. Collect a legible tag or an independent, registered asset record bound to this episode. The optional outputs/vlm/ablation/evidence.json is a JSON list of reviewed records. Each needs episode (the spatial memory run), asset (Pump 01), reviewer, approved (boolean), file (relative under the ablation output folder), sha256 and kind (readable_tag, registered_inventory or component_review). For component_review add part matching the fusion name. Re-run report.py. The register checks file integrity and declared reviewer decisions. It cannot authenticate reviewers or verify document content. It never feeds model prompts or alters the original mission.

Next collect independent episodes, negative look-alikes and separately reviewed asset labels. Randomize scenario order, track paired differences per episode and measure real coverage from additional reachable views before drawing general conclusions.
