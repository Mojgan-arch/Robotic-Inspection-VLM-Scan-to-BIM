# Mathematics of conditional evidence fusion

The context combines three 640 by 480 RGB images with a 3-vector in nominal metres, six geometric support ratios and review flags. Fusion uses a structured prompt and Boolean constraints. No independent likelihoods or calibrated confidence scores are assumed.

For component k, let m be the fraction of its occupied cells seen by two or more cameras. Let n be the number of views whose upstream containment reaches 0.60. Unscored views contribute zero. Assisted support is

\[
s_k=1[m_k\ge0.30]\,1[n_k\ge2],\quad S=\prod_{k=1}^{6}s_k.
\]

The shaft has m = 529/727, about 0.728, and two supporting views. Its support is one. The base has m about 0.306, close to the screening boundary. The original automated flags remain visible to the model.

```python
if not 0 <= p["multi"] <= 1 or p["supported"] != (p["multi"] >= .30 and len(views) >= 2):
    raise ValueError("Inconsistent part support")
```

Let M denote the categorical VLM output. I is identity approval, P the set of pending component approvals and V the veto set. Completion is permitted exactly when

\[
1[D=\mathrm{COMPLETE}]=1[M=\mathrm{COMPLETE}]\,S I\,1[|P|=0]\,1[|V|=0].
\]

A veto always routes to human review. Otherwise a non-completion choice is preserved. An unsupported completion is redirected in order of missing support, identity and approvals.

```python
if g["vetoes"]:
    return "HUMAN_REVIEW"
if choice != "COMPLETE":
    return choice
```

For this episode S = 1, I = 0 and six approvals are pending. A hypothetical COMPLETE would become REQUEST_EVIDENCE. The model can also choose another non-completion action. API seconds equal nanoseconds divided by one billion.
