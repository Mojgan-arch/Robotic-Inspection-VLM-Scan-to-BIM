"""Single command for the pinned, resumed P-01 simulation."""
import argparse, contextlib, hashlib, json, os, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
RESULTS=ROOT/"outputs/integrated_bim"
EP="guided_20261223_170637"

def save(path,data):
    path.write_text(json.dumps(data,indent=2,allow_nan=False),encoding="utf8")

def gate(result,names):
    return (result["tag_status"]=="TAG_MATCH" and result["visual_disposition"]=="COMPLETE"
            and result["vlm"]["action"]=="COMPLETE"
            and all(result["vlm"][k]=="VISIBLE" and result["support"][k]["supported"] for k in names))

def vision(source,run,mode):
    import onboard, reader
    dest=run/EP
    dest.mkdir()
    with zipfile.ZipFile(source) as z:
        archived=json.loads(z.read("report.json"))["assessment"]
        for label in onboard.STATIONS:
            for ext in (".png",".npz","_plate.png"):
                (dest/(label+ext)).write_bytes(z.read(label+ext))
    if mode=="recorded":
        return archived
    reader.OUT=run
    def ocr(image):
        trials=[]
        for seed in (42,71,173):
            def infer(endpoint,body):
                body["options"].update(seed=seed,temperature=0 if seed==42 else .4)
                return reader.api(endpoint,body)
            trials.append(reader.read(image,infer))
        tags=[x["tag"] for x in trials]
        other=next((x for x in tags if x and x!="P-01"),None)
        return dict(tag=other or ("P-01" if tags.count("P-01")>=2 else None),trials=trials)
    reader.serve(lambda:onboard.analyze(dest,ocr=ocr))
    return json.loads((dest/"decision.json").read_bytes())

def build(source,run):
    import export, register, pipes, refine, plan
    register.HALL=ROOT/register.HALL
    with contextlib.chdir(run), (run/"geometry.log").open("w") as log, contextlib.redirect_stdout(log):
        model,cloud=export.reconstruct(source)
        export.OUT.mkdir(parents=True)
        local=export.OUT/"P01.ifc"
        export.build(model,local)
        export.verify(local,model)
        save(export.OUT/"parameters.json",model)
        register.run(source)
        plan.draw()
        pipes.run(source)
        refine.run(source)
        shutil.copyfile(refine.DEST/"P01_refined.ifc","P01.ifc")

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("archive",type=Path)
    parser.add_argument("--recorded",action="store_true")
    args=parser.parse_args()
    source=args.archive.resolve()
    os.chdir(ROOT)
    for module in ("scan_to_bim","global_registration","pipe_reconstruction","geometry_refinement"):
        sys.path.insert(0,str(HERE.parent/module))
    sys.path.insert(0,str(ROOT/"ros2_ws/src/scan_bim_bringup/mission01/go2_inspection"))
    import export
    raw=source.read_bytes()
    if hashlib.sha256(raw).hexdigest()!=export.DIGEST:
        raise ValueError("This release requires the original resumed P-01 ZIP, unchanged. No IFC generated.")
    RESULTS.mkdir(parents=True,exist_ok=True)
    mode="recorded" if args.recorded else "fresh"
    run=Path(tempfile.mkdtemp(prefix=mode+"_",dir=RESULTS))
    print("Run",run,flush=True)
    source=run/"onboard.zip"
    source.write_bytes(raw)
    status=dict(state="INCOMPLETE",mode=mode,archive_sha256=export.DIGEST)
    save(run/"status.json",status)
    try:
        result=vision(source,run,mode)
        save(run/"inspection.json",result)
        if not gate(result,export.NAMES):
            status.update(state="REVIEW_REQUIRED")
        else:
            print("Inspection passed. Building IFC.",flush=True)
            build(source,run)
            status["ifc_sha256"]=hashlib.sha256((run/"P01.ifc").read_bytes()).hexdigest()
            subprocess.run([sys.executable,"-B",str(HERE/"score.py"),str(run)],check=True)
            status.update(state="FINISHED")
        from deliver import package
        package(run,status,result,EP)
        save(run/"status.json",status)
        print(status["state"],run/"index.html")
        return 0 if status["state"]=="FINISHED" else 2
    except Exception as exc:
        save(run/"status.json",dict(status,state="FAILED",error=str(exc)))
        raise

if __name__=="__main__":
    sys.exit(main())
