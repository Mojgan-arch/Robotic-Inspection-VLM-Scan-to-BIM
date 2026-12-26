# P-01 inspection and reconstruction evidence

[Project overview](README.md) · [Archived inspection](VLM/inspection.json) · [Reconstructed IFC4](Scan-to-BIM/P01.ifc)

## From a robot observation to a model

| Stage | Evidence | What it establishes |
|---|---|---|
| Navigation | [Trajectory](Robotics/track.csv) and [event log](Simulation%20Blender/blender_film/evidence.json) | The edited route joins two sessions. The gap after A has no measured trajectory. |
| Identity | [View A](VLM/view_A.png), [B](VLM/view_B.png) and [C](VLM/view_C.png) | A contributed pipe geometry. B and C agreed on the plate and met the separation checks. |
| Reconstruction | [Fusion](VLM/pump_review/) and [registration](Scan-to-BIM/global_registration/) | D455 points support the solids. Wall controls place them in the hall. The displayed LiDAR arcs illustrate surrounding obstacles. |
| Verification | [Reference comparison](Evaluation/bim_accuracy/) | The comparison checks corresponding solids, dimensions and internal connections after fitting. |

## Simulation results

![Before and after geometry refinement](Evaluation/errors.svg)

| Measurement | Before | After | Reduction |
|---|---:|---:|---:|
| Centre RMSE · 16 solids | 8.49 mm | 3.11 mm | 63.4% |
| Dimension MAE · 37 sizes | 5.80 mm | 2.84 mm | 51.1% |
| Largest dimension error | 50.00 mm | 14.35 mm | 71.3% |

All five internal connections matched as undirected pairs. The largest remaining dimension error was the casing foot width. The inspection returned **TAG_MATCH** and **COMPLETE** under the simulation rules. Formal approval remains false.

[All 37 measurements](Evaluation/dimensions.csv) · [Machine-readable results](Evaluation/results.json) · [Ablation and reliability](Evaluation/)

## Interpreting the errors

Centre RMSE measures the distance between corresponding solid centres. Dimension MAE averages absolute differences in individual sizes. The two metrics use different sample counts. The largest error in each column may belong to a different dimension.

For example, the rounded centre errors give a relative decrease of approximately 63 percent.

$$
100(1-3.11/8.49) = 63.37\%
$$

~~~python
print(round(100 * (1 - 3.11 / 8.49), 2))
~~~

## Limitations

This development benchmark uses one resumed simulation. The same scene informed refinement and evaluation. Wall geometry supplied registration controls. The east wall band had a 376 mm 95th-percentile residual, so the component errors should not be interpreted as whole-building accuracy. Flow direction, downstream piping and hardware operation remain unverified. A useful next test would repeat acquisition in an unseen layout with independently labelled assets.
