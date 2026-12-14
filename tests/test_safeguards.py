import json
from pathlib import Path
import tempfile
import sys
import unittest
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[1]
for skill in ("bake-25d","meshy-25d"):
    sys.path.insert(0,str(ROOT/"plugins/turntable/skills"/skill/"scripts"))
from plan import estimate,plan
import meshy


class Safeguards(unittest.TestCase):
    def test_receipt_reuses_confirmed_and_refuses_different_inputs(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(meshy,"request",return_value={"id":"job"}) as post:
            receipt=Path(tmp)/"art.receipt.json"
            payload={"input":"private-sample"}
            for _ in range(2):
                self.assertEqual(meshy.submit("rigging",payload,receipt),"job")
            with self.assertRaisesRegex(ValueError,"different inputs"):
                meshy.submit("rigging",{"input":"changed"},receipt)
            post.assert_called_once()
            self.assertNotIn("private-sample",receipt.read_text())

    def test_uncertain_job_never_reposted(self):
        with tempfile.TemporaryDirectory() as tmp, patch.object(meshy,"request",side_effect=TimeoutError) as post:
            receipt=Path(tmp)/"job.json"
            with self.assertRaises(TimeoutError):
                meshy.submit("rigging",{},receipt)
            with self.assertRaisesRegex(ValueError,"Unconfirmed"):
                meshy.submit("rigging",{},receipt)
            post.assert_called_once()

    def test_budget_and_cue_mapping(self):
        source=ROOT/"examples/courier.json"
        job=plan(source,"medium")
        self.assertEqual(job["clips"]["wave"]["events"],[{"name":"hello","at":.5}])
        job["budgetMiB"]=35
        with self.assertRaisesRegex(ValueError,"budget"):
            estimate(job)
        with tempfile.TemporaryDirectory() as tmp:
            spec=json.loads(source.read_text())
            spec["clips"]["walk"]["events"][0]["at"]=1
            invalid=Path(tmp)/"bad.json"
            invalid.write_text(json.dumps(spec))
            with self.assertRaisesRegex(ValueError,"event"):
                plan(invalid,"medium")
