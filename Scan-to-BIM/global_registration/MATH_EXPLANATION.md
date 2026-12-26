# Level rigid registration

Each stationary view supplies an N by 3 cloud in metres. Convert each sensor using its recorded pose and reuse the camera-derived pedestal transform. The pedestal front midpoint on its top plane is the local origin. Assume level axes and a small initial yaw error.

The west and south interior faces and the floor top supply the control vector \(c=(0.2,0.2,0)^T\) m. Select dominant 50 mm histogram bins in separated negative-axis regions with a 90 mm half-window. For wall regressions \(x=m_w y+b_w\) and \(y=m_s x+b_s\), estimate \(\theta=\arctan((m_w-m_s)/2)\) radians per view and use the median angle. The sign follows from the first two rows of the local-to-hall rotation.

~~~python
slopes=[np.polyfit(west[:,1],west[:,0],1)[0],-np.polyfit(south[:,0],south[:,1],1)[0]]
R=rotation(np.median([a for _,a in fits]))
~~~

For each view and plane i, compute \(t_i=c_i-\mathrm{median}_{p\in P_i}(R_{i,:}p)\). Use componentwise medians across views. With \(R\in SO(3)\) and \(t\in\mathbb R^3\), the 4 by 4 transform maps \(p\mapsto Rp+t\). For example, local (1,0,0) m maps to approximately (5.49941,7.50282,0.16007) m.

~~~python
offsets=np.array([control-[np.median(p@R[i]) for i,p in enumerate(parts)] for parts,_ in fits])
t=np.median(offsets,axis=0)
~~~

The east plane is excluded from fitting. Report absolute residuals \(1000|x-29.8|\) mm for all transformed samples beyond 29.3 m. The per-view signed median gate is 0.1 m. This broad selection explains why the reported tail requires investigation. It does not measure pump position error. See README for observed values and planned checks.
