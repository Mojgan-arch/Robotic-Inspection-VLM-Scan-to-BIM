# Report generation walkthrough

Run inspection_report.py from the project root using the README commands. This stage separates model recommendations from evidence checks to preserve unresolved identity and component approvals.

1. inputs() checks the archived binding and hashes each RGB frame. The verification module replays the review ledger. Regions are assistant annotations in pixels. They guide attention without changing the source images.
2. generate(images, evidence, infer=api) passes three Base64 images and a restricted context to Ollama. Qwen3-VL writes observations and proposes a decision. A second attempt is allowed for incomplete generation. Invalid fields fail validation.
3. adjudicate(answer, evidence) applies the ordered checks. The model cannot approve its own evidence. The checks validate structure and status, leaving visual accuracy for review.
4. run() reuses the project HTTP client and manages the optional local process. render() rechecks the evidence, escapes generated text and embeds all three images. JSON retains the model proposal alongside the final decision.

```python
if answer["decision"] == "READY" and not evidence["complete"]:
    return "REVIEW"
return answer["decision"]
```

## Mathematics-to-Code Implementation Map

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Containment threshold | Select supporting views | inspection_report.py | inputs | 36-51 | Python and verify |
| Ordered categorical rule | Validate and constrain proposal | inspection_report.py | adjudicate | 54-65 | Python |
| Multimodal prediction and time conversion | Structured chat and seconds | inspection_report.py | generate | 68-82 | Ollama and Qwen3-VL |
| Evidence serialization | Local lifecycle and JSON | inspection_report.py | run | 85-114 | subprocess |
| Consistency | Recompute decision before display | inspection_report.py | render | 117-147 | HTML and Python |

Seven tests cover approval, missing identity, pending review, veto priority, model requests, missing views in the response and incomplete inference. The first trial attributed a background valve to the foreground assembly. The revised prompt supplies regions and directs attention to a different feature per view. Further evaluation requires unseen scenes and independent reviewers.
