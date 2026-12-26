import ast
import io
import json
import unittest
import zipfile
import numpy as np
from pathlib import Path
from onboard_io import consensus, locate, STATIONS, fusion
from onboard import evaluate


def rows():
    return [dict(tag="P-01",sha=str(i),camera=[i,0,0],pedestal=[0,0,0]) for i in range(3)]


class Checks(unittest.TestCase):
    def test_confirm(self):
        self.assertEqual(consensus(rows()),"TAG_MATCH")

    def test_duplicate(self):
        sample = rows()[0]
        self.assertEqual(consensus([sample]*3),"REINSPECT")

    def test_conflict(self):
        r = rows()
        r[2]["tag"] = "P-03"
        self.assertEqual(consensus(r),"HUMAN_REVIEW")

    def test_baseline(self):
        r = rows()
        for x in r:
            x["camera"] = [0,0,0]
        self.assertEqual(consensus(r),"REINSPECT")

    def test_other_sensor(self):
        self.assertRaises(ValueError,locate,dict(rgb_topic="/inspection/view1"))

    @unittest.skipUnless((Path.home()/"Downloads/Telegram Desktop/bypass_20261221_015443.zip").exists(),"archive absent")
    def test_old_episode(self):
        clouds = []
        with zipfile.ZipFile(Path.home()/"Downloads/Telegram Desktop/bypass_20261221_015443.zip") as z:
            for s in STATIONS:
                with np.load(io.BytesIO(z.read(f"bypass_20261221_015443/{s}.npz"))) as a:
                    _,p,c,_,_ = locate(a)
                    self.assertIsNone(c)
                    clouds.append(p)
        def mock(*args):
            payload = dict.fromkeys(fusion.NAMES[1:],"VISIBLE")
            payload.update(action="COMPLETE",reason="test")
            return dict(done=True,done_reason="stop",message=dict(content=json.dumps(payload)))
        r = rows()
        for x in r:
            x["tag"]=None
        result = evaluate(Path("old"), [], r, clouds, mock)
        self.assertEqual(result["visual_disposition"],"REINSPECT")
        print(result["geometry"])
