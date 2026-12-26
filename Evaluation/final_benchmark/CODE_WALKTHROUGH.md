# Benchmark implementation

Follow README for prerequisites and commands. The renderer consumes measurements from a pinned development cohort. Benchmark code has no path back to perception, navigation or reconstruction.

1. verify(run,mode) checks status, capture and delivery hashes. The fresh analyzer hashes raw RGB bytes while the recorded decision hashes cropped plate PNGs. The same input archive supplies the images in both cases.
2. geometry(run) temporarily points the evaluation module at each delivered model. IfcOpenShell resolves geometry and ports. The project computes distances, checks graph scope and compares the build variants.
3. appendix() counts readable trials, reused decision pairs and prompt combinations separately. main() checks the fixed outcomes before publishing. Failed attempts remain in the history.
4. publish(out,m,images) writes a self-contained HTML page, three SVGs, GitHub Markdown, job materials, CSV, JSON and a ZIP with relative links. The standard library handles ZIP integrity. The regression test parses SVG XML and checks linked files.

~~~python
with patch.object(evaluate,"REC",path):
    rows,dims,stats=evaluate.compare()
~~~

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Evidence identity | Hash the correct representation | benchmark.py | verify | 27–49 | hashlib and NumPy
Paired geometry | Reopen both IFC files | benchmark.py | geometry | 51–60 | IfcOpenShell
Centre RMSE and dimension MAE | Group and aggregate | ../bim_accuracy/evaluate.py | compare | 82–110 | NumPy
Trial agreement | Distinct denominators | benchmark.py | appendix | 66–77 | csv and Counter
Error reduction and OCR votes | Pair dimensions and count tags | benchmark.py | main | 79–105 | Python
Linear scales | Bar length proportional to value | render.py | chart | 6–23 | SVG

The five tests include rejection of failed or misclassified runs and an independent recomputation of MAE from absolute dimension differences. See README for the measured results. The fixed cohort checks intentionally require review if evidence changes. Extend the publication template for a separately collected holdout before using it for cross-scene claims.
