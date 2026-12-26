"""Deterministic grid-phase ensemble with a centered reference."""
import itertools
import numpy as np
from onboard_io import fusion


def measure(points, views, labels, phase):
    _, ids, seen = fusion.pool(points + np.asarray(phase)*.01, views, labels)
    parts = {}
    for i,name in enumerate(fusion.NAMES[1:],1):
        hits = seen[ids == i].sum(1)
        n = len(hits)
        common = int((hits >= 2).sum())
        parts[name] = dict(cells=n, common=common, shared=common/n if n else 0.)
    return parts


def passed(p):
    return p["cells"] >= 30 and p["shared"] >= .30


def summarize(samples, centered):
    if len(samples) != 64:
        raise ValueError("Incomplete grid ensemble")
    values = [p["shared"] for p in samples]
    median = float(np.median(values))
    passes = sum(map(passed,samples))
    return dict(original=samples[0], centered=centered, median=median,
                minimum=min(values), maximum=max(values), passes=passes,
                supported=passed(centered) and median>=.30 and passes>32)


def ensemble(points, views, labels):
    if not np.isfinite(points).all() or set(np.unique(views)) != {0,1,2}:
        raise ValueError("Need three finite views")
    trials = [dict(phase=phase, parts=measure(points,views,labels,phase))
              for phase in itertools.product((0,.25,.5,.75),repeat=3)]
    centered = next(t["parts"] for t in trials if t["phase"]==(.5,.5,.5))
    summary = {k:summarize([t["parts"][k] for t in trials],p) for k,p in centered.items()}
    return summary, trials
