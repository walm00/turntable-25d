from pathlib import Path
import base64
import io
import json
import sys
import tempfile
import unittest
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1]
for skill in ("images-25d","meshy-25d"):
    sys.path.insert(0,str(ROOT/"plugins/turntable/skills"/skill/"scripts"))
import images
import meshy
import compare

WAVES = ROOT/"plugins/turntable/skills/meshy-25d/references/waves.json"
PROMPT = ROOT/"plugins/turntable/skills/images-25d/references/courier.txt"


class Skills(unittest.TestCase):
    def test_isolated_skill_resources(self):
        import re
        skills = list((ROOT/"plugins/turntable/skills").glob("*/SKILL.md"))
        self.assertEqual(len(skills),9)
        for file in skills:
            root = file.parent
            self.assertIn("$"+root.name,(root/"agents/openai.yaml").read_text(encoding="utf-8"))
            for link in re.findall(r"\]\(([^)]+)\)",file.read_text(encoding="utf-8")):
                self.assertTrue((root/link).is_file(),link)
                self.assertTrue((root/link).resolve().is_relative_to(root))

    def test_offline_plans(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(images,"gateway") as send, \
                patch.object(images.subprocess,"run") as agent,patch.object(images,"catalog") as catalog:
            for preset in ("astra","draft","turnaround"):
                images.main([preset,"--prompt",str(PROMPT),"--out",tmp+"/concept",
                             "--ref",str(ROOT/"docs/front.png")])
            for caller in [send,agent,catalog]:
                caller.assert_not_called()
            self.assertFalse(Path(tmp,"concept").exists())

    def test_image_routes(self):
        png = (ROOT/"docs/front.png").read_bytes()
        for key in images.PRESETS:
            refs = [] if key=="illustration" else [png]
            route,body=images.payload(key,"test",refs)
            self.assertEqual(route,"images/edits" if refs else "images/generations")
            if refs:
                self.assertTrue(body["images"][0]["image_url"].startswith("data:image/png;base64,"))
        with self.assertRaises(ValueError):
            images.payload("illustration","test",[png])
        cmd=images.codex_command(Path("folder with spaces"),[ROOT/"docs/front.png"])
        self.assertIn("gpt-6.3-astra",cmd)
        self.assertIn("--image",cmd)
        self.assertIn("workspace-write",cmd)
        self.assertEqual(cmd[-1],"-")

    def test_gateway_submission_mock(self):
        data = (ROOT/"docs/front.png").read_bytes()
        mocked = io.BytesIO(json.dumps({"data":[{"b64_json":base64.b64encode(data).decode()}]}).encode())
        with tempfile.TemporaryDirectory() as tmp, patch.dict(images.os.environ,{"AI_GATEWAY_API_KEY":"fixture"}), \
                patch.object(images,"catalog",return_value={images.PRESETS["draft"][0]:{}}), \
                patch.object(images.urllib.request,"urlopen",return_value=mocked) as send:
            images.main(["draft","--prompt",str(PROMPT),"--out",tmp+"/job","--submit"])
            self.assertEqual(Path(tmp,"job/result.png").read_bytes(),data)
            self.assertTrue(send.call_args.args[0].full_url.endswith("/images/generations"))

    def test_motion_discovery(self):
        self.assertEqual([r["action_id"] for r in meshy.actions("biped","wave hand",source=WAVES)],[290])
        self.assertFalse(meshy.actions("quadruped",source=WAVES))
        with patch.object(meshy,"request") as post:
            meshy.main(["animate","rig","--actions","28","290","--catalog",str(WAVES)])
            for ids in (["28","28"],["999"],["-1"]):
                with self.assertRaises(ValueError):
                    meshy.main(["animate","rig","--actions",*ids,"--catalog",str(WAVES)])
            with self.assertRaises(ValueError):
                meshy.main(["rig","model","--type","quadruped","--fingers"])
            post.assert_not_called()

    def test_animation_rechecks_live_rig_and_preserves_order(self):
        with patch.object(meshy,"request",side_effect=[json.loads(WAVES.read_text()),{"id":"job"}]) as send:
            meshy.main(["animate","rig","--actions","290","28","--submit"])
            self.assertEqual(send.call_args_list[0].args,("animations/library",))
            self.assertEqual(send.call_args_list[1].args,("animations",{"rig_task_id":"rig","action_ids":[290,28]}))

    def test_poll_and_fail(self):
        with patch.object(meshy.time,"sleep"), patch.object(meshy,"request",side_effect=[
                {"status":"PENDING"},{"status":"SUCCEEDED"},{"status":"FAILED"}]):
            self.assertEqual(meshy.poll("job",60)["status"],"SUCCEEDED")
            with self.assertRaises(SystemExit):
                meshy.poll("job",0)

    def test_preview_escapes_catalog(self):
        rows=json.loads(WAVES.read_text())
        rows[0].update(name="<script>alert(0)</script>",preview_url="https://invalid.example/preview")
        page=compare.gallery(rows,"sample")
        self.assertNotIn("<script>alert",page)
        self.assertNotIn("invalid.example",page)
        self.assertIn("Load preview",page)
        self.assertIn("Wave One Hand",page)
