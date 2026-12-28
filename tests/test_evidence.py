import unittest
from copy import deepcopy
from unittest.mock import patch
from app.isolation import isolate
from app.service import sample,investigate
from app.gguf import local
from app.deliberation import validate
from test_depth import PROPOSAL


class Evidence(unittest.TestCase):
    def test_both(self):
        """R01|Compound failures|A late reply with bad display requires two independent changes."""
        case=sample("EV")
        case["session"]["messages"][4]["timestamp"]=1.402
        tx=investigate(case)["transactions"]
        original=deepcopy(tx)
        row=isolate(tx,case["requirement"])[0]
        self.assertEqual(tx,original)
        self.assertEqual(row["minimal"],[["timing","display"]])
        self.assertEqual([t["remaining"] for t in row["trials"]],[["ST-202.UI"],["ST-202.TIME"],[]])

    def test_control(self):
        """R02|Matched controls|Find an approved read in the same session before blaming ECU support."""
        case=sample("ICE")
        tx=investigate(case)["transactions"]
        self.assertEqual(isolate(tx,case["requirement"])[0]["peers"],[4])
        self.assertFalse(isolate(tx[1:],case["requirement"])[0]["peers"])

    def test_missing(self):
        """R03|Incomplete display|Avoid inferring missing display measurements."""
        case=sample("EV")
        case["tool"][0]["display"]=None
        row=isolate(investigate(case)["transactions"],case["requirement"])[0]
        self.assertFalse(row["trials"])
        self.assertIn("Obtain",row["decision"])

    def test_selection(self):
        """R04|Model evidence selection|A local grammar choice only selects catalog text."""
        with patch("app.gguf.generate",return_value=({"LOG":True,"SPEC":False,"FAKE":True},{})):
            claims,_=local('Select {"LOG":"Observed","SPEC":"Expected"}')
            self.assertEqual(claims,[dict(source="LOG",text="Observed")])

    def test_bad_draft(self):
        """R05|Critic independence|Reject tautologies, off-topic proposals and unusable next steps."""
        facts=dict(LOG="LOG",SPEC="SPEC",CHECK=dict(clause="ST-202.UI"),NOTES=[])
        for change in [dict(hypothesis="The simulator chose a display issue."),
                       dict(hypothesis="Display may be incorrect.",alternative="Display may not be incorrect."),
                       dict(hypothesis="Transport under load might explain this."),
                       dict(next_check="The value is unknown.")]:
            with self.assertRaises(ValueError):
                validate(dict(PROPOSAL,**change),facts,"display")

    def test_vision(self):
        """R06|Modality boundary|Prevent sending an image to the text-only GGUF adapter."""
        with self.assertRaises(ValueError):
            local("Describe","png")

    def test_gguf(self):
        """R07|Constrained proposal|Bind mutation to the observed clause and preserve model input choices."""
        import json
        from app.mechanisms import OPTIONS
        facts=dict(LOG="display",SPEC="approved scale",CHECK=dict(clause="ST-202.UI"),NOTES=OPTIONS["UI"])
        proposal=dict(hypothesis=OPTIONS["UI"][0][1],alternative=OPTIONS["UI"][1][1],
                      limitation="Missing timestamp evidence.",next_check="Compare the records.",raw=16,offset=5)
        with patch("app.gguf.generate",return_value=(proposal,{})):
            draft,usage=local("Write "+json.dumps(dict(evidence=facts,feedback="First draft")))
        self.assertEqual(draft["mutation"],"display")
        self.assertEqual(draft["raw"],16)
        validate(draft,facts,"display")
        with self.assertRaises(ValueError):
            validate(dict(draft,alternative="Tool display scaling also failed."),facts,"display")

    def test_delta(self):
        """R08|Arithmetic grounding|Reject the observed deadline error even when each number is cited."""
        from app.grounding import audit,timing
        check={"clause":"ST-202.TIME","actual":"101 ms","expected":"≤ 100 ms"}
        self.assertEqual(timing(check)["overrun_ms"],1)
        d=dict(PROPOSAL,limitation="This is a 100 ms difference from the expected value.")
        self.assertTrue(audit(d,check))
        self.assertFalse(audit(dict(d,limitation="This is a 1 ms difference from the limit."),check))

    def test_claims(self):
        """R09|Contrast probes|Score positive and misleading elapsed-time statements."""
        from audit_claims import probes
        data=list(probes())
        self.assertEqual(len(data),240)
        self.assertTrue(all(r["valid"]==r["accepted"] for r in data))

    def test_cutoff(self):
        """R10|Incomplete generation|Reject trailing clauses cut off at a generation limit."""
        from app.grounding import audit
        self.assertTrue(audit(dict(PROPOSAL,limitation="The discrepancy is"),{"clause":"ST-101.UI"}))

    def test_clock_control(self):
        """R11|Timing vocabulary|Select controlled clock limitations without passing measured numbers to prose generation."""
        import json
        from app.mechanisms import OPTIONS
        facts=dict(LOG="101 ms",SPEC="100 ms",CHECK=dict(clause="ST-101.TIME"),NOTES=OPTIONS["TIME"])
        def choose(text,fields,limit):
            self.assertNotIn("101 ms",text)
            self.assertNotIn("100 ms",text)
            self.assertTrue(all("Compare" in v for v in fields["next_check"]["enum"]))
            return {k:v["enum"][0] for k,v in fields.items()},{}
        with patch("app.gguf.generate",side_effect=choose):
            draft,usage=local("Draft "+json.dumps(dict(evidence=facts,feedback="First draft")))
        self.assertEqual(draft["mutation"],"late")
        self.assertIn("clock",draft["next_check"])
        validate(draft,facts,"late")
