# Recorded plate verification – Math Explanation

[Stage overview](README.md) · [Mathematics](MATH_EXPLANATION.md) · [Implementation](CODE_WALKTHROUGH.md)

Source files are in the parent module. Run project commands from the repository root unless specified. [Shared prerequisites and historical context](../MATH_EXPLANATION.md).

## Pair consensus on the captured RGB arrays

Let t be a length-eight vector of transcriptions, with missing readings represented by null. For station j the agreement indicator is

\[
a_j=1[t_{2j}=t_{2j+1}\ne\varnothing],\quad j=0,1,2,3.
\]

Contradictions take priority. Missing tokens require another inspection. Four different codes across four agreeing pairs including the target are required for TAG_MATCH. This checks internal consistency. It cannot detect a common reading error in both views.

```python
votes = list(zip(tags[::2], tags[1::2]))
if any(a and b and a != b for a,b in votes):
    return "HUMAN_REVIEW"
```

In this recording the first pair read P-01 twice and the sum of agreement indicators was 4. Eight transcriptions consumed 79.625 seconds. The five adaptive observations were reused during the full audit. No second OCR vote was created by caching.
