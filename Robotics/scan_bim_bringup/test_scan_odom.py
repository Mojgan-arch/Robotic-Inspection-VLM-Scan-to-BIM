import unittest
from scan_odom import match, project, rot
import numpy as np


class TestRegistration(unittest.TestCase):
    def setUp(self):
        a = np.linspace(-np.pi,np.pi,720,endpoint=False)
        r = np.minimum(3/np.maximum(abs(np.cos(a)),.01), 2/np.maximum(abs(np.sin(a)),.01))
        self.ref = project(r,-np.pi,2*np.pi/720,np.zeros(3))

    def test_idle(self):
        np.testing.assert_allclose(match(self.ref,self.ref,np.zeros(3)),0,atol=1e-8)

    def test_walking(self):
        delta = np.array([.09,-.06,.02])
        cur = (self.ref-delta[:2])@rot(delta[2])
        np.testing.assert_allclose(match(self.ref,cur,np.zeros(3)),delta,atol=.003)

    def test_noise(self):
        cur = self.ref.copy()-[.07,.03]
        cur[::7] += .9
        cur += np.random.default_rng(42).normal(0,.003,cur.shape)
        np.testing.assert_allclose(match(self.ref,cur,np.zeros(3)),[.07,.03,0],atol=.005)

    def test_flat(self):
        line = np.column_stack((np.linspace(-2,2,200),np.ones(200)))
        self.assertIsNone(match(line,line,np.zeros(3)))

    def test_empty(self):
        self.assertIsNone(match(self.ref,self.ref[:5],np.zeros(3)))


if __name__=="__main__":
    unittest.main()
