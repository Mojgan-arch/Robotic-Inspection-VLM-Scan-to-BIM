# Geometry, ablation and reliability

[Project](../README.md) · [Evidence](dimensions.csv) · [Mathematics](MATH_EXPLANATION.md) · [Code](CODE_WALKTHROUGH.md) · [File index](../FILE_INDEX.md)

Compare reconstructed solids with the pinned reference only after fitting. Centre RMSE fell from 8.49 to 3.11 mm across 16 solids. Each of the four ablation variants matched 2 of 4 cases, so the small set shows no gain. Reliability accepted 12 of 17 trials. The 40 reused combinations yielded 8 TAG_MATCH, 12 OTHER_ASSET, 16 REINSPECT and 4 HUMAN_REVIEW outcomes. These combinations share observations. Collect a held-out test set next.

## Reproduction

From the repository root, install [the offline dependencies](../requirements.txt), then run `python replay.py` for the recorded IFC report or `python charts.py` for the archived charts. Historical stage commands use the original workspace layout. The replay recreates that layout under `.work`. Live simulation and film rendering are separate workflows.

## Modules

- [bim_accuracy](bim_accuracy/)
- [final_benchmark](final_benchmark/)
