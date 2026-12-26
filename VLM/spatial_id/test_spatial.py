import unittest
import numpy as np
from identify import rank, surface, REF, ifcopenshell


class Spatial(unittest.TestCase):
    def setUp(self):
        self.xy = np.zeros((3, 2))
        self.anchors = {"P-01":[7, 0], "P-02":[0, 0]}

    def test_blind(self):
        self.assertEqual(rank(self.xy, self.anchors)["match"], "P-02")

    def test_tie(self):
        self.anchors["P-01"] = [0, 0]
        self.assertIsNone(rank(self.xy, self.anchors)["match"])

    def test_far(self):
        self.assertIsNone(rank(self.xy + 2, self.anchors)["match"])

    def test_spread(self):
        self.xy[0, 0] = .4
        self.assertIsNone(rank(self.xy, self.anchors)["match"])

    def test_missing(self):
        self.assertRaises(ValueError, rank, self.xy[:2], self.anchors)

    def test_geometry(self):
        model = ifcopenshell.open(str(REF))
        items = model.by_type("IfcPump")[0].Representation.Representations[0].Items
        np.testing.assert_allclose(surface(np.array([[0,0,.08],[0,0,.26]]), items[0]), [.08,.10])
        np.testing.assert_allclose(surface(np.array([[0,.35,.8]]), items[3]), [.05])
