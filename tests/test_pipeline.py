import io
import json
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
from PIL import Image

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT/"plugins/turntable/skills/bake-25d/scripts"))
sys.path.insert(0, str(ROOT/"plugins/turntable/skills/meshy-25d/scripts"))
from plan import plan, frames, phase, TIERS, estimate
from pack import pack, grid
import meshy


class Pipeline(unittest.TestCase):
    def test_endpoints(self):
        self.assertEqual(phase(7,8,True), .875)
        self.assertEqual(phase(7,8,False), 1)
        self.assertEqual(phase(0,1,False), 0)

    def test_capacity(self):
        self.assertEqual(grid(24,260), (6,4))
        with self.assertRaises(ValueError):
            grid(50,260)

    def test_current_assets(self):
        for tier in TIERS:
            for name in ("courier","signal"):
                root = ROOT/"demo/media"/tier/name
                job = json.loads((root/"manifest.json").read_text())
                self.assertEqual((root/"manifest.js").read_text(),
                                 "Turntable.register("+json.dumps(job, indent=2)+");\n")
                src = plan(ROOT/"examples"/(name+".json"),tier)
                self.assertEqual(job["snapshots"], len(list(frames(src))))
                self.assertEqual(job["anchor"], src["anchor"])
                self.assertEqual(estimate(src), (job["decoded"], job["largest"]))
                edge = job["size"] + 2*job["pad"]
                raw = total = count = largest = 0
                for clip, spec in src["clips"].items():
                    c = job["clips"][clip]
                    for key in spec:
                        self.assertEqual(spec[key], c[key])
                    for d in range(job["directions"]):
                        path = root/f"{clip}-{d}.webp"
                        total += path.stat().st_size
                        with Image.open(path) as im:
                            self.assertEqual(im.size,(edge*c["cols"],edge*c["rows"]))
                            self.assertLessEqual(max(im.size),2048)
                            largest = max(largest,im.width*im.height*4)
                            raw += im.width*im.height*4
                            alpha = im.getchannel("A")
                            for i in range(c["count"]):
                                x,y = i%c["cols"]*edge, i//c["cols"]*edge
                                box = alpha.crop((x,y,x+edge,y+edge)).getbbox()
                                self.assertIsNotNone(box)
                                self.assertGreaterEqual(min(*box[:2],edge-box[2],edge-box[3]),job["pad"])
                                count += 1
                self.assertEqual((count,raw,total,largest),tuple(job[k] for k in ("snapshots","decoded","bytes","largest")))

    def test_clipped_and_empty(self):
        with tempfile.TemporaryDirectory() as tmp:
            src = Path(tmp)
            job = plan(ROOT/"examples/signal.json","minimum")
            (src/"job.json").write_text(json.dumps(job))
            for color in ("black", (0,0,0,0)):
                Image.new("RGBA",(128,128),color).save(src/"off-00-0000.png")
                with self.assertRaisesRegex(ValueError, "Empty or clipped"):
                    pack(src,src/"out")

    def test_no_upload_without_explicit_submit(self):
        with patch.object(meshy,"request") as post:
            meshy.main(["rig","sample"])
            meshy.main(["model",str(ROOT/"demo/media/medium/signal/off-0.webp")])
            post.assert_not_called()
            post.return_value = {"id":"example"}
            meshy.main(["rig","sample","--submit"])
            post.assert_called_once_with("rigging",{"input_task_id":"sample","animation_type":"biped"})

    def test_signed_download(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(meshy,"request") as get, \
                patch.object(meshy.urllib.request,"urlopen",return_value=io.BytesIO(b"glTFabc")) as download:
            get.return_value={"status":"SUCCEEDED","output":{"rigged_character_glb_url":"https://example.com/rig"}}
            dest=Path(tmp)/"rig.glb"
            meshy.main(["get","sample","--save",str(dest)])
            download.assert_called_once_with("https://example.com/rig",timeout=120)
            self.assertEqual(dest.read_bytes(),b"glTFabc")
