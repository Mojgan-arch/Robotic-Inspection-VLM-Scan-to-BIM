# Multi-scenario implementation walkthrough

See README.md for commands and measured results. Execute collect.py before score.py. The project reader uses a local Ollama process. Its input consists of one PNG and the common blind transcription instruction. The prompt receives no station identifier, source filename, requested pump or expected answer. NumPy extracts subarrays. The scene generator is referenced only to define evaluation labels. Its geometry never enters the reader or decision function.

1. Verify the archive and wall fingerprints. Reject repeated original frames. Use the existing yellow-region test and create two deterministic perturbations per first view.
2. Store the exact model inputs. Record parsed tags, raw output when available, time, model digest and explicit errors. The downstream scorer verifies input fingerprints before measuring agreement.
3. Issue four possible identity queries per original pair. Mix pairs across assets and substitute degraded, duplicate or absent observations. The same decision rule applies to every case.
4. Save the outcome of every check and display individual inputs. A failed transcription is never a successful visual prediction. The conservative decision rule can still request new evidence.

~~~python
if not a or not b or a.get("error") or b.get("error") or a["sha"]==b["sha"] or not a["tag"] or not b["tag"]:
    return "REINSPECT"
if a["tag"]!=b["tag"]:
    return "HUMAN_REVIEW"
return "TAG_MATCH" if a["tag"]==target else "OTHER_ASSET"
~~~

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Fixture slot | Assign two camera slots per simulated asset | ../active_perception/plates.py | build() | 49-90 | XML and NumPy
Region bounds | Yellow pixels, shape and margin | ../active_perception/acquire.py | isolate(rgb) | 11-24 | NumPy
Sampling | Verify unique inputs, crop and subsample | collect.py | inputs() | 14-39 | NumPy and zlib
Transcription | Validate format and completion | ../active_perception/reader.py | read(image, infer=api) | 19-28 | Ollama and Python
Provenance | Cache per image and model | collect.py | collect() | 42-56 | hashlib
Pair agreement | Evidence sufficiency and conflict checks | score.py | decide(a,b,target) | 6-11 | Python
Agreement fractions | Assemble cases and score groups | score.py | score() | 14-60 | Python
Audit | Present per-input predictions and policy exceptions | score.py | render(data,checks,s) | 63-96 | HTML
Decision invariants | Positive, negative, missing and conflicting cases | test_policy.py | PolicyTests methods | 6-21 | unittest

The decision rule here evaluates plate pairs offline. The live Go2 consensus also requires camera and pedestal geometry. An operator must validate the experiment independently before making claims about different machinery.
