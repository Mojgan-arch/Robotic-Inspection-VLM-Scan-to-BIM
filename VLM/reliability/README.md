# VLM reliability and uncertainty evaluation

This offline stage asks when the plate reader supplies enough evidence for identity and when another observation is needed. It preserves the previous multi-scenario run and does not change the robot controller.

## Inputs and operation

Use the existing project Python environment, NumPy, Windows Ollama runtime and local qwen3-vl:4b. From the repository root run

~~~powershell
.venv/Scripts/python.exe -B src/scan_bim/reliability/sample.py
.venv/Scripts/python.exe -B src/scan_bim/reliability/evaluate.py
.venv/Scripts/python.exe -B -m unittest discover -s src/scan_bim/reliability
~~~

The sampler checks the SHA-256 of each PNG under outputs/vlm/multi_scenario against its raw prediction record. It requires the same model digest. Existing local helpers run the reader on loopback. The evaluator and tests run without Ollama once samples exist. Keep the matching PNG and JSON files, cases.csv and the repeat records together. Matching repeat records are reused. Archive outputs/vlm/reliability before changing prompts or requesting a new experiment.

The data comprise eight localized plate images, four reduced-resolution derivatives, four cropped derivatives and one Go2 wall frame. The first protocol is the archived deterministic response with a 3000 token cap. Two additional trials use seeds 71 and 173, temperature 0.4 and a 1024 token cap. The mixed protocol measures consistency under these settings. It cannot isolate the effect of temperature or output length. The reference label is computed in the evaluator alone.

## Outputs

Open outputs/vlm/reliability/index.html locally. Choose one, two or three required votes and inspect each input, response states, support, entropy and actions. The default is two. observations.csv and decisions.csv use that threshold. results.json includes all three. Per-call records contain timing, generation metadata and parsed outcomes. The archived and new calls are separately identified in the summary.

An unsupported ID is a valid-looking code inconsistent with the reference or given when the visible evidence is insufficient. It flags possible hallucinations including transcription errors. No target is sent to the reader. A repeated ID from one camera still requires a second view. REINSPECT requests another independent observation and HUMAN_REVIEW escalates conflicting IDs. Neither action sends robot commands. TAG_MATCH applies only to plate identity.

## Limitations and next test

These observations share four simulated assets and many source pixels. The 40 policy combinations reuse observations. Counts describe the recorded scene only. Stable errors, including the same wrong ID in two views, can pass. Calibration needs held-out equipment, camera positions, occlusions and independently recorded negative examples. Freeze thresholds before that test. Distinguish field reliability from simulated OCR and assess independent mission completion separately.

## Measured results on the laptop

On 17 inputs the reader produced 17 archived and 34 newly sampled outcomes. All 36 calls on readable inputs were exact. Twelve calls on cropped inputs gave ten malformed fragments and two incomplete responses. None returned an explicit UNKNOWN for those crops. The three wall responses returned UNKNOWN. No unsupported valid ID appeared.

All three acceptance thresholds gave the same result. Twelve of 17 inputs were accepted (70.59 percent), all correct. Each asset had TP 3, FP 0, FN 0 and TN 14. Precision, recall and F1 were 1.0 per asset in this sample. The 40 reused combinations yielded 8 TAG_MATCH, 12 OTHER_ASSET, 16 REINSPECT and 4 HUMAN_REVIEW, matching all policy expectations. These observations cannot select a statistically superior threshold.

Eight unit tests passed. Six separate artificial fault patterns at three thresholds demonstrated a common-mode failure. If both views consistently return the same incorrect requested ID, all three rules accept it. Independent spatial evidence is needed to address this failure.
