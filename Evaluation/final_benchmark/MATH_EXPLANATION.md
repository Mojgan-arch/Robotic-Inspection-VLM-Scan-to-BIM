# Paired geometry and vision metrics

Compare the registered original and refined solids in the same hall frame. For N matched pairs of three-dimensional axial midpoints in metres define \(e_i=1000\|p_i-q_i\|_2\) in mm. The centre RMSE is \(\sqrt{\sum e_i^2/N}\). For M corresponding scalar measurements in mm, MAE is \(\sum|y_j-x_j|/M\). Here N is 16 and M is 37. The nominal taper orientation is normalized in the shared evaluator.

~~~python
distances=np.array([r["center_mm"] for r in subset])
center_rmse_mm=float(np.sqrt(np.mean(distances**2)))
dimension_mae_mm=float(abs(errors).mean())
~~~

For a positive baseline b and refined error a in the same units, relative reduction is \(100(1-a/b)\) percent. Thus 8.494661 to 3.110123 mm gives 63.39 percent. The tail length error fell from 50.00 to 4.56 mm. Surface fit residuals are separate quantities.

~~~python
reduction={k:100*(1-after[k]/before[k]) for k in ("center_rmse_mm","dimension_mae_mm","dimension_max_mm")}
~~~

For a view v, count \(c_v=\sum_{j=1}^3 [t_{vj}=\mathrm{P01}]\) using the exact literal P-01. The results are (1,3,3). The first view fails the two-vote rule. B and C provide two distinct matches. Repeated calls share pixels.

~~~python
plates=[sum(t["tag"]=="P-01" for t in r["trials"]) for r in vision["frames"]]
~~~

The earlier reliability set has 36 readable trials from 12 inputs and 12 accepted inputs out of 17. Expected-action agreement is 40/40 across reused pairs. Neither denominator is a count of missions. No confidence interval over independent scenes can be inferred. Future work should sample independent episodes and group repeats by episode.
