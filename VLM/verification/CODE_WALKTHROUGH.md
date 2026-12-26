# Code walkthrough

Run verify.py as described in README.md. Python zipfile reads paired observations, hashlib binds bytes and NumPy evaluates geometry. The custom workflow uses the existing fusion calibration, alignment, split and pool functions. No Ollama inference occurs during review.

1. main() reads the frozen image annotations. audit(source, regions) checks episode and image digests, verifies archive members and recomputes labels from geometry before the original semantic vote filter. This methodological difference and the assisted boxes prevent attributing the gain solely to the model.
2. support(pixels, box) skips ambiguous regions. The class loop compares the new scores with archived inspection flags.
3. decide(parts, folder, binding) checks review references against a digest of the episode, regions and scores. Changes require renewed review. Missing evidence leaves gates open. A different asset claim blocks identification.
4. render(out, regions, parts, gates) links the original images in expandable SVG panels. The JSON preserves full precision. The audit remains separate from historical readiness and inference.

```python
passed = multi >= .30 and sum(s is not None and s >= .60 for s in scores) >= 2
accepted -= veto
pending = sorted(names - accepted)
```

## Mathematics-to-Code Implementation Map

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Pixel containment | Boolean mean | verify.py | support | 23-28 | NumPy |
| Cell voting | Per-camera majority | ../pump_review/fusion.py | pool | 79-95 | NumPy |
| Multi-view support | Visibility and view thresholds | verify.py | audit | 31-64 | NumPy |
| Logical conjunction | Evidence sets and vetoes | verify.py | decide | 67-96 | Python |
| Evidence binding | Sorted JSON digest | verify.py | main | 99-113 | hashlib |
| Presentation | Region overlays | verify.py | render | 116-143 | HTML and SVG |

The single episode yielded six assisted passes and no identity approval. Fixture tests cover positive completion, conflicts, rejection, missing evidence, altered bytes, wrong episode, unsupported geometry and pixel boundaries. Extend tests with independently reviewed inventory when available.
