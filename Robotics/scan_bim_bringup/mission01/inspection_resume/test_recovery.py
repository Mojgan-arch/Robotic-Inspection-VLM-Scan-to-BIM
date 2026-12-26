import math, json, shutil, tempfile, unittest, zipfile
from pathlib import Path
import recovery as r


class Recovery(unittest.TestCase):
    def window(self,seq):
        t=[0.]
        zeros=[]
        def sample():
            n=next(seq)
            if n is None:
                raise RuntimeError("Missing or stale /go2_scan_odom")
            return (0.,0.,0.),0.,n,(n,n,n)
        result=r.stable(sample,lambda dt:t.__setitem__(0,t[0]+dt),lambda:zeros.append(True),lambda:t[0])
        return result[2],len(zeros)

    def test_wait(self):
        self.assertEqual(self.window(iter([1,2,None,3,4,5,6,7,8])),(8,9))

    def test_frozen(self):
        with self.assertRaisesRegex(RuntimeError,"stable sensor"):
            self.window(iter([1]*140))

    def test_reset(self):
        with self.assertRaisesRegex(RuntimeError,"reversed"):
            self.window(iter([3,4,2]))

    def test_pose(self):
        class Guide:
            def nearest(self,p):
                return 0,.3
        old=dict(x=1,y=2,yaw=math.pi,stamp_ns=5)
        r.check_pose(old,(1,2,-math.pi),6,Guide())
        for pose,t in [((1.3,2,math.pi),6),((1,2,0),6),((1,2,math.pi),4)]:
            with self.assertRaises(RuntimeError):
                r.check_pose(old,pose,t,Guide())

    def test_checkpoint(self):
        root=Path(__file__).resolve().parents[5]/"outputs/robotics/unitree_go2"
        with tempfile.TemporaryDirectory() as temp:
            path=Path(temp)
            (path/r.EP).mkdir()
            archive=path/r.EP/"onboard.zip"
            shutil.copyfile(root/r.EP/"onboard.zip",archive)
            dest=r.restore(path)
            history,ev=r.load(dest)
            self.assertEqual([x["label"] for x in ev],["scan_A"])
            self.assertEqual(sum(x["action"]=="CHECK" for x in history),1)
            with zipfile.ZipFile(archive) as z:
                self.assertEqual(z.read("scan_A.npz"),(dest/"scan_A.npz").read_bytes())
            r.anchor(dest,(.29,.04,.26,0),(19.85,18.2,math.pi))
            archive.write_bytes(b"bad")
            with self.assertRaises(ValueError):
                r.restore(path)


if __name__=="__main__":
    unittest.main()
