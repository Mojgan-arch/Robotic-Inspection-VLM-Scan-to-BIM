# Visual reasoning implementation walkthrough

Follow the commands in README.md. Python owns the temporal boundary, input verification and review logic. Local Ollama runs Qwen3-VL 4B. NumPy handles the camera transform. The HTML report embeds all images and requires no network connection.

1. run() visits the memory records in order. The prior context is rebuilt from the stored episode, without adding any new model results to the historical labels. The image digest must match. Replay is teacher-forced by the previous stage's observations.
2. observe(image,prior,infer=api) supplies one image plus metadata. The JSON schema requests visibility, relative horizontal centre, proposed intent, a relationship, an alternative interpretation, an evidence gap and another visual check. A length finish permits one larger request. Incomplete or invalid observations fail before review.
3. build(archive) checks the stored hashes and timestamp association. project(point,pose,K) uses the nearest previous surface and current camera pose from the NPZ. There is no Gazebo evaluation pose.
4. audit(obs,expected,has_prior) compares visibility with intent and checks horizontal agreement where available. Inconsistent labels and unclear observations produce CLARIFY. The check cannot validate free-text component claims.
5. render(rows) places the reported centre and prior projection on the current image. The heading badge is the reviewed intent. Original visibility and intent are retained below the image.

~~~python
prior=context(m,t,*pose,["LEFT","FORWARD","RIGHT"])
~~~

~~~python
if status not in ("New candidate","Position consistent","No current detection"):
    action="CLARIFY"
~~~

## Mathematics-to-Code Implementation Map

Mathematical Concept | Implementation | Source File | Function/Class | Line Range | Library/Engine
---|---|---|---|---|---
Constrained observation | Typed JSON and retry cap | reason.py | observe | 28-48 | Ollama, Python
Causal cutoff | Earlier pose and memory lookup | reason.py | run | 51-66 | spatial_memory
Inverse pose and projection | Pixel and frustum check | review.py | project | 9-17 | NumPy
Absolute residual | Conflict screening | review.py | audit | 20-49 | Python
Observation binding | Check digest references and time | review.py | build | 52-71 | zipfile, NumPy
Normalized horizontal coordinates | Overlay two estimates | review.py | render | 74-94 | HTML and CSS

Six tests cover projection, conflict thresholds, missing targets, invalid responses, retry limits and temporal isolation. The next evaluation should vary viewpoint and compare decisions on held-out episodes.
