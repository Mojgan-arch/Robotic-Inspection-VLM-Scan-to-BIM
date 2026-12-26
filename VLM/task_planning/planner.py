"""Offline hierarchical evidence planner. No motion interface."""
import json, sys, hashlib
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"ros2_ws/src/scan_bim_bringup/mission01/visual_nav"))
from local_nav import api
from policy import MODEL

OUT=ROOT/"outputs/vlm/task_planning"
INPUT=ROOT/"outputs/vlm/visual_reasoning/review.json"
TASKS={
 "SEARCH":["CHECK_OTHER_VIEW","CHECK_OCCLUSION"],
 "CLARIFY":["REVIEW_ASSOCIATION","REQUEST_CLEAR_VIEW"],
 "COMPARE":["COMPARE_HOUSING","COMPARE_SHARED_BASE"],
 "INSPECT":["CHECK_COUPLING","CHECK_DRIVE","CHECK_PIPE_JOINT","CHECK_NAMEPLATE"]}
PAIR={"visible":"INSPECT","absent":"SEARCH","uncertain":"CLARIFY"}


def branch(row,accepted):
    obs=row["observation"]
    state=obs["visibility"]
    expected=row["review"]["expected_x"]
    known=row["prior"]["landmarks"]
    if state=="uncertain":
        return "CLARIFY"
    if state=="absent":
        return "CLARIFY" if expected is not None or accepted else "SEARCH"
    if state!="visible" or not 0<=obs["center_x"]<=1000:
        raise ValueError("Invalid detection")
    if not known and not accepted:
        return "COMPARE"
    if len(known)!=1 or not accepted.intersection(known[0]["views"]):
        return "CLARIFY"
    if expected is None or abs(obs["center_x"]-expected)>250:
        return "CLARIFY"
    return "INSPECT"


QUESTIONS={
    "CHECK_OTHER_VIEW":"Can another view show a pump housing and drive on one base?",
    "CHECK_OCCLUSION":"Could a tank or column be hiding the assembly?",
    "REVIEW_ASSOCIATION":"Does the housing match the prior location and surrounding pipework?",
    "REQUEST_CLEAR_VIEW":"Which visible feature would distinguish this machine from its neighbour?",
    "COMPARE_HOUSING":"Does the next view show the same casing and pipe arrangement?",
    "COMPARE_SHARED_BASE":"Can a second view confirm a common base under both units?",
    "CHECK_COUPLING":"Is the connection between housing and drive clearly visible?",
    "CHECK_DRIVE":"Which visible features distinguish the drive from the pump casing?",
    "CHECK_PIPE_JOINT":"Can the pipe joint be distinguished from equipment in the background?",
    "CHECK_NAMEPLATE":"Is an independent asset tag legible on this assembly?"}


def choose(facts,allowed,infer):
    choices={str(i):QUESTIONS[k] for i,k in enumerate(allowed)}
    text=("Select the most relevant visual inspection question for the missing evidence. "
          "If no pump is visible, consider occlusion or another view. "
          "Respond only with the digit of the best option. Data: "+json.dumps(facts)
          +" Options: "+json.dumps(choices))
    prompt="<|im_start|>user\n"+text+"<|im_end|>\n<|im_start|>assistant\n<think>\n\n</think>\n\n"
    raw=infer("generate",dict(model=MODEL,stream=False,raw=True,prompt=prompt,
        options=dict(temperature=0,num_ctx=4096,num_predict=12,seed=42,stop=["\n"])))
    if raw.get("done") is not True or raw.get("done_reason")!="stop":
        raise ValueError("Incomplete planner response")
    digit=raw.get("response","").strip()
    if digit not in choices:
        raise ValueError("Unapproved subtask")
    return dict(task=allowed[int(digit)],evidence_goal=choices[digit],selection=digit)


def plan(rows,infer):
    seen=[]; accepted=set(); tasks=[]; events=[]
    for row in rows:
        key=row["view"]
        if key in seen or row["prior"]["prior_views"]!=seen:
            raise ValueError("Out of order or future evidence")
        if any(set(g["views"])-set(seen) for g in row["prior"]["landmarks"]):
            raise ValueError("Future landmark")
        obs=row["observation"]
        stage=branch(row,accepted)
        allowed=[a for a in TASKS[stage] if a not in tasks] or TASKS[stage]
        facts=dict(stage=stage,allowed=allowed,prior_views=seen.copy(),previous_tasks=tasks.copy(),
                   visibility=obs["visibility"],relation=obs["relation"],missing=obs["missing"])
        try:
            suggestion=choose(facts,allowed,infer)
        except (ValueError,RuntimeError,OSError) as exc:
            suggestion=dict(task="HOLD",evidence_goal="Manual review required",error=str(exc))
        if stage in ("COMPARE","INSPECT"):
            accepted.add(key)
        tasks.append(suggestion["task"])
        seen.append(key)
        events.append(dict(view=key,raw=obs["intent"],conflict=PAIR[obs["visibility"]]!=obs["intent"],
            stage=stage,accepted_views=sorted(accepted),facts=facts,suggestion=suggestion))
        print(key,stage,suggestion,flush=True)
    return dict(mission="Find and document Pump 01",model=MODEL,events=events,
        candidate_views=sorted(accepted),identity_verified=False,mission_complete=False)


def run():
    rows=json.loads(INPUT.read_text())
    for r in rows:
        if hashlib.sha256((ROOT/r["image"]).read_bytes()).hexdigest()!=r["sha256"]:
            raise ValueError("Changed frame")
    result=plan(rows,api)
    OUT.mkdir(exist_ok=True,parents=True)
    (OUT/"plan.json").write_text(json.dumps(result,indent=2))


if __name__=="__main__":
    run()
