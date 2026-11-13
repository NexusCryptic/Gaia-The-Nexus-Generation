import sys, unittest
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from atlas.contracts import new_envelope, validate_envelope
from atlas.relay_airfoils import naca4, validate_relay_graph

class AtlasTests(unittest.TestCase):
    def test_envelope_round_trip(self):
        e=new_envelope("text",{"text":"hello"})
        self.assertTrue(validate_envelope(e)["valid"])
    def test_envelope_tamper_detected(self):
        e=new_envelope("json",{"ok":True}); e["body"]["payload"]["ok"]=False
        with self.assertRaises(ValueError): validate_envelope(e)
    def test_naca4(self):
        r=naca4("0012",21)
        self.assertEqual(r["designation"],"0012"); self.assertEqual(len(r["points"]),21)
        self.assertAlmostEqual(r["points"][0]["upper"]["y"],0)
    def test_bad_airfoil_rejected(self):
        with self.assertRaises(ValueError): naca4("12")
    def test_relay_graph(self):
        r=validate_relay_graph({"nodes":[{"id":"a"},{"id":"b"}],"edges":[{"from":"a","to":"b"}]})
        self.assertTrue(r["valid"])
    def test_unknown_relay_rejected(self):
        with self.assertRaises(ValueError): validate_relay_graph({"nodes":[{"id":"a"}],"edges":[{"from":"a","to":"b"}]})
if __name__=="__main__": unittest.main()
