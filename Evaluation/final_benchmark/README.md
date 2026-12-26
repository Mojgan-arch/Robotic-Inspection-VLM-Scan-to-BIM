# P-01 final development benchmark

The report joins existing evidence without running inference or sending commands. It compares two builds of one resumed Gazebo inspection. Independent acquisition validation is still pending. The fixed cohort is intentional.

## Reproduce from the repository root

Use Python 3.11+, NumPy and IfcOpenShell. The laptop environment used Python 3.12.10 and IfcOpenShell 0.9.0.post1.

~~~powershell
.venv/Scripts/python.exe -B src/scan_bim/final_benchmark/benchmark.py
.venv/Scripts/python.exe -B src/scan_bim/final_benchmark/test_benchmark.py
~~~

Keep outputs/integrated_bim/fresh_v3819m66 and recorded_n9sooprv including onboard.zip, status, delivery, inspection, geometry outputs and IFC. Retain the recorded_ysh6uiu6 failure status for provenance. Other inputs are industrial_environment/reference_ifc/hall_v07.ifc, outputs/vlm/reliability/{observations,decisions}.csv and outputs/vlm/ablation/paired.csv. Do not refresh this cohort by silently replacing files.

Open outputs/final_benchmark/index.html offline. Extract P01_portfolio.zip together to preserve the relative links in its GitHub README. APPLICATION.md contains a draft CV entry and an interview example. The report directory is ignored by Git. Review the selected assets before a future publication. No model weights, raw archives or IFC binaries are in the portfolio ZIP.

## Results and limitations

Both selected builds agree on all 37 dimensions. Recomputed centre RMSE decreased from 8.49 to 3.11 mm across 16 solids. Dimension MAE decreased from 5.80 to 2.84 mm. All five internal links matched. The east wall band P95 of 376.2 mm warrants further registration review. Flow and downstream piping remain unverified.

Five tests passed. Earlier prompt interventions each gave two correct stage labels on four observations. The separate 40 policy combinations reused images and cannot establish mission success rates. The next evaluation should predefine new layouts and negative cases, collect fresh missions including failures and obtain blind independent labels before scoring. The public report describes a development result.
