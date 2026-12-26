import unittest
from unittest.mock import patch
import automated as a

class LocalTests(unittest.TestCase):
    def test_blind(self):
        with patch.object(a,"api") as send:
            a.infer(b"test")
        msg = send.call_args.args[1]["messages"][0]
        self.assertEqual(msg["images"],["dGVzdA=="])
        for word in ("pump","motor","scan_A","evidence.json"):
            self.assertNotIn(word,msg["content"])

    def test_geometry(self):
        item = dict(name="part",evidence="edge",bbox_2d=[0,0,1000,1000])
        sample = dict(machine="unknown",evidence="partial",parts=[item])
        self.assertIs(a.validate(sample),sample)
        for box in [[0,0,0,1],[1,1,1001,500],[2,1,1,2]]:
            item["bbox_2d"] = box
            with self.assertRaises(ValueError):
                a.validate(sample)

if __name__=="__main__":
    unittest.main()
