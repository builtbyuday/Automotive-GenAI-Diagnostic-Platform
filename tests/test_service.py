import json
import unittest
from unittest.mock import patch
import server
from app.service import sample, investigate, replay, similar, desk
from xml.etree import ElementTree


class ServiceTests(unittest.TestCase):
    def test_first(self):
        """T01|Defect isolation|Locate row 6 after a passing ECM read."""
        r=investigate(sample("ICE"))
        self.assertEqual(r["first"]["exchange"]["row"],6)
        self.assertEqual([t["verdict"] for t in r["transactions"]],["PASS","FAIL"])
        self.assertEqual(r["pattern"],"mapping")

    def test_ev(self):
        """T02|Display conversion|Require 80% for raw A0 and identify a reported 160%."""
        r=investigate(sample("EV"))
        checks=r["first"]["checks"]
        self.assertEqual([c["verdict"] for c in checks],["PASS","PASS","PASS","FAIL"])
        self.assertEqual(checks[-1]["expected"],"80 %")

    def test_applicability(self):
        """T03|Applicability|Refuse an incompatible ECU, software revision, variant or session."""
        for key in ["variant","software","session_id","vehicle_id"]:
            a=sample("EV")
            a["session"][key]="wrong"
            with self.assertRaises(ValueError):
                investigate(a)
        a=sample("ICE")
        a["requirement"]["ecu"]="BMS"
        with self.assertRaises(ValueError):
            investigate(a)

    def test_pending(self):
        """T04|Incomplete read|Pending-only responses must not be treated as a completed transaction."""
        a=sample("ICE")
        a["session"]["messages"][-1]["payload_hex"]="7F 22 78"
        self.assertEqual(investigate(a)["transactions"][1]["checks"][1]["verdict"],"UNKNOWN")

    def test_missing(self):
        """T05|Missing evidence|Missing display results stay unknown, without a root cause claim."""
        a=sample("EV")
        a["tool"][0]["display"]=None
        r=investigate(a)
        self.assertEqual(r["status"],"UNKNOWN")
        self.assertFalse(r["hypotheses"])

    def test_fixed(self):
        """T06|Retest correction|The EV passes when its displayed value is corrected to 80%."""
        a=sample("EV")
        a["tool"][0]["display"]=80
        self.assertEqual(investigate(a)["status"],"PASS")

    def test_similar(self):
        """T07|Semantic ranking|Retrieve correct cases from paraphrases without the pattern bonus."""
        for q,ecu,identity in [("gauge shows double","BMS","DEF-406"),("late reply","ECM","DEF-172"),
                               ("blank field after upgrade","ECM","DEF-214")]:
            self.assertEqual(similar(q,ecu,"none")[0]["id"],identity)
        self.assertFalse(similar("unrelated", "BMS","none"))

    def test_gen(self):
        """T08|Test generation|Match all 18 oracle verdicts including deadline and byte boundaries."""
        for v in ("ICE","EV"):
            r=investigate(sample(v))
            tests=r["tests"]
            self.assertEqual(len(tests),9)
            self.assertTrue(all(t["matched"] for t in tests))
            self.assertEqual([t["actual"] for t in tests[2:5]],["PASS","PASS","FAIL"])
            self.assertEqual(tests[-1]["source"],r["history"][0]["id"])

    def test_mutation(self):
        """T09|Independent replay|Reparse response bytes and detect a modified payload."""
        r=investigate(sample("EV"))
        t=r["tests"][0]
        t["exchange"]["response"]="62 F101 00"
        self.assertFalse(replay(r["requirement"],t)["matched"])

    def test_hypotheses(self):
        """T10|Competing explanations|Show counterevidence and verification steps for each candidate."""
        for v in ("ICE","EV"):
            h=investigate(sample(v))["hypotheses"]
            self.assertEqual([t["rank"] for t in h],[1,2])
            self.assertTrue(all(t["support"] and t["counter"] and t["review"] for t in h))

    def test_model(self):
        """T11|AI test contract|Validate simulated model input and derive its verdict locally."""
        a=sample("EV")
        a["provider"]="gemini"
        for raw in (35,999):
            with patch("app.service.generate",side_effect=ValueError),patch("app.copilot.model_json",return_value=(
                    {"raw":raw,"display_error":0,"delay_ms":101},{})):
                r=investigate(a)
                self.assertEqual(len(r["tests"]),10 if raw==35 else 9)
                self.assertEqual(r["status"],"FAIL")
                if raw==35:
                    self.assertEqual(r["tests"][-1]["expected"],"FAIL")

    def test_api(self):
        """T12|Report and access|Verify authorization, five SVG views and escaped user content."""
        a=sample("EV")
        a["defect"]="<script>alert(1)</script>"
        with patch("server.audit"):
            self.assertEqual(server.dispatch("/triage",{},b"")[0],401)
            _,_,body=server.dispatch("/triage",{"authorization":"Bearer "+server.TOKEN},json.dumps(a).encode())
        views=json.loads(body)["views"]
        self.assertEqual(len(views),5)
        for view in views:
            ElementTree.fromstring(view)
            self.assertNotIn("<script>",view)
        self.assertNotIn("__FIXTURES__",desk())
