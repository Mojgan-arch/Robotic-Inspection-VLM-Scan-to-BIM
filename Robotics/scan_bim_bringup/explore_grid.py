"""Sensor-only local frontier planning for the simulated Go2."""
import math
from collections import deque
import numpy as np
from frontier_check import window


def observed(shape, sensor, angles, ranges, resolution, grid=None):
    """Trace finite returns in map coordinates, stopping short of endpoints."""
    y, x = sensor
    mask = np.zeros(shape, bool)
    ok = np.isfinite(ranges) & (ranges >= .45) & (ranges <= 20)
    a, d = angles[ok], ranges[ok]
    t = np.arange(0, 3.0, resolution / 3)
    i = (y + np.sin(a[:, None])*t/resolution)
    j = (x + np.cos(a[:, None])*t/resolution)
    i, j = np.floor(i).astype(int), np.floor(j).astype(int)
    valid = (t < d[:, None]-.15) & (i>=0) & (j>=0) & (i<shape[0]) & (j<shape[1])
    if grid is not None:
        blocked = np.zeros_like(valid)
        blocked[valid] = grid[i[valid], j[valid]] > 0
        valid &= ~np.maximum.accumulate(blocked, axis=1)
    mask[i[valid], j[valid]] = True
    return mask


def plan(grid, start, s, evidence, visits, yaw):
    free = grid == 0
    # Fill only small interior gaps with ray evidence. Never overwrite costs.
    gaps = (grid == -1) & evidence & (window(free, 2) >= 16)
    usable = free | gaps
    r = math.ceil(.45/s)
    clear = window(usable, r) == (2*r+1)**2
    frontier = usable & (window(~usable & (grid == -1), 1)>0)
    gain = window(frontier, r+math.ceil(.65/s))
    y, x = start
    if not (0 <= y < grid.shape[0] and 0 <= x < grid.shape[1] and clear[start]):
        return [], 0, int(gaps.sum())
    q = deque([(start, 0)])
    parent = {start: None}
    best, score = None, 0
    while q:
        cell, steps = q.popleft()
        i, j = cell
        length = steps*s
        angle = math.atan2(i-y, j-x)-yaw
        if length >= .35 and gain[cell] and all(math.dist(cell,v)*s>.45 for v in visits):
            value = gain[cell]*(1+.25*math.cos(angle))/(1+.35*length)
            if value > score:
                score, best = value, cell
        for nxt in ((i+1,j),(i-1,j),(i,j+1),(i,j-1)):
            if clear[nxt] and nxt not in parent:
                parent[nxt] = cell
                q.append((nxt,steps+1))
    path = []
    while best is not None:
        path.append(best)
        best = parent[best]
    return path[::-1][:1+int(1.2/s)], len(parent), int(gaps.sum())
