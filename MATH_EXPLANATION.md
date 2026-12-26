# Offline replay and chart generation

[Project](README.md) · [Evidence](Evaluation/results.json) · [Mathematics](MATH_EXPLANATION.md) · [Code](CODE_WALKTHROUGH.md) · [File index](FILE_INDEX.md)

Check the figures against the archived episode. The 37 paired sizes give 2.84 mm refined mean absolute error. Rebuilding the IFC uses recorded decisions. Repeat with independent episodes before generalising.

## Calculation

$$
MAE = \frac{1}{n}\sum_{i=1}^{n}|d_i-r_i|
$$

For two scalar errors of -2 and 4 mm, the mean magnitude is 3 mm.

~~~python
sum(map(abs, [-2, 4])) / 2
~~~

From the repository root, install [the offline dependencies](requirements.txt), then run `python replay.py` for the recorded IFC report or `python charts.py` for the archived charts. Historical stage commands use the original workspace layout. The replay recreates that layout under `.work`. Live simulation and film rendering are separate workflows.

The [Blender replay evidence](Simulation%20Blender/blender_film/evidence.json) supplies scan counts. The [Gazebo hall reference](Simulation%20Rviz_Gazebo/hall_v07.ifc) supplies wall controls and evaluation geometry. The change in directory names leaves all units and error definitions unchanged.
