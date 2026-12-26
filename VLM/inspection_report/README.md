# Local visual inspection report

This stage lets a visual language model propose an inspection decision from three recorded RGB images, supported component views and review gaps. It runs offline on the laptop. It never commands Go2. The target label comes from the request. IFC coordinates, simulator truth and the spatial evaluation result stay outside the prompt.

## Run from the repository root

Use the project Python environment with NumPy, the existing verification and pump_review modules, the portable Windows Ollama runtime and qwen3-vl:4b under weights/pump_vlm. VLM_HOME overrides the runtime root. The program can reuse an existing local server at 127.0.0.1:11542. It only closes a server it starts.

```powershell
.\.venv\Scripts\python.exe -B -m unittest discover -s src/scan_bim/inspection_report
.\.venv\Scripts\python.exe -B src/scan_bim/inspection_report/inspection_report.py
```

Keep outputs/vlm/mission01/scan_A.png through scan_C.png, verification/audit.json, regions.json and the original review ledger together. Regenerate verification first if inputs change. The default evidence directory is outputs/vlm/verification/evidence. Review files supplied elsewhere must be brought into that workflow before this run.

Open outputs/vlm/inspection_report/index.html for a self-contained printable report. report.json preserves the prompt, evidence binding, response, decision, seed and Ollama duration. server.log records local runtime messages. Only use fresh outputs after successful execution. A failure can leave older files.

The model produces observations and a recommendation. Reviewers retain authority over identity and component acceptance. Free text can contain errors even when the JSON schema passes. Evaluate on new scenes with independently reviewed tags before deployment.

## Measured episode

On bypass_20261221_015443 the initial trial (first_attempt.json) confused background equipment with a foreground attachment. With pixel regions and targeted view questions, the second local call took 109.879 s. Qwen3-VL requested evidence because no tag was visible and proposed checking the base. The gate agreed. The separation described in B is crossed by a visible shaft-like connection. It does not imply a disconnected assembly. All six component approvals remain pending. The revised prompt makes this a guided assessment. Two trials on one scene do not establish an accuracy improvement.
