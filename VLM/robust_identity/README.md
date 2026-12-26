# Robust visual asset identification and decision consistency

This offline stage asks two separate questions. Which assembly was seen? Was inspection coverage consistent across model calls? A correct ID alone cannot close an inspection. No robot commands or evaluation poses are used.

## Replay from the repository root

~~~powershell
$v = 'src/scan_bim/robust_identity'
.venv/Scripts/python.exe -B "$v/resolve.py"
.venv/Scripts/python.exe -B "$v/validate.py"
~~~

The project Python environment needs NumPy, the sibling integrated_vlm pipeline and its capture, plate and perception dependencies. Replay needs the V3.1 onboard ZIP, its matching integrated_vlm report, and saved readings and repeats. Pass an alternate archive path as the positional argument. The local Ollama runner with qwen3-vl:4b is needed only for regeneration. Run collect_blind.py for both archives and controls, repeat.py for the primary mission and repeat.py --older for the earlier mission, then replay. resolve.py --fresh refreshes OCR only. Preserve measurement files before regeneration because these commands replace them.

Outputs under outputs/vlm/robust_identity/<archive SHA-256>/ include readings.json, repeat.json, plate PNGs, decision.json and a self-contained Persian HTML view with a local JSON link. Missing repeats prevent completion. A partial repeat file is rejected. validation.json in the parent directory contains evaluation-only control labels and tests.

## Recorded simulation

On 214855, A and C verified P-01. B lacked consistent transcription. B and C linked the assembly visually. All three OCR sensitivity probes passed with archived context. Across three new joint assessments, the model proposed COMPLETE while marking all six parts UNCLEAR each time. The release decision was REINSPECT. This discrepancy warrants checking the prompt and component crops before collecting more data.

All 18 replay checks passed. Six of eight fixed views were accepted correctly, both P-02 views were unresolved, and zero of six non-target images were accepted as P-01. These are correlated simulation observations. The tests do not establish deployment accuracy, condition, or formal approval. Next evaluate new fonts, independent scenes and annotated component crops without tuning on these controls.

The older 024105 archive corroborated all three ID pairs. It changed from archived COMPLETE to REINSPECT under the same repeat veto. Both archives gave the same six UNCLEAR fields in all repeats. Treat this as a possible systematic prompt or schema issue. This experiment used 84 OCR calls and 24 perception calls across the two missions and controls.
