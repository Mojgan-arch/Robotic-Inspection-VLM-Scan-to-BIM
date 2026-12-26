import io,json,unittest,tempfile
from pathlib import Path
from local_nav import exchange

class Bridge(unittest.TestCase):
    def run_frame(self,seq=0,action="STOP",status=True):
        frame=dict(seq=seq,image="YWJj",context={"allowed":["STOP"]})
        data="FRAME "+json.dumps(frame)+"\n"
        if status:
            data+="STATUS 0 STOP\n"
        def model(endpoint,body):
            self.assertEqual(endpoint,"chat")
            self.assertEqual(body["messages"][0]["images"],["YWJj"])
            answer=dict(action=action,visible=False,cue="mock")
            return dict(done_reason="stop",message=dict(content=json.dumps(answer)))
        writer=io.StringIO()
        with tempfile.TemporaryDirectory() as d:
            exchange(io.StringIO(data),writer,Path(d),model)
            self.assertEqual(json.loads(writer.getvalue())["answer"]["action"],"STOP")
    def test_roundtrip(self):
        self.run_frame()
    def test_bad_sequence(self):
        with self.assertRaises(RuntimeError):
            self.run_frame(seq=2)
    def test_refusal(self):
        with self.assertRaises(ValueError):
            self.run_frame(action="FORWARD")
    def test_lost_status(self):
        with self.assertRaises(RuntimeError):
            self.run_frame(status=False)

if __name__=="__main__":
    unittest.main()

