# Evidence and decision mathematics

The three 640 by 480 RGB frames use pixel coordinates measured from the upper left. A component region is a four-vector of left, top, right and bottom bounds. Upstream verification supplies a 6 by 3 matrix of dimensionless containment ratios, with missing entries when a region cannot be scored.

\[
S_{ki}=1[c_{ki}\text{ observed and }c_{ki}\ge 0.60].
\]

A region can support a visible part without establishing its condition. For the shaft or coupling, the ratios are missing, 1 and 1, yielding B and C. Across the six classes there are 17 supported view-class pairs out of 18. The separate upstream support gate also requires multi-view voxel agreement.

```python
views = {k:[i for i, score in zip("ABC", p["ratios"]) if score is not None and score >= .6]
         for k,p in audit["parts"].items()}
```

With a model recommendation M, a veto flag V, reviewer identity approval I, component support S and upstream completion C, the following ordered categorical rule is dimensionless.

\[
D=\begin{cases}
\text{RESOLVE_CONFLICT} & V\\
\text{REQUEST_EVIDENCE} & \neg I\lor\neg S\\
\text{REVIEW} & M=\text{READY}\land\neg C\\
M & \text{otherwise}.
\end{cases}
\]

The first applicable row wins. With V false, I false and S true, even a READY recommendation results in REQUEST_EVIDENCE. Model text is advisory. No probability of equipment failure is estimated.

```python
if evidence["vetoes"]:
    return "RESOLVE_CONFLICT"
if not evidence["identity_verified"] or not evidence["all_supported"]:
    return "REQUEST_EVIDENCE"
```

Ollama duration in seconds equals total_duration in nanoseconds divided by one billion. The first call took 91.495 s including model loading within the API request. One observation cannot estimate steady-state throughput.
