"""Go2 in isolated Gazebo. Only a selected, rechecked local goal reaches drive()."""
import hashlib, json
import math
import sys
import time
from pathlib import Path
from queue import Queue
from threading import Thread
import numpy as np
import recovery
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"inspection_v3_1"))
from navigation.choices import Guide, beams, clearance, select, wrap, observe_decide
HERE = Path(__file__).resolve().parent
if not (HERE.parent/"inspection_v3_1"/"onboard_io.py").is_file():
    raise SystemExit("Install beside inspection_v3_1")
from navigation.choices import MODEL as NAV, low_texture
import resume_drive as bypass
from onboard_io import locate, consensus
from reader import read as ocr, api, MODEL
from plates import png
from assessment import assess, read_plate

HERE = Path(__file__).resolve().parent


def stationary(fn,spin):
    results = Queue()
    def worker():
        try:
            results.put(fn())
        except Exception as exc:
            results.put(exc)
    Thread(target=worker,daemon=True).start()
    end = time.monotonic()+240
    while results.empty():
        spin(.05)
        if time.monotonic()>end:
            raise TimeoutError("Inference timeout")
    result = results.get()
    if isinstance(result,Exception):
        raise result
    return result


def navigate(dest,initial,route,draw,read,spin,stop,drive,capture,node,data,receive):
    from sensor_msgs.msg import Image
    from rclpy.qos import qos_profile_sensor_data
    guide = Guide(json.loads((HERE.parent/"inspection_v3_1"/"memory.json").read_bytes()))
    node.corridor = guide
    history, evidence = recovery.load(dest)
    report = None
    best = -1.
    stuck = 0
    station_best = 0.
    station_idle = 0
    dry = sys.argv[1]=="dry"
    def snapshot():
        raw,_,stamp = read()
        p = bypass.projected(bypass.START,initial,raw)
        return p,stamp,beams(data["/scan"])
    visual = {}
    def photo():
        key = "/d455/image"
        if node.count_publishers(key)!=1:
            raise RuntimeError("Unexpected RGB graph")
        data.pop(key,None)
        sub = node.create_subscription(Image,key,receive(key),qos_profile_sensor_data)
        try:
            for _ in range(50):
                spin(.08)
                if key not in data:
                    continue
                m = data[key]
                p,t,scan = snapshot()
                stamp = m.header.stamp
                if abs(t-stamp.sec*10**9-stamp.nanosec)>.35e9:
                    continue
                im = bypass.rgb(m)
                if m.header.frame_id!="d455_camera_link" or im.shape!=(480,640,3) or np.ptp(im)<5:
                    raise RuntimeError("Invalid D455 image")
                visual["low_texture"] = low_texture(im)
                return p,t,scan,png(im)
            raise RuntimeError("Missing fresh camera frame")
        finally:
            node.destroy_subscription(sub)
    def finish(state):
        nonlocal report
        stop()
        cause = state
        if evidence:
            print("Assessing captured views",flush=True)
            if report is None:
                report = stationary(lambda:assess(dest,evidence,api),spin)
            (dest/"report.json").write_text(json.dumps(report,indent=2))
            print("Identity",report["identity"],"Coverage",report["coverage"],flush=True)
            state = report["coverage"]
        print('Termination',cause,'Result',state,flush=True)
        (dest/"status.json").write_text(json.dumps(dict(state=state,termination=cause,history=history,evidence=evidence),indent=2))
    for step in range(33,72):
        stop()
        spin(.7)
        route.clear()
        if sum(h["action"]=="CHECK" for h in history)>=4:
            return finish("REINSPECT")
        def options(pose,scan):
            ctx = guide.options(pose,*scan,history)
            ctx.update(visual)
            if report:
                ctx["inspection_feedback"] = report.get("missing",[])
            ctx["prior_reads"] = [r["tag"] for r in evidence]
            return ctx
        def hold():
            stop()
            spin(.7)
        result = observe_decide(photo,options,
            lambda im,ctx,log:stationary(lambda:select(im,ctx,api,log),spin),
            hold,dest/f"choice_{step:02}")
        if result is None:
            return finish("REINSPECT")
        pose,stamp,context,answer,stem,audit = result
        idx,_ = guide.nearest(pose[:2])
        progress = float(guide.s[idx])
        stuck = 0 if progress>best+.25 else stuck+1
        best = max(progress,best)
        station_idle,station_best,reason = watchdog(history,progress,stuck,station_idle,station_best,guide.s[-1]-progress)
        if reason:
            stop()
            stem.with_suffix(".json").write_text(json.dumps(dict(audit,answer=answer,outcome=reason),indent=2))
            return finish(reason)
        action = answer["action"]
        option = context["options"][action]
        print("VLM",step,answer,flush=True)
        row = dict(action=action,outcome="pending")
        history.append(row)
        def record(outcome):
            row["outcome"]=outcome
            stem.with_suffix(".json").write_text(json.dumps(dict(audit,answer=answer,outcome=outcome),indent=2))
        record("selected")
        theta = pose[2]+math.radians(option.get("deg",0))
        length = option.get("metres",0.)
        goal = tuple(pose[k]+length*f(theta) for k,f in enumerate((math.cos,math.sin)))
        if length:
            route.append((action,*goal))
        for _ in range(10):
            spin(.06)
            draw(read()[0])
        if dry:
            stop()
            print("DRY_NO_MOTION")
            return
        if action=="STOP":
            return finish("REINSPECT" if evidence else "MODEL_STOP")
        now,t,current = snapshot()
        if t<=stamp or math.dist(now[:2],pose[:2])>.09 or abs(wrap(now[2]-pose[2]))>.10:
            raise RuntimeError("Stale decision pose")
        if action=="CHECK":
            label = "scan_" + "ABCD"[sum(h["action"]=="CHECK" for h in history)-1]
            station_idle,station_best = 0,progress
            row["xy"] = list(map(float,now[:2]))
            capture(label)
            with np.load(dest/(label+".npz"),allow_pickle=False) as a:
                try:
                    _,_,crop,base,camera = locate(a)
                except (ValueError,IndexError):
                    record("unusable geometry")
                    raise RuntimeError("Unusable station geometry. Preserve partial scans.")

            with np.load(dest/(label+".npz"),allow_pickle=False) as a:
                stamp_ns = int(a["d455_image_stamp_ns"])
                if str(a["episode"])!=dest.name or str(a["station"])!=label or (evidence and stamp_ns<=evidence[-1]["stamp"]):
                    raise RuntimeError("Mixed or stale evidence")
            patch = b""
            reply = {"tag":None}
            if crop is not None:
                patch = png(crop)
                (dest/(label+"_plate.png")).write_bytes(patch)
                try:
                    reply = stationary(lambda:read_plate(patch,ocr,api),spin)
                except (ValueError,RuntimeError,KeyError,OSError) as exc:
                    reply = dict(tag=None,error=str(exc))
            (dest/(label+".json")).write_text(json.dumps(reply))
            record(reply["tag"] or "unreadable")
            evidence.append(dict(label=label,stamp=stamp_ns,tag=reply["tag"],sha=hashlib.sha256(patch).hexdigest(),
                                 camera=camera.tolist(),pedestal=base.tolist()))
            report = None
            verdict = consensus(evidence)
            (dest/"evidence.json").write_text(json.dumps(evidence,indent=2))
            print("Inspection",verdict,flush=True)
            if verdict=="HUMAN_REVIEW" or any(math.dist(base,r["pedestal"])>.30 for r in evidence):
                raise RuntimeError("Conflicting asset evidence. Human review required.")
            if verdict=="TAG_MATCH" and len(evidence)>=3:
                report = stationary(lambda:assess(dest,evidence,api),spin)
                (dest/f"assessment_{step:02}.json").write_text(json.dumps(report,indent=2))
                print("Feedback",report["coverage"],report.get("missing",[]),flush=True)
                if len(evidence)>=3:
                    return finish(verdict)
            if label=="scan_C":
                return finish("ABC_CAPTURED")
            continue
        if length and clearance(*current,theta-now[2])<length+.90:
            record("path changed")
            continue
        try:
            if abs(wrap(theta-now[2]))>.10:
                drive(f"turn_{step}",now[:2],theta)
            if length:
                here,_,fresh = snapshot()
                distance = math.dist(here[:2],goal)
                bearing = math.atan2(goal[1]-here[1],goal[0]-here[0])
                if (math.dist(here[:2],pose[:2])>.22 or abs(wrap(bearing-here[2]))>.32
                        or clearance(*fresh,bearing-here[2])<distance+.80):
                    record("replan after turn")
                    continue
                drive(f"move_{step}",goal)
            record("executed")
        except bypass.Replan:
            record("path changed")
            continue
        except bypass.PathBlocked:
            record("obstacle")
    finish("STEP_LIMIT")


def startup(node,data,spin,read,events,clock=time.monotonic):
    keys = ("/scan","/imu/data","/go2_scan_odom")
    deadline = clock()+30
    last_log = -float("inf")
    previous = None
    count = 0
    while clock()<deadline:
        spin(.1)
        now = node.get_clock().now().nanoseconds
        stamps = {}
        for key in keys:
            if key in data:
                stamp = data[key].header.stamp
                stamps[key] = stamp.sec*10**9+stamp.nanosec
        fresh = now>0 and all(stamps.get(k,0)>0 and abs(now-stamps[k])<=600000000 for k in keys)
        if fresh:
            sample = (now,*(stamps[k] for k in keys))
            if previous is None or all(x>y for x,y in zip(sample,previous)):
                previous = sample
                count += 1
                if count==3:
                    pose = read()[0]
                    print("STARTUP READY",flush=True)
                    return pose
            elif any(x<y for x,y in zip(sample,previous)):
                previous,count = None,0
        else:
            previous,count = None,0
        if clock()-last_log>=2:
            last_log = clock()
            ages = {k:round((now-stamps[k])/1e6,1) if k in stamps else "missing" for k in keys}
            line = f"WAIT clock_ns={now} samples={count} odom_publishers={node.count_publishers(keys[-1])} age_ms={ages}"
            print(line,flush=True)
            print(line,file=events)
    raise RuntimeError("Startup timeout. Check mapping and Gazebo clock in WAIT lines")


def watchdog(history,progress,stuck,idle,station_best,remaining):
    if not any(h["action"]=="CHECK" for h in history):
        return idle,station_best,"NO_PROGRESS" if stuck>=8 and remaining>2.5 else None
    if progress>station_best+.25:
        return 0,progress,None
    idle += 1
    return idle,station_best,"STATION_TIMEOUT" if idle>=12 else None


if __name__=="__main__":
    if sys.argv[1:] not in (["dry"],["live"]):
        raise SystemExit("Use dry or live")
    if any("vision" not in api("show",dict(model=m))["capabilities"] for m in (NAV,MODEL)):
        raise SystemExit("Vision model unavailable")
    if sys.argv[1]=="live" and input("Same uninterrupted isolated Gazebo only. Type SIM to resume B/C: ")!="SIM":
        raise SystemExit("Cancelled")
    navigate.startup = startup
    bypass.main(inspection=True,navigator=navigate)
