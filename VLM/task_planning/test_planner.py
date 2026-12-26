import copy,json,unittest
from planner import plan,branch,INPUT,TASKS
from hierarchy import hierarchy


def mock(endpoint,payload):
    assert endpoint=="generate"
    return dict(done=True,done_reason="stop",response="0")


class Planning(unittest.TestCase):
    def setUp(self):
        self.rows=json.loads(INPUT.read_text())

    def test_trace(self):
        p=plan(self.rows,mock)
        self.assertEqual([x["stage"] for x in p["events"]],["SEARCH","COMPARE","INSPECT","INSPECT"])
        self.assertEqual(len(set(x["suggestion"]["task"] for x in p["events"])),4)
        self.assertFalse(p["mission_complete"])
        self.assertEqual(hierarchy(p["events"])["first_open"],"identity")

    def test_no_future(self):
        self.rows[0]["prior"]["prior_views"]=["C"]
        with self.assertRaises(ValueError):
            plan(self.rows,mock)

    def test_geometry(self):
        row=self.rows[2]
        row["review"]["expected_x"]=249
        self.assertEqual(branch(row,{"A"}),"CLARIFY")
        row["review"]["expected_x"]=250
        self.assertEqual(branch(row,{"A"}),"INSPECT")

    def test_lost(self):
        row=self.rows[-1]
        row["observation"]["visibility"]="absent"
        self.assertEqual(branch(row,{"A","B"}),"CLARIFY")

    def test_incomplete(self):
        p=plan(self.rows[:1],lambda *a:dict(done=False))
        self.assertEqual(p["events"][0]["suggestion"]["task"],"HOLD")

    def test_disallowed(self):
        def wrong(*a):
            return dict(done=True,done_reason="stop",response="FORWARD")
        self.assertEqual(plan(self.rows[:1],wrong)["events"][0]["suggestion"]["task"],"HOLD")

    def test_raw_independent(self):
        self.rows[1]["observation"]["intent"]="FORWARD"
        self.assertEqual(branch(self.rows[1],set()),"COMPARE")

    def test_dependencies(self):
        self.assertEqual(hierarchy([])["first_open"],"find")
        self.assertEqual(hierarchy(plan(self.rows[:2],mock)["events"])["first_open"],"match")
