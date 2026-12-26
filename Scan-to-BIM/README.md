# Pump reconstruction and registration

[Project](../README.md) · [Evidence](P01.ifc) · [Mathematics](MATH_EXPLANATION.md) · [Code](CODE_WALKTHROUGH.md) · [File index](../FILE_INDEX.md)

Follow [fitting](scan_to_bim/), [registration](global_registration/), [connections](pipe_reconstruction/) and [refinement](geometry_refinement/). Registered RGB-D points support a model with six component proxies, three fittings and two pipe segments. Wall controls anchor the assembly. Survey independent controls before reporting absolute accuracy.

## Reproduction

From the repository root, install [the offline dependencies](../requirements.txt), then run `python replay.py` for the recorded IFC report or `python charts.py` for the archived charts. Historical stage commands use the original workspace layout. The replay recreates that layout under `.work`. Live simulation and film rendering are separate workflows.

## Modules

- [geometry_refinement](geometry_refinement/)
- [global_registration](global_registration/)
- [integrated_bim](integrated_bim/)
- [pipe_reconstruction](pipe_reconstruction/)
- [scan_to_bim](scan_to_bim/)
