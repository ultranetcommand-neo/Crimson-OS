import unittest,json
from pathlib import Path
from rmo_core import parse_demo, parse_packet, led_ports, wrapped
class Test(unittest.TestCase):
    def test_all_layers(self):
        self.assertEqual(led_ports(0),(0,0))
        self.assertEqual([led_ports(n) for n in range(1,13)],[(32,0),(16,0),(8,0),(4,0),(2,0),(1,0),(0,32),(0,16),(0,8),(0,4),(0,2),(0,1)])
    def test_invalid_layers(self):
        for i in [-1,13,True,1.2,"1"]:
            with self.assertRaises(ValueError):led_ports(i)
    def test_demo(self):
        d=parse_demo((Path(__file__).parent/'remnant.demo.json').read_text())
        self.assertEqual(len(d),5)
    def test_no_authority(self):
        for patch in [{"mode":"LIVE"},{"signature":"fake"},{"directives":["a\n"]},{"directives":[]},{"directives":["x"*85]},{"directives":["x"]*13}]:
            obj={"schema":"crimson.rmo.demo.v1","mode":"SYNTHETIC_DEMO","directives":["x"],**patch}
            with self.assertRaises(ValueError):parse_demo(json.dumps(obj))
    def test_bad_json(self):
        for x in ["{","[" ,"x"*4097]:
            with self.assertRaises(ValueError):parse_demo(x)
    def test_local_note(self):
        raw=json.dumps({"schema":"crimson.rmo.demo.v1","mode":"UNVERIFIED_LOCAL_NOTE","directives":["Read the notebook."]})
        self.assertEqual(parse_packet(raw),("UNVERIFIED_LOCAL_NOTE",("Read the notebook.",)))
        with self.assertRaises(ValueError):parse_demo(raw)
    def test_wrap(self):
        self.assertEqual("".join(wrapped("a"*84)), "a"*84)
if __name__=='__main__':unittest.main()
