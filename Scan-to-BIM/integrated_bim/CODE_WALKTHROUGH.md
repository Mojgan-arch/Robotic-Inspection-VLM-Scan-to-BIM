# One-command implementation map

Use the PowerShell command in README. The Python entry point scopes a new output directory per invocation. Input identity is checked before any member is read. Only fixed camera filenames are copied. The archive is preserved for diagnosis. The default vision(source,run,mode) uses the local model server and the existing onboard analyzer to lift color-selected points, read plate crops, compute geometric support over 64 voxel phases and review all images jointly.

~~~python
result=vision(source,run,mode)
save(run/"inspection.json",result)
~~~

The gate requires identity, joint disposition, explicit model completion and six cross-checked parts. build(source,run) scopes relative paths to the new run. IfcOpenShell supplies IFC operations. Project algorithms generate parametric solids, register the hall, reconstruct connections and refine three measurements. No prior IFC output is used. The existing hall reference provides architectural controls. A separate process compares equipment only after fitting.

~~~python
register.run(source)
plan.draw()
pipes.run(source)
refine.run(source)
~~~

The final report uses embedded images. Relative file links resolve within the extracted delivery. The package checks ZIP integrity. The integration test checks the IFC digest, six embedded images and all report links.

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Joint decision | Conjunction over component labels | run.py | gate | 13–16 | Python
Tag aggregation | Repeated OCR and conflict rejection | run.py | vision | 18–41 | Ollama and Python
Model construction | Ordered geometric stages | run.py | build | 43–57 | NumPy and IfcOpenShell
Output identity | SHA-256 comparison | score.py | score | 9–16 | hashlib
Centre and size errors | Matched IFC solid measurements | ../bim_accuracy/evaluate.py | compare | 74–110 | NumPy
Evidence presentation | View captions and summary | deliver.py | package | 19–44 | HTML and Python

The recorded path passed the end-to-end checks. Recorded results are trusted only for this exact input. Future releases need separate acceptance tests for additional episodes. See README for the measured run results, dependencies and replay instructions.
