# Evidence, geometry and evaluation

For each of three images, use three seeded transcriptions. At least two exact P-01 tags establish a view match unless another valid asset tag conflicts. A null transcription is an abstention. For example, P-01, null, P-01 yields one accepted observation, not three independent trials.

~~~python
tags=[x["tag"] for x in trials]
other=next((x for x in tags if x and x!="P-01"),None)
~~~

The existing consensus function requires two matching distinct images with camera separation at least 0.35 m and pedestal disagreement at most 0.30 m. The existing joint inspection also checks pedestal agreement. Each of six components needs both visual and geometric evidence. For Boolean identity I, joint completion C, visual labels V and geometric support G, release is

\[
D=I\land C\land\bigwedge_{k=1}^{6}(V_k\land G_k).
\]

One unclear component therefore prevents release even when identity matches. This is a Boolean decision rather than a calibrated probability.

~~~python
all(result["vlm"][k]=="VISIBLE" and result["support"][k]["supported"] for k in names)
~~~

RGB-D samples become N by 3 points in metres. The local pump is fitted from 10 mm voxel centroids. For a registered 4 by 4 transform T the three-dimensional hall coordinates are \(Rp+t\). The pipe and support refinements use measured local contours. The final model is frozen before reference equipment comparison. See the scan_to_bim, global_registration, pipe_reconstruction and geometry_refinement stage notes for worked fits.

For 16 matched extrusion midpoints and 37 scalar dimensions calculate \(1000\sqrt{\sum_i\|p_i-q_i\|^2/16}\) and \(1000\sum_j|d_j-d_j^*|/37\) in mm. The reference tail length of 320 mm versus 315.44 mm yields a 4.56 mm absolute error. The earlier assessment is isolated from fit parameters. A SHA-256 equality check binds the evaluated model to the delivered bytes.
