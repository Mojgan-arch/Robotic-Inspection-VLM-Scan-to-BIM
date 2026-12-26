# IFC evaluation implementation

Run the README commands after registration and pipe export. The evaluator reads only IFC geometry and port relations. It has no path back into inference. IfcOpenShell resolves placements and nesting. NumPy performs the arithmetic. The project defines correspondence, profile orientation, scope and reporting.

1. extract(f,reference) checks metre units. Reference pump solids follow the fixed v07 order in equipment.py. The hash guard prevents silent order changes. Reconstructed names come from swept profiles. Pipe objects use the explicit MATCH table.
2. measure(pair) composes placement matrices, computes axial midpoints and derives dimension dictionaries. The pump origin and pedestal top do not represent the same datum, so compare corresponding solids instead.
3. graph(objects) resolves port owners and deduplicates reciprocal edges. compare() calculates the signed and pooled measures.
4. save(rows,dims,stats) writes machine-readable tables and a standalone HTML report via report.render.

~~~python
a,u,x=measure(truth[name])
b,v,y=measure(pred[name])
expected,actual=graph(ref),graph(rec)
~~~

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Correspondence | Ordered profiles and named pipe objects | evaluate.py | extract | 18–37 | IfcOpenShell
Rigid transform and dimensions | Midpoint and oriented taper | evaluate.py | measure | 39–58 | NumPy and IfcOpenShell
Undirected adjacency | Port owner pairs | evaluate.py | graph | 60–69 | Python sets
Metric distance | Euclidean norm in mm | evaluate.py | error_mm | 71–72 | NumPy
Offsets and axis angle | Compare mapped solids | evaluate.py | compare | 82–93 | NumPy
Port and aggregate errors | Intersection, RMSE and MAE | evaluate.py | compare | 95–110 | NumPy

Five regression tests passed for distance units, coverage and graph scope, reversed taper, signed tail length and independent RMSE arithmetic. Tests target this specific pair. They are not independent acquisition trials. See README for the measured results and next observations.
