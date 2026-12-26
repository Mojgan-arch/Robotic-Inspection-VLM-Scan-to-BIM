# Recorded plate verification – Code Walkthrough

[Stage overview](README.md) · [Mathematics](MATH_EXPLANATION.md) · [Implementation](CODE_WALKTHROUGH.md)

Source files are in the parent module. Run project commands from the repository root unless specified. [Shared prerequisites and historical context](../CODE_WALKTHROUGH.md).

## Recorded-session extension

session_review.py uses NumPy for archive loading, local Qwen3-VL for independent transcription calls and the existing mission decision module for disposition. The first run reused the eight recorded per-crop responses for the decision pass. The command in README.md reproduces both phases. Within a run each unique crop is read once.

1. assess(path, reader=read) binds the output directory to the archive digest and checks distinct frame hashes. It calls adaptive search and then reads the remaining cameras.
2. pairs(tags) checks all four pairs including distractors. The original three RGB images and up to two target crops enter the decision prompt along with the later-scene warning. Neither the IFC result nor an automatic reviewer signature enters inference.
3. render(folder, rows, result) writes the gallery with full-frame links. Current review status remains separate from the OCR result.

```python
if candidate["action"] == "HUMAN_REVIEW":
    result["final"] = "HUMAN_REVIEW"
```

### Mathematics-to-Code Implementation Map

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Pair agreement | Detect missing or repeated codes | session_review.py | pairs | 13-23 | Python |
| Evidence binding and fusion | Cache observations and adjudicate | session_review.py | assess | 26-72 | NumPy and Ollama |
| Decision display | Eight camera links | session_review.py | render | 75-92 | HTML |

Eleven software tests passed including new pair-conflict, missing and repeated-code cases. All four recorded pairs agreed. Generalization to another installation remains unmeasured.
