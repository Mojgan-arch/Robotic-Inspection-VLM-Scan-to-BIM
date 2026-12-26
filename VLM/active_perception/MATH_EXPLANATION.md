# Projection and evidence selection

Four pedestal centers in the simulation have horizontal coordinate \(x_j=4.5+7j\) metres for j from 0 to 3. This fixture layout is excluded from transcription. Each plate is 0.50 by 0.15 m. A 5 by 7 glyph uses 16 mm cells. Two observers at lateral offsets of plus or minus 0.32 m and a nominal forward separation of 1.25 m point toward each pedestal.

\[
\psi=\operatorname{atan2}(1.25,-d_x),\qquad
f_x=1280/(2\tan(1.25/2)).
\]

Yaw and horizontal field of view are in radians. A pinhole approximation gives about 887 pixels focal length and a 333 pixel plate width at 1.29 m with cosine foreshortening of 0.97. These estimates assume a centered plate and ignore pitch. Calibration instead uses orthographic scale 1100 pixels/m, so a frontal plate spans 550 pixels and the 0.55 rad sample spans about 469 pixels.

```python
yaw = np.arctan2(1.25,-dx)
```

For an unsigned 720 by 1280 by 3 RGB array, the detector selects yellow pixels in the lower central window. The bounding rectangle must have width between 180 and 620 pixels, height between 55 and 220 pixels and aspect ratio between 2.2 and 4.6. Yellow occupancy must exceed 0.42. For example 20000 selected pixels in 320 by 100 yield 0.625. These are engineering assumptions for this fixture.

```python
mask = (r>140)&(g>120)&(b<100)
```

Each of four stations consumes one observation and optionally a second when the first is missing or matches the requested code. The policy therefore inspects four to eight views. Duplicate RGB hashes cannot supply a second vote. A unique pair of target matches with no conflict or unresolved station yields TAG_MATCH. Disagreement or multiple matching stations require human review. Otherwise another inspection is needed. A second view cannot eliminate shared OCR bias.

```python
if votes == [target,target]:
    found.append(j)
```

The observed labeled exact-match rate was 5/5. One blank was rejected. These fixtures share one font and do not estimate performance on independent cameras.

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
