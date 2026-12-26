"""Construct an evidence task graph and a portable offline report."""
import base64, html, json, hashlib
from planner import INPUT, OUT, ROOT, TASKS, branch


def hierarchy(events):
    accepted=set()
    nodes=[]
    for key,label,requires in [
            ("find","Locate a possible pump",[]),
            ("match","Associate two observations",["find"]),
            ("identity","Verify Pump 01 from an independent identifier",["match"]),
            ("inspect","Verify component evidence",["identity"]),
            ("report","Release an asset-specific report",["inspect"])]:
        nodes.append(dict(id=key,label=label,requires=requires,children=[]))
    for e in events:
        stage=e["stage"]
        if stage in ("COMPARE","INSPECT"):
            accepted.add(e["view"])
        task=e["suggestion"]["task"]
        if task!="HOLD" and task not in TASKS[stage]:
            raise ValueError("Invalid task membership")
        parent={"SEARCH":0,"CLARIFY":1 if accepted else 0,"COMPARE":1,"INSPECT":3}[stage]
        nodes[2 if task=="CHECK_NAMEPLATE" else parent]["children"].append(dict(view=e["view"],task=task,
            state="held" if task=="HOLD" else "proposed",question=e["suggestion"]["evidence_goal"]))
    done=set()
    if accepted:
        done.add("find")
    if len(accepted)>=2:
        done.add("match")
    for n in nodes:
        n["state"]="supported" if n["id"] in done else (
            "ready" if set(n["requires"])<=done else "blocked")
    return dict(nodes=nodes,first_open=next(n["id"] for n in nodes if n["state"]=="ready"),
                clarification_required=bool(events and (events[-1]["stage"]=="CLARIFY"
                        or events[-1]["suggestion"]["task"]=="HOLD")))


def build():
    plan=json.loads((OUT/"plan.json").read_text())
    rows=json.loads(INPUT.read_text())
    if [r["view"] for r in rows]!=[e["view"] for e in plan["events"]]:
        raise ValueError("Mismatched replay")
    cards=[]
    accepted=set()
    for r,e in zip(rows,plan["events"]):
        if branch(r,accepted)!=e["stage"]:
            raise ValueError("Stale branch")
        accepted=set(e["accepted_views"])
        image=(ROOT/r["image"]).read_bytes()
        if hashlib.sha256(image).hexdigest()!=r["sha256"]:
            raise ValueError("Image mismatch")
        src=base64.b64encode(image).decode()
        o=r["observation"]
        question=html.escape(e["suggestion"]["evidence_goal"])
        task=e["suggestion"]["task"].replace("_"," ").title()
        gap=r["review"]["gap"]
        distance="No prior projection" if gap is None else f"Horizontal gap {gap/10:.1f}%"
        cards.append(f"""<article><img src="data:image/png;base64,{src}" alt="Recorded camera view">
        <div><small>{html.escape(e['view']).upper()} &nbsp; / &nbsp; {distance}</small>
        <h2>{task}</h2><p>{question}</p>
        <p class="muted">Model observation | {html.escape(o['relation'])}</p>
        <footer>{html.escape(o['visibility'])} | raw {html.escape(e['raw'])} | <b>{e['stage']}</b></footer></div></article>""")
    graph=hierarchy(plan["events"])
    (OUT/"hierarchy.json").write_text(json.dumps(graph,indent=2))
    steps="".join(f"""<li class="{n['state']}"><small>0{i} / {n['state'].upper()}</small>
        <strong>{n['label']}</strong></li>""" for i,n in enumerate(graph["nodes"],1))
    page=(ROOT/"src/scan_bim/task_planning/template.html").read_text(encoding="utf-8-sig")
    (OUT/"index.html").write_text(page.replace("@steps",steps).replace("@cards","".join(cards)),encoding="utf8")


if __name__=="__main__":
    build()
