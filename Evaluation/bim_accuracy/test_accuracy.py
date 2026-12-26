import unittest
from evaluate import compare, error_mm, np

class Evaluation(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.rows,cls.dims,cls.stats=compare()

    def test_distance(self):
        self.assertAlmostEqual(error_mm([0,0,0],[.003,.004,0]),5.)

    def test_scope(self):
        self.assertEqual(len(self.rows),16)
        self.assertEqual(len(self.dims),37)
        self.assertEqual(len(self.stats["matched"]),5)
        self.assertFalse(self.stats["missing"] or self.stats["extra"])

    def test_reversed_taper(self):
        od=[d for d in self.dims if d["dimension"]=="near_OD"]
        self.assertEqual(len(od),1)
        self.assertAlmostEqual(od[0]["reference_mm"],240.)
        self.assertLess(abs(od[0]["delta_mm"]),1.)

    def test_signed(self):
        tail=next(d for d in self.dims if d["part"]=="P-01-Tail" and d["dimension"]=="length")
        self.assertAlmostEqual(tail["delta_mm"],50.)

    def test_rmse(self):
        offsets=np.array([[r[k] for k in ("dx_mm","dy_mm","dz_mm")] for r in self.rows])
        self.assertAlmostEqual(np.linalg.norm(offsets)/4,self.stats["all"]["center_rmse_mm"])

if __name__=="__main__":
    unittest.main()
