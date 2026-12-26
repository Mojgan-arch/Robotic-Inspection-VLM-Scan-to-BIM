# Automated VLM inspection – Code Walkthrough

[Stage overview](README.md) · [Mathematics](MATH_EXPLANATION.md) · [Implementation](CODE_WALKTHROUGH.md)

Source files are in the parent module. Run project commands from the repository root unless specified. [Shared prerequisites and historical context](../CODE_WALKTHROUGH.md).

## Local model execution

Ollama provides CUDA execution, the image encoder and language generation. The project creates a fresh request per view and validates normalized corner order before rendering. The response is untrusted data. The renderer escapes text and embeds local PNG bytes. The two offline unit tests check prompt separation and malformed rectangles.

~~~python
raw = infer((ROOT/f"scan_{view}.png").read_bytes())
results[view] = validate(json.loads(raw["message"]["content"]))
~~~

### Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Single-view prediction | Base64 image and fixed prompt | automated.py | infer(image) | 23-27 | Ollama
Corner inequalities | Reject inverted and out-of-range rectangles | automated.py | validate(result) | 29-36 | Python
Separate observations | Collect three responses | automated.py | main() | 38-65 | Python
Coordinate rescaling | Convert to SVG pixel bounds | render_local.py | report(root) | 5-30 | Python and SVG

Before using these boxes for 3D association, validate individual parts and perspective across views. Collect independently labeled views to measure localization error.


