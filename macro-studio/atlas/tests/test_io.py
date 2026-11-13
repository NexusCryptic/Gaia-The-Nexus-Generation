import sys, unittest, base64
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
from atlas.io import decode_input, encode_output

class IOTests(unittest.TestCase):
    def test_text(self):
        self.assertEqual(decode_input("text","GAIA")["bytes"],4)
    def test_json(self):
        self.assertTrue(decode_input("json",{"x":1})["sha256"])
    def test_binary(self):
        data=base64.b64encode(b"media").decode()
        self.assertEqual(decode_input("binary",data,"image/png")["bytes"],5)
    def test_reject_bad_reference(self):
        with self.assertRaises(ValueError): decode_input("reference","http://example.com/a")
    def test_output(self):
        self.assertEqual(encode_output("text","done")["content"],"done")
    def test_bad_base64(self):
        with self.assertRaises(ValueError): decode_input("binary","%%%","image/png")
if __name__=="__main__": unittest.main()
