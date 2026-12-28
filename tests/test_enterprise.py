import base64
import json
import os
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch
from app.retrieval import encode,search,dot,ROOT
from app.engineering import impact
from app.investigator import judge,run
from app.queue import actor,transact
from app.bridge import call
from app.vision import inspect_image
from app.service import sample
from evaluate_ai import QUERIES


class Enterprise(unittest.TestCase):
    def test_encoder(self):
        """E01|Transformer|Produce normalized 16-dimensional vectors and an empty signal for unknown words."""
        vec=encode("charging timeout")
        self.assertEqual(len(vec),16)
        self.assertAlmostEqual(dot(vec,vec),1)
        self.assertFalse(any(encode("xyzzy")))

    def test_rank(self):
        """E02|Hybrid retrieval|Rank at least ten of twelve synthetic queries first with no signature bonus."""
        hits=0
        for ecu,q,key in QUERIES:
            results=search(q,ecu)
            self.assertTrue(all(r["ecu"]==ecu for r in results))
            hits+=results[0]["id"]==key
        self.assertGreaterEqual(hits,10)
        self.assertFalse(search("xyzzy","ECM"))

    def test_pair(self):
        """E03|Joint ranking|Score relevant complaint pairs and preserve rank provenance."""
        hits=search("gauge doubled","BMS")
        self.assertGreater(hits[0]["cross"],encode("gauge doubled","timeout"))
        self.assertIn("before",hits[0])
        self.assertNotEqual(encode("timeout","delayed reply"),encode("timeout","wrong scaling"))

    def test_graph(self):
        """E04|Graph traversal|Connect baseline to fault and tests without crossing vehicle scope."""
        paths=impact("EV","ST-202@3")["paths"]
        self.assertEqual(len(paths["P0A80"]),3)
        self.assertIn("ST-202-08",paths)
        self.assertNotIn("P0301",paths)
        with self.assertRaises(ValueError):
            impact("ICE","ST-202@3")

    def test_protocol(self):
        """E05|MCP transport|Initialize, discover and call the engineering catalog and reject unknown tools."""
        self.assertEqual(call("baseline",vehicle="EV")["id"],"ST-202")
        with self.assertRaises(ValueError):
            call("unknown",vehicle="ICE")

    def test_workflow(self):
        """E06|Agent routing|A corrected case skips historical investigation and regression generation."""
        a=sample("EV")
        a["tool"][0]["display"]=80
        r=run(dict(vehicle="EV",case=a))
        self.assertEqual(r["status"],"PASS")
        self.assertFalse(r["ranking"] or r["tests"])
        self.assertIn("MCP · impact",[t["action"] for t in r["actions"]])

    def test_expansion(self):
        """E07|Search recovery|Expand a failed search and replay a matching case."""
        r=run(dict(vehicle="ICE",complaint="xyzzy",include_demo_images=False))
        self.assertIn("MCP · expand",[t["action"] for t in r["actions"]])
        self.assertEqual(r["tests"][-1]["source"],"DEF-214")
        self.assertTrue(all(t["matched"] for t in r["tests"]))

    def test_image(self):
        """E08|Image fallback|Read verified cached screen and circuit labels only for known fixtures."""
        with patch("app.vision.shutil.which",return_value=None):
            for kind,value in [("screen","160 %"),("wiring","X52")]:
                data=(ROOT/f"EV-{kind}.png").read_bytes()
                self.assertIn(value,inspect_image(data,kind,"BMS")["labels"])
                self.assertFalse(inspect_image(data+b"x",kind,"BMS")["text"])

    def test_vision_provider(self):
        """E09|Image adapter|A simulated provider observation cannot override the trace verdict."""
        with patch("app.vision.model_json",return_value=({"observation":"Incorrect hypothetical"},{})),patch(
            "app.investigator.model_json",side_effect=ValueError),patch("app.vision.shutil.which",return_value=None):
            r=run(dict(vehicle="EV",provider="gemini",consent=True))
        self.assertEqual(r["status"],"FAIL")
        self.assertNotIn("Incorrect hypothetical",str(r["claims"]))

    def test_attribution(self):
        """E10|Attribution|Reject invented and wrongly cited facts while counting coverage."""
        j=judge([{"source":"LOG","text":"A"},{"source":"LOG","text":"B"},{"source":"Y","text":"A"}],
                {"LOG":"A","SPEC":"B"})
        self.assertEqual(j["coverage"],.5)
        self.assertEqual(j["rejected_count"],2)
        self.assertTrue(j["primary_supported"])

    def test_planner(self):
        """E11|Tool restrictions|Reject a simulated unlisted action and unsupported final claim."""
        with patch("app.investigator.model_json",side_effect=[({"tool":"unknown"},{}),([{"source":"LOG","text":"unfounded"}],{})]):
            r=run(dict(vehicle="ICE",provider="openai",consent=True,include_demo_images=False))
        self.assertEqual(r["claim_check"]["rejected_count"],1)
        self.assertNotIn("unfounded",str(r["claims"]))
        self.assertEqual(r["policy"],"Local policy")

    def test_consent(self):
        """E12|Cloud consent|Reject provider selection without explicit consent."""
        with self.assertRaises(ValueError):
            run(dict(vehicle="ICE",provider="openai"))

    def test_roles(self):
        """E13|Review controls|Isolate project records and prevent engineer approval or double disposition."""
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/"team.sqlite"
            engineer=dict(user="A",project="East",role="engineer")
            reviewer=dict(user="B",project="East",role="reviewer")
            item=transact(db,engineer,"/work/run",dict(vehicle="ICE",include_demo_images=False))
            req=dict(id=item["id"],decision="Reviewed",note="Review confirmed")
            with self.assertRaises(PermissionError):
                transact(db,engineer,"/work/review",req)
            with self.assertRaises(ValueError):
                transact(db,dict(reviewer,project="West"),"/work/get",req)
            final=transact(db,reviewer,"/work/review",req)
            self.assertEqual(len(final["events"]),2)
            with self.assertRaises(ValueError):
                transact(db,reviewer,"/work/review",req)

    def test_block(self):
        """E14|Missing evidence|Block completed review when display data is absent."""
        with tempfile.TemporaryDirectory() as d:
            db=Path(d)/"team.sqlite"
            owner=dict(user="A",project="East",role="owner")
            a=sample("EV")
            a["tool"][0]["display"]=None
            item=transact(db,owner,"/work/run",dict(vehicle="EV",case=a))
            self.assertEqual(item["state"],"Needs evidence")
            with self.assertRaises(ValueError):
                transact(db,owner,"/work/review",dict(id=item["id"],decision="Reviewed",note="Invalid closure"))

    def test_identity(self):
        """E15|Identity binding|Use server-defined roles and suppress token values in the response."""
        users=[dict(user="A",token="private",role="viewer",project="East")]
        with patch.dict(os.environ,{"AUTODIAG_USERS":json.dumps(users)}):
            self.assertIsNone(actor("Bearer local","local"))
            identity=actor("Bearer private","local")
            self.assertNotIn("token",identity)
            with self.assertRaises(PermissionError):
                transact(None,identity,"/work/run",{})
