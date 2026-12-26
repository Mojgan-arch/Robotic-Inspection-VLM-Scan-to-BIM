# Industrial pump hall

[Project](../README.md) · [Evidence](hall_v07.ifc) · [Mathematics](MATH_EXPLANATION.md) · [Code](CODE_WALKTHROUGH.md) · [File index](../FILE_INDEX.md)

The synthetic scene defines three tanks and four pump sets. Use the hall for scene context and specified wall controls. Keep the reference pump dimensions out of fitting. A second layout would test transfer beyond this hall.

From the repository root, install [the offline dependencies](../requirements.txt), then run `python replay.py` for the recorded IFC report or `python charts.py` for the archived charts. Historical stage commands use the original workspace layout. The replay recreates that layout under `.work`. Live simulation and film rendering are separate workflows.

## equipment

The project defines the procedure below. It uses Python and IfcOpenShell for supporting operations.

~~~python
def equipment(radius=1.6, height=5.0, scale=1.0):
    """Return three vertical storage vessels and four horizontal pump sets."""
    if not all(isfinite(v) and v > 0 for v in (radius, height, scale)):
        raise ValueError("Positive finite equipment dimensions required")
    tanks = [Machine(f"TK-{i:02}", "IfcTank", (x, 15., 0.), (2*radius, 2*radius, 1.04*height),
                     {"BodyRadius_m": radius, "BodyHeight_m": height})
             for i, x in enumerate((6., 15., 24.), 1)]
    pumps = [Machine(f"P-{i:02}", "IfcPump", (x, 8., 0.), (2.6*scale, 1.*scale, 1.4*scale),
                     {"Scale": scale})
             for i, x in enumerate((4.5, 11.5, 18.5, 25.5), 1)]
    return tanks + pumps
~~~

## Mathematics-to-Code Implementation Map

| Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine |
|---|---|---|---|---|---|
| Industrial pump hall | [Source](hall/equipment.py#L19-L29) | hall/equipment.py | equipment | 19–29 | Python and IfcOpenShell |



## Simulation recording

[Go2 in Gazebo and RViz](Go2_Gazebo_RViz.mp4) shows the simulation interface. Use the [measurement tables](../DETAILS.md) for quantitative comparisons. Screen playback timing is independent of the sensor timestamps.
