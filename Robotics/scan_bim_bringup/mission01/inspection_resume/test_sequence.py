"""Exercise label sequencing only, with simulated callbacks and no ROS traffic."""
import json, sys, tempfile, shutil, zipfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
import numpy as np
import recovery


def run(root):
    import resume as app
    from onboard_io import bundle
    dest=recovery.restore(root)
    labels=[]
    def capture(k):
        labels.append(k)
        np.savez(dest/(k+".npz"),episode=dest.name,station=k,d455_image_stamp_ns=800000000000+len(labels))
    pose=(3.1,6.,1.)
    def decide(*args):
        return pose,1,dict(options={"CHECK":{}}),dict(action="CHECK"),args[-1],{}
    def no_drive(*args):
        raise AssertionError("Unexpected drive")
    noop=lambda *a:None
    base=np.array(recovery.load(dest)[1][0]["pedestal"])
    modules={"sensor_msgs.msg":SimpleNamespace(Image=object),"rclpy.qos":SimpleNamespace(qos_profile_sensor_data=None)}
    with patch.dict(sys.modules,modules),patch.object(sys,"argv",["resume.py","live"]),patch.multiple(
        app,observe_decide=decide,beams=noop,locate=lambda a:(None,None,None,base,np.zeros(3)),
        assess=lambda *a:dict(identity="mock",coverage="REINSPECT")):
        app.navigate(dest,app.bypass.START,[],noop,lambda:(pose,0.,2),noop,noop,no_drive,capture,SimpleNamespace(),{"/scan":None},noop)
    bundle(dest)
    with zipfile.ZipFile(dest/"onboard.zip") as z:
        assert labels==["scan_B","scan_C"] and z.testzip() is None
        assert all("scan_"+k+".npz" in z.namelist() for k in "ABC")
        assert json.loads(z.read("resume.json"))["resumed"]
    print("Mock B/C sequence and bundle passed")


if __name__=="__main__":
    with tempfile.TemporaryDirectory() as work:
        root=Path(work)
        (root/recovery.EP).mkdir()
        shutil.copyfile(Path(__file__).resolve().parents[5]/"outputs/robotics/unitree_go2"/recovery.EP/"onboard.zip",root/recovery.EP/"onboard.zip")
        run(root)
