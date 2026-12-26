# Robust fusion and mission validation – Readme

[Stage overview](README.md) · [Mathematics](MATH_EXPLANATION.md) · [Implementation](CODE_WALKTHROUGH.md)

Source files are in the parent module. Run project commands from the repository root unless specified. [Shared prerequisites and historical context](../README.md).

## Robust fusion and paired mission validation

The current onboard default is phase64. The original controller, OCR criteria, 10 mm cell spacing and 30 percent threshold are unchanged. The method measures how the cell origin affects geometric acceptance. The VLM receives the same original geometry fields for comparability. The post-model gate uses the ensemble. The original replay mode is retained for old archives.

From this directory use the project Python interpreter with NumPy. Keep both original archives in Downloads/Telegram Desktop under the current user. This offline experiment does not contact Ollama or ROS.

```powershell
python -B validate_missions.py
python -B -m unittest
python -B -m unittest discover -s .. -p test_bypass.py
python -B pack.py
```

Open outputs/vlm/robust_validation/index.html and validation.json. The new deployment file is outputs/vlm/active_perception/go2_inspection_robust.zip. It contains the same go2_inspection directory name. Use a fresh parent directory to preserve previous installations.

| Capture | Model source | Legacy | Phase64 |
|---|---|---|---|
| onboard_20261222_024105 | Archived response and OCR | REINSPECT | COMPLETE |
| bypass_20261221_015443 | Deliberate mock COMPLETE with no tag | REINSPECT | REINSPECT |

All six geometric groups passed the ensemble in both captures. The tagged base passed 60 of 64 origins. The other five groups passed every origin. Twelve local tests and six route tests passed. COMPLETE describes visual coverage in an offline replay. It does not certify equipment condition, authorize hardware or replace formal review. The tagged example informed method development. The untagged example tests rejection only. Freeze this policy before collecting independent positive and negative runs.
