# Industrial pump hall

[Project](../README.md) · [Evidence](hall_v07.ifc) · [Mathematics](MATH_EXPLANATION.md) · [Code](CODE_WALKTHROUGH.md) · [File index](../FILE_INDEX.md)

The synthetic scene defines three tanks and four pump sets. Use the hall for scene context and specified wall controls. Keep the reference pump dimensions out of fitting. A second layout would test transfer beyond this hall.

## Reproduction

From the repository root, install [the offline dependencies](../requirements.txt), then run `python replay.py` for the recorded IFC report or `python charts.py` for the archived charts. Historical stage commands use the original workspace layout. The replay recreates that layout under `.work`. Live simulation and film rendering are separate workflows.

## Modules

- [hall](hall/)
- [simulation_validation](simulation_validation/)


## Simulation recording

[Go2 in Gazebo and RViz](Go2_Gazebo_RViz.mp4) shows the simulation interface. Use the [measurement tables](../DETAILS.md) for quantitative comparisons. Screen playback timing is independent of the sensor timestamps.
