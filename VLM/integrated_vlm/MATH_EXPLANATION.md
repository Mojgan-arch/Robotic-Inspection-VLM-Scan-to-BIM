# From camera frames to an inspection decision

## Association

Each recorded RGB array has shape $480\times640\times3$ and each point matrix has shape $N_i\times3$ in metres. The Go2 adapter checks timestamp equality in nanoseconds within each RGB-D pair. Let $p$ be a camera point as a row vector, $Q$ the $3\times3$ rotation of the recorded camera and $c$ its position in metres. With pedestal axes $R$ and offset $t$, the local point and camera are

$$p_L=(pQ^\top+c)R^\top-t,\qquad c_L=cR^\top-t.$$

This assumes a unit quaternion, a rigid pedestal and the recorded simulator calibration. For identity rotations and zero offset a camera at $(1,0,0)$ maps $(0.5,0,0)$ to $(1.5,0,0)$ m. The vectorized implementation uses the skew matrix of the quaternion vector part.

~~~python
world = xyz[brown]@(np.eye(3)+2*w*skew+2*skew@skew).T+camera
_,rotation,offset = fusion.align(world)
row["local_eye"] = (camera@rotation.T-offset).tolist()
~~~

The horizontal cue is $u_n=\operatorname{round}(1000\,\operatorname{median}(u)/639)$ on the foreground mask. A median of 319.5 pixels gives 500. The planner tolerates a difference of 250 normalized units for later associations. The masked median is a proxy for the assembly center. Only earlier timestamps with pedestal displacement at most 0.30 m form the memory prior.

## Repeated readings and independent views

Three responses per available crop give category frequencies $p_k=n_k/3$ and entropy $H=-\sum_{k:p_k>0}p_k\log_2 p_k$ in bits. Two matching valid IDs and one unknown give $H=0.9183$ bits. Repeated invalid outputs also have zero entropy. Agreement measures consistency, with no calibrated interpretation as correctness.

~~~python
from math import log2
H = -sum(p*log2(p) for p in (2/3,1/3))
~~~

Two votes for a valid ID are required with no competing valid ID. A single competing identifier anywhere escalates to human review. For a supporting pair $i,j$ both IDs must be P-01, full images and crops must differ, $\|c_i-c_j\|_2\ge0.35$ m and $\|b_i-b_j\|_2\le0.30$ m for pedestal positions $b$. The onboard assessor additionally compares every pedestal with A. For example, 0.50 m separation and 0.12 m base disagreement pass the distance tests.

## Component evidence

Each of 64 grid shifts uses a 0.01 m voxel width and offsets in $\{0,0.25,0.5,0.75\}^3$ voxel units. A component with $n$ occupied cells and $m$ cells shared by at least two views has overlap $s=m/n$ or zero for an empty set. A shift passes at $n\ge30$ and $s\ge0.30$. Support requires the centered shift, a median of at least 0.30 and more than 32 passes. These are sensitivity tests on the same data. The measured base had $5225/12424=0.4206$ centered overlap and 60 passes. Its unshifted overlap was only 0.2718.

~~~python
supported = (12424 >= 30 and 5225/12424 >= .30 and .41927 >= .30 and 60 > 32)
~~~

The final gate takes the conjunction of independent identity, six supported and visible groups, at least two planner candidates, no held task and joint completion. Manual review has priority. The eight counterfactual checks run after this decision and cannot add evidence. Future work should calibrate thresholds against separately labeled missions and vary camera poses.


## Independent replay of V3.1

In episode 214855, the lab vote counts for exact P-01 were (2, 0, 3) and the laptop counts were (0, 0, 3). The following example counts eligible stations before spatial pairing.

~~~python
lab = sum(n >= 2 for n in (2,0,3))
laptop = sum(n >= 2 for n in (0,0,3))
~~~

Two eligible stations give one possible pair. A single station gives zero pairs. The exact strings p-01 and F-01 both fail validation. A lower-case reading changing the outcome is evidence of sensitivity to the transcription rule. It does not establish a hardware cause.
The unshifted base grid differed by one shared cell (4681 versus 4680 out of 12177). Median overlaps and all six 64/64 pass counts were identical across runs.
