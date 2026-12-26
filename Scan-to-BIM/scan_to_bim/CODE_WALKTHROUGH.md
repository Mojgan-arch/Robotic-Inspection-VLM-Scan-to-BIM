# Implementation walkthrough

Run the README command with the archived continuation. Python checks the input digest. The project reuses the camera alignment and primitive fitting code. IfcOpenShell manages IFC4 entities, SI units, placement, relationships and tessellation.

1. reconstruct(source) reads synchronized A, B and C records. The existing fusion code assigns six classes and balances observations per voxel.
2. build(model,path) assigns each primitive to one proxy by class. The parent records the hash, local frame and lack of formal approval.
3. verify(path,model) reopens the serialized asset. Schema errors, wrong units, incorrect component membership, a mismatched source digest or excessive bounding differences interrupt the run.

~~~python
xyz,ids,seen=fusion.pool(points,views,fusion.split(points)[0])
items.append(f.createIfcExtrudedAreaSolid(profile,pos,direction([0,0,1]),h))
np.testing.assert_allclose(fn(actual,0),fn(expected,0),atol=.001,rtol=0)
~~~

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
View-balanced centroid | Per-view sums and votes | ../pump_review/fusion.py | pool | 79–95 | NumPy
Sample split and fitting | Per-class permutation | export.py | reconstruct | 20–49 | NumPy
Primitive surfaces | Fit boxes and circular arcs | ../pump_review/parametric.py | fit | 29–88 | NumPy
Profile extrusion | Convert centre to starting plane | export.py | build | 75–98 | IfcOpenShell
Extent tolerance | Compare each part in metres | export.py | verify | 100–117 | IfcOpenShell and NumPy

All six extents passed at 1 mm tolerance. The HTML preview renders the fitted parameters separately from IFC. Extent tests do not establish topology or port connectivity. Next add independent hall registration tests.
