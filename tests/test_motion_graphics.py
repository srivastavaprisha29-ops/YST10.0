import unittest
from PIL import Image
from motion_graphics import prepare
from layered_motion import compose

class GraphicsTests(unittest.TestCase):
    def test_motion_and_opacity(self):
        bg=Image.new("RGB",(64,64),"black")
        art=Image.new("RGBA",(8,8),"red")
        spec={"seconds":2,"layers":[{"kind":"image","asset_id":"a","x":[[0,0],[2,32]],"opacity":[[0,1],[2,0]]}]}
        layers=prepare(spec,bg,{"a":art})
        self.assertEqual(compose(bg,layers,0).getpixel((0,0)),(255,0,0,255))
        self.assertEqual(compose(bg,layers,2).getpixel((32,0)),(0,0,0,255))
    def test_text(self):
        bg=Image.new("RGB",(64,64),"black")
        layers=prepare({"seconds":1,"layers":[{"kind":"text","text":"Hi"}]},bg,{})
        self.assertIsNotNone(layers[0]["image"].getbbox())
    def test_invalid_keys(self):
        with self.assertRaises(ValueError):
            prepare({"seconds":1,"layers":[{"kind":"text","text":"Hi","opacity":[[0,2]]}]},Image.new("RGB",(64,64)),{})
