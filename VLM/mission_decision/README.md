# Multi-source mission decision

This offline stage asks Qwen3-VL to choose the next inspection disposition for the Pump 01 target. The model sees RGB views A through C, earlier view observations, a spatial memory surface estimate, automatic and assisted part support, geometric overlap and the live local review ledger. These are correlated observations of one episode. The previous action, simulator IFC, post-run evaluation and robot commands are excluded.

## Run on the laptop

Use Windows PowerShell from the repository root with project Python, NumPy, portable Ollama and qwen3-vl:4b. The default runtime is weights/pump_vlm. Override it with VLM_HOME or reuse the local server at 127.0.0.1:11542. The program stops only its own server. No lab connection is required.

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s src/scan_bim/mission_decision
.\.venv\Scripts\python.exe -B src/scan_bim/mission_decision/decide.py
```

Keep the original outputs/vlm mission01 PNGs, spatial_memory/memory.json, verification/audit.json, verification/evidence and inspection_report/report.json. Use the verification workflow for evidence records. Rebuild upstream artifacts after changing the images or annotations. Read outputs/vlm/mission_decision/index.html after successful execution. decision.json records inputs, model action, final action, rationale, next step and API seconds. Earlier files may remain after a failed run.

## Scope

COMPLETE means documented visual inspection only. REINSPECT requests improved views. REQUEST_EVIDENCE requests missing documentation. HUMAN_REVIEW requests adjudication. An accepted recommendation does not execute a task, alter the evidence ledger or certify equipment health. Text may misinterpret geometry. The nominal surface point is not a registered asset location. Future work should test decisions on unseen episodes and independently verified inventory.

## Measured result

For bypass_20261221_015443, Qwen3-VL selected REQUEST_EVIDENCE in 90.002 s of API time. The rules retained this choice. The model requested identification documentation. The automatic screen supported three components and assisted review supported six. Identity was unapproved, six reviews were pending and the veto list was empty. These figures describe a single run.
