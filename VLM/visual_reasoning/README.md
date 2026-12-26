# Visual reasoning | Go2 mission 01

This offline experiment asks what the camera supports, how the scene relates to earlier observations and what evidence is missing. It keeps visual hypotheses, the raw model suggestion, a conservative consistency check and a suggested evidence task separate. It never commands motion.

## Reproduction on Windows

Run from the repository root with Python 3.12 and NumPy. Keep the prior spatial_memory module, outputs/vlm/spatial_memory/memory.json, the four referenced PNG files, visual_nav/local_nav.py and policy.py. For inference start the existing local Ollama server on loopback port 11542 with qwen3-vl:4b. The review stage uses the recorded bypass_20261221_015443.zip in Downloads/Telegram Desktop. Supply --archive followed by its path if moved.

~~~powershell
.venv/Scripts/python.exe -B src/scan_bim/visual_reasoning/reason.py
.venv/Scripts/python.exe -B src/scan_bim/visual_reasoning/review.py
.venv/Scripts/python.exe -B -m unittest discover -s src/scan_bim/visual_reasoning
~~~

Skip reason.py to reuse the four saved model observations without running Ollama. Rebuilding replaces derived files. Open outputs/vlm/visual_reasoning/index.html in a browser. The standalone report embeds the images. review.json preserves the inputs to each review, model output and deterministic assessment. The server log belongs to the initial run only.

## Measured replay

View | Model visibility | Proposed intent | Difference in horizontal position | Reviewed intent
---|---|---|---|---
Preflight | absent | CLARIFY | No prior target | CLARIFY
A | visible | SEARCH | First candidate | CLARIFY
B | visible | SEARCH | 14.99% of width | CLARIFY
C | visible | SEARCH | 11.22% of width | CLARIFY

All four model outputs violated the requested visibility-to-intent pairing. The code preserved them and withheld acceptance. The independent evidence task recommends reviewing another field of view, comparing a second observation, then inspecting the reported gaps for B and C. These tasks use deterministic rules. The two comparable projections fell within the 25% screening threshold. Six tests passed. No robot motion, asset identification or defect diagnosis was evaluated.

Treat model descriptions such as the red coupling in A as unverified. Small residuals can occur for different machines. The previous memory is fixed, and the four views are insufficient to estimate generalization. Before live integration, evaluate separate perception and intent prompts against independently labelled held-out images, including missing equipment and occlusions. Keep evaluation truth outside inference.
