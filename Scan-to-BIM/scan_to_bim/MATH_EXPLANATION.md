# Geometry and internal consistency

The inputs are three aligned point arrays in metres with three columns. The D455 association and pedestal fit use onboard_io.locate and fusion.align. The frame origin is the front midpoint on the top plane. Each 10 mm cell averages per-view centroids with equal weight. Cells without a strict majority are excluded.

For a component with N centroids, reserve \(n=\lfloor N/5\rfloor\) after permutation with seed 42. For example, 428 shaft cells yield 85 validation samples. Registration and segmentation use all views, so this split only tests fitting consistency.

~~~python
n=len(q)//5
train.append(q[n:])
test.append(q[:n])
~~~

A profile extrudes along a unit vector \(u\in\mathbb R^3\) for height \(h\) metres from \(s=c-hu/2\). For the casing, the centre x coordinate is -627.75 mm and length is 499.40 mm. The start is -877.45 mm along local X. The IFC length unit is the metre.

~~~python
normal=np.eye(3)[axis]
start=np.array(obj["center"])-normal*h/2
~~~

For each withheld point, take the minimum unsigned distance to a matching primitive surface. For millimetre residuals \(e_i\), \(\mathrm{RMSE}=\sqrt{\sum_i e_i^2/n}\). The pooled RMSE is 1.195 mm. This one-way statistic cannot evaluate hidden faces or absolute positioning. Independent control measurements are needed next.

~~~python
rmse_mm=float(np.sqrt(np.mean(e**2)))
~~~
