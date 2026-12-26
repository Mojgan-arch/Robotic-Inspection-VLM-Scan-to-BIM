## Compact decision recovery

For N permitted actions and five visual codes, the first schema allows at most $5N$ pairs before validation. Retries allow $N$ action values. For five options this gives 25 pairs and five retry values. The output cap is 128 tokens per attempt. Even a small schema can truncate.

~~~python
allowed = list(context["options"])
cues = ["clear_floor","wall","obstacle","pump","uncertain"]
~~~

# Decision attempt budget

Let f count consecutive rejected decisions. The number of observations is $N=\min(1+f,3)$ per decision, dimensionless. At two failures followed by success, three frames are acquired with two additional 0.7 s settling intervals, totaling 1.4 s before inference and capture costs. No independence of observations is assumed.

~~~python
for attempt in range(3):
    if attempt:
        hold()
    pose,stamp,scan,image = photo()
~~~

# Closed-loop autonomous inspection – Math Explanation

[Stage overview](README.md) · [Mathematics](MATH_EXPLANATION.md) · [Implementation](CODE_WALKTHROUGH.md)

## Viewpoint feedback

A look of 63.59 degrees is limited to 30 degrees per decision. Each subsequent angle comes from a new observation. For estimated planar body positions in metres, suppress a repeat check while $\|x-x_{last}\|_2<0.40$. A shift has a maximum length of 0.8 m subject to the same clearance tests. This proposal cannot guarantee an independent camera baseline.

~~~python
shift = bool(last and "xy" in last and math.dist(xy,last["xy"])<.40)
budget = .8 if shift else min(2.4,remaining-2.)
~~~

For camera and pedestal estimates $c_i,b_i\in\mathbb R^3$ in a common odometry frame, require two distinct crop hashes with P-01, $\|c_i-c_j\|_2\ge0.35$ m and $\|b_i-b_j\|_2\le0.30$ m. Another valid label takes precedence and requests review. Archived A and B give approximately 0.789 m and 0.034 m respectively. Geometry alone cannot validate text.

~~~python
baseline = math.dist(a["camera"],b["camera"])
disagreement = math.dist(a["pedestal"],b["pedestal"])
~~~

The controller samples lidar strips before each translation. The search corridor comes from past scan odometry. See README.md for experiment limits and CODE_WALKTHROUGH.md for source ranges.
