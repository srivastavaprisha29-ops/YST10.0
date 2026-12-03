import unittest
import tempfile
from pathlib import Path
from visual_pipeline import render_shots,file_hash

class VisualPipelineTests(unittest.TestCase):
    def test_render_cache_and_rights(self):
        with tempfile.TemporaryDirectory() as d:
            root=Path(d)
            source=root/"art.png"
            source.write_bytes(b"fixture")
            asset={"id":"a","kind":"image","sha256":file_hash(source),"provenance":{"origin":"original","source":"fixture","license":"owned","rights_status":"approved","review_evidence":"fixture only"}}
            shot={"id":"s","start_seconds":0,"end_seconds":2,"asset_ids":["a"],"visual_prompt":"Art"}
            bundle={"manifest":{"schema_version":"1.0","project":{"id":"p","title":"P"},"assets":[asset],"scenes":[{"title":"S","narration":"Text","duration_seconds":2,"shots":[shot]}]},"asset_requests":[{"shot_id":"s","camera":"slow_push","transition":"cut"}]}
            calls=[]
            def render(src,out,**kw):
                calls.append(kw)
                out.write_bytes(b"fake clip")
            a=render_shots(bundle,root,{"a":"art.png"},root/"out",renderer=render)
            self.assertFalse(a["clips"][0]["cache_hit"])
            b=render_shots(bundle,root,{"a":"art.png"},root/"out",renderer=render)
            self.assertTrue(b["clips"][0]["cache_hit"])
            self.assertEqual(len(calls),1)
            (root/"out"/a["clips"][0]["file"]).write_bytes(b"corrupt")
            render_shots(bundle,root,{"a":"art.png"},root/"out",renderer=render)
            self.assertEqual(len(calls),2)
            asset["provenance"]["rights_status"]="unreviewed"
            with self.assertRaises(ValueError): render_shots(bundle,root,{"a":"art.png"},root/"out",renderer=render)
