import unittest
from PIL import Image
from procedural_visual import frame,transition
class ProceduralTests(unittest.TestCase):
    def test_charts(self):
        for kind in ("bar","line","pie"):
            spec={"kind":kind,"values":[2,5],"labels":["A","B"]}
            self.assertNotEqual(frame(spec,320,180,0).tobytes(),frame(spec,320,180,1).tobytes())
    def test_invalid(self):
        with self.assertRaises(ValueError): frame({"kind":"bar","values":[-1],"labels":["A"]},320,180,1)
    def test_flow(self):
        self.assertNotEqual(frame({"kind":"flow","nodes":["A","B"]},320,180,0).tobytes(),frame({"kind":"flow","nodes":["A","B"]},320,180,1).tobytes())
    def test_particles(self):
        s={"kind":"particles","seed":5}
        self.assertEqual(frame(s,320,180,.5).tobytes(),frame(s,320,180,.5).tobytes())
    def test_transitions(self):
        a=Image.new("RGB",(20,20),"red");b=Image.new("RGB",(20,20),"blue")
        for kind in ("crossfade","slide"):
            self.assertEqual(transition(a,b,0,kind).tobytes(),a.tobytes())
            self.assertEqual(transition(a,b,1,kind).tobytes(),b.tobytes())
