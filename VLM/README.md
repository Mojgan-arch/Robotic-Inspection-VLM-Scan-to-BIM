# Visual decisions and component evidence

[Project](../README.md) · [Evidence](inspection.json) · [Mathematics](MATH_EXPLANATION.md) · [Code](CODE_WALKTHROUGH.md) · [File index](../FILE_INDEX.md)

Read [identity checks](robust_identity/) before [component grounding](component_grounding/). View A was inconclusive. B and C confirmed P-01. Fusion gives each camera one vote per occupied cell, reducing bias from dense captures. Live inference needs Ollama and Qwen3-VL. Test stronger occlusion and independent assets next.

## Reproduction

From the repository root, install [the offline dependencies](../requirements.txt), then run `python replay.py` for the recorded IFC report or `python charts.py` for the archived charts. Historical stage commands use the original workspace layout. The replay recreates that layout under `.work`. Live simulation and film rendering are separate workflows.

## Modules

- [ablation](ablation/)
- [active_perception](active_perception/)
- [component_grounding](component_grounding/)
- [final_validation](final_validation/)
- [inspection](inspection/)
- [inspection_report](inspection_report/)
- [integrated_vlm](integrated_vlm/)
- [mission_decision](mission_decision/)
- [multi_scenario](multi_scenario/)
- [pump_review](pump_review/)
- [reliability](reliability/)
- [robust_identity](robust_identity/)
- [spatial_id](spatial_id/)
- [spatial_memory](spatial_memory/)
- [task_planning](task_planning/)
- [verification](verification/)
- [visual_reasoning](visual_reasoning/)
- [vlm_validation](vlm_validation/)
