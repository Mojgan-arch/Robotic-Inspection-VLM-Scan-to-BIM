# Mission decision walkthrough

Follow README.md to run the module from the project root. The custom code combines evidence before inference and constrains completion afterward. Python handles process management and JSON. The sibling report and verification modules validate image hashes and reviews. Ollama runs the local multimodal model.

1. fuse() requires a matching capture, binding, frame and view group. It supplies earlier observations without copying the previous decision. It checks consistency of shared-cell fractions and supporting views.
2. generate(images, context, infer=api) sends the three images in order, requests structured fields and rejects incomplete or malformed responses.
3. resolve(choice, context) first checks vetoes. A valid non-completion action is retained. A COMPLETE proposal must clear every gate.
4. run() rechecks the context after inference to detect mid-run changes. render() compares the stored decision with current evidence before embedding the original images in printable HTML.

```python
if fuse() != (images, context, binding):
    raise ValueError("Evidence changed during inference")
result.update(binding=binding,episode=v.RUN)
```

## Mathematics-to-Code Implementation Map

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Evidence vectors and support | Assemble six component records | decide.py | fuse | 30-55 | Python and verification |
| Completion predicate | Guarded categorical selection | decide.py | resolve | 58-72 | Python |
| Multimodal choice | Schema and duration conversion | decide.py | generate | 75-89 | Ollama and Qwen3-VL |
| Snapshot consistency | Compare before and after | decide.py | run | 92-124 | Python |
| Presentation | Percentages and decision comparison | decide.py | render | 126-160 | HTML |

Eight tests exercise all four valid choices, conflict precedence, missing geometry, missing identity, pending approvals, unknown output, incomplete generation and the archived inputs. They test software behavior. Measuring decision quality requires independent labels across additional episodes.
