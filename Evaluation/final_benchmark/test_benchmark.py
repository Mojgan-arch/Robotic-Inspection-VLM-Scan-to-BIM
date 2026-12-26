import csv, io, re, unittest, zipfile
import xml.etree.ElementTree as ET
import benchmark as b

class Bench(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b.main()
        cls.results=b.read(b.OUT/"results.json")

    def test_failed(self):
        with self.assertRaises(ValueError):
            b.verify(b.ROOT/"recorded_ysh6uiu6","recorded")

    def test_replay_is_not_fresh(self):
        with self.assertRaises(ValueError):
            b.verify(b.REPLAY,"fresh")

    def test_aggregate(self):
        g=self.results["geometry"]
        for stage in ("before","after"):
            ds=g[stage+"_dims"]
            self.assertEqual(len(ds),37)
            self.assertAlmostEqual(sum(abs(d["reconstructed_mm"]-d["reference_mm"]) for d in ds)/37,g[stage]["all"]["dimension_mae_mm"])

    def test_scenarios(self):
        a=self.results["archived"]
        self.assertEqual(sum(a["actions"].values()),40)
        self.assertEqual((a["inputs"],a["calls"],a["accepted"]),(17,36,12))

    def test_package(self):
        with zipfile.ZipFile(b.OUT/"P01_portfolio.zip") as z:
            self.assertIsNone(z.testzip())
            for link in re.findall(r'\]\(([^)]+)\)',z.read("README.md").decode()):
                self.assertIn(link,z.namelist())
            self.assertEqual(len(list(csv.DictReader(io.StringIO(z.read("dimensions.csv").decode())))),37)
            for name in ("components","errors","plates"):
                ET.fromstring(z.read(name+".svg"))
            page=z.read("index.html")
            self.assertEqual(page.count(b"data:image/png;base64,"),3)
            self.assertEqual(page.count(b"<svg "),3)

if __name__=="__main__":
    unittest.main()
