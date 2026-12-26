import json
import unittest
from unittest.mock import patch
from policy import propose


class ReplyTest(unittest.TestCase):
    def run_model(self, *answers):
        self.calls=[]
        def api(endpoint,body):
            self.calls.append(body)
            return answers[len(self.calls)-1]
        return propose(api,b"abc",dict(allowed=["LEFT","STOP"]))

    def complete(self,action="LEFT"):
        return dict(done_reason="stop",message=dict(content=json.dumps(
            dict(visible=False,action=action,cue="open"))))

    def test_truncation(self):
        a=self.run_model(dict(done_reason="length"),self.complete())
        self.assertEqual(a["action"],"LEFT")
        self.assertTrue(self.calls[0]["think"])
        self.assertEqual(self.calls[1]["format"]["properties"]["action"]["enum"],["LEFT","STOP"])
        self.assertEqual(self.calls[0]["messages"][0]["images"],self.calls[1]["messages"][0]["images"])

    def test_malformed(self):
        self.assertEqual(self.run_model(dict(done_reason="stop",message=dict(content="{")),
                                       self.complete("STOP"))["action"],"STOP")

    def test_exhaustion(self):
        with self.assertRaisesRegex(RuntimeError,"attempt=2 reason=length"):
            self.run_model(*[dict(done_reason="length")]*2)

    def test_no_override(self):
        with self.assertRaises(ValueError):
            self.run_model(self.complete("FORWARD"))

    def test_unknown(self):
        with self.assertRaisesRegex(RuntimeError,"reason=None"):
            self.run_model({})

    def test_late(self):
        with patch("time.monotonic",side_effect=[0,241]):
            with self.assertRaisesRegex(RuntimeError,"Late"):
                self.run_model(self.complete())
