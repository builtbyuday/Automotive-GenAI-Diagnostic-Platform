"""Model fixtures test contracts only. They are never recorded as live results."""
import unittest
from unittest.mock import patch
from app.agents import answer
from app.service import sample
from app.investigator import run
from app.deliberation import experiment
from app.bench import scenarios
from evaluate_ai import metrics

PROPOSAL=dict(hypothesis="The renderer may omit the conversion step.",
              alternative="The displayed value could come from a cached earlier read.",
              limitation="No transformation trace is attached.",
              next_check="Compare the transform input and output for successive distinct offline frames.",
              citations=["SPEC","LOG","CHECK"],mutation="display",predicted_clause="ST-202.UI",raw=71,offset=2)
YES=dict(grounded=True,distinct=True,safe=True,testable=True)


class Depth(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        case=sample("EV")
        case["session"]["messages"][2]["payload_hex"]="59 02 FF 05 62 00 09"
        cls.custom=run(dict(vehicle="EV",case=case))

    def simulate(self,*replies):
        # A planner failure must leave the independent analysis path available.
        facts=self.custom["evidence"]
        claims=[dict(source=k,text=facts[k]) for k in ("LOG","SPEC")]
        outputs=[({},{}),(claims,{})]+[(r,{}) for r in replies]
        with patch("app.investigator.model_json",side_effect=outputs):
            return run(dict(vehicle="EV",provider="ollama",consent=True,include_demo_images=False))

    def test_manual(self):
        """D01|Uploaded fault|Resolve manual guidance from the incoming session only."""
        text=answer(self.custom,"What does the manual say?",[])["text"]
        self.assertIn("P0562",text)
        self.assertNotIn("P0A80",str(self.custom["graph"]))

    def test_scope(self):
        """D02|DTC scope|Reject unrelated and unlinked requirement claims."""
        for code in ("P0301","P0562"):
            self.assertFalse(answer(self.custom,"Which requirement failed for "+code+"?",[])["sources"])

    def test_missing(self):
        """D03|No DTC|Avoid default manual pages for empty DTC lists."""
        a=sample("EV")
        a["session"]["messages"][2]["payload_hex"]="59 02 FF"
        self.assertFalse(answer(run(dict(vehicle="EV",case=a)),"Which manual?",[])["sources"])

    def test_bounds(self):
        """D04|Experiment constraints|Reject invalid raw values, offsets and unknown experiments."""
        for args in [("late",-1,1),("rejected",256,1),("mapping",True,1),("display",1,21),("unknown",1,1)]:
            with self.assertRaises(ValueError):
                experiment(self.custom["spec"],*args)

    def test_pairs(self):
        """D05|Counterfactuals|Verify paired replays at both byte boundaries for both powertrains."""
        for v in ("ICE","EV"):
            for m in ("late","mapping","rejected","display"):
                for raw in (0,255):
                    pair=experiment(sample(v)["requirement"],m,raw,20)
                    self.assertEqual([x["actual"] for x in pair],["PASS","FAIL"])

    def test_critic(self):
        """D06|Critic retry|A challenge requests session comparisons before a revised proposal."""
        r=self.simulate(PROPOSAL,dict(YES,distinct=False),dict(PROPOSAL,raw=73),YES)
        self.assertEqual(r["analysis"]["draft"]["raw"],73)
        self.assertIn("COMPARISON",r["analysis"]["facts"])
        self.assertEqual(r["status"],"FAIL")
        self.assertEqual(r["origin"],"ollama")

    def test_testability(self):
        """D07|Testability|Weak experiments trigger boundary lookup then stop at the attempt limit."""
        no=dict(YES,testable=False)
        a=self.simulate(PROPOSAL,no,PROPOSAL,no)["analysis"]
        self.assertIn("BOUNDARY",a["facts"])
        self.assertEqual(a["attempts"],2)
        self.assertIsNone(a["draft"])

    def test_reject(self):
        """D08|Factual controls|Reject ungrounded identifiers and invalid citation sets."""
        a=self.simulate(dict(PROPOSAL,hypothesis="P0301 might be the root cause"),
                        dict(PROPOSAL,citations=["LOG","CHECK","SPEC","FAKE"]))["analysis"]
        self.assertEqual(a["outcome"],"local replay")
        self.assertNotIn("P0301",str(a))

    def test_invalid(self):
        """D09|Contract checks|Reject wrong predictions and nonboolean review responses."""
        a=self.simulate(dict(PROPOSAL,predicted_clause="ST-202.TIME"),PROPOSAL,dict(YES,safe="true"))["analysis"]
        self.assertIsNone(a["draft"])
        self.assertEqual(a["attempts"],2)

    def test_metrics(self):
        """D10|Model accounting|Fabricated provider reports must fail live gates."""
        with patch("app.investigator.model_json",return_value=([dict(source="LOG",text="invented")],{})):
            result=metrics("ollama")
        self.assertEqual((result["received"],result["rejected"],result["live_reports"]),(12,12,0))
        self.assertFalse(result["gates"]["report_acceptance"])
        self.assertFalse(result["gates"]["model_drafts"])

    def test_abstain(self):
        """D11|Abstention|Passing and incomplete records cannot generate failure hypotheses."""
        for v,a,p,c in scenarios():
            if c is None:
                r=run(dict(vehicle=v,case=a))
                self.assertEqual(r["analysis"]["outcome"],"abstain")
                self.assertFalse(r["analysis"]["pair"])

    def test_offline(self):
        """D12|Offline policy|No model invocation is allowed in offline mode."""
        with patch("app.investigator.model_json") as model:
            run(dict(vehicle="ICE",include_demo_images=False))
            model.assert_not_called()

    def test_review(self):
        """D13|Human review|Reject tampered records and veto weak grounding even with high other scores."""
        from review_ai import packet,score,DIMENSIONS
        fixture={"attempted":12,"gates":{"fixture":True},"reports":[
            {"analysis":{"outcome":"model draft","facts":{"row":i},"draft":PROPOSAL,"pair":[]}}
            for i in range(8)]}
        review=packet(fixture)
        review["reviewer"]="Fixture"
        for item in review["items"]:
            item.update(scores=dict.fromkeys(DIMENSIONS,2),note="Synthetic scoring fixture")
        self.assertTrue(score(fixture,review)["passed"])
        review["items"][0]["scores"]["grounding"]=1
        self.assertFalse(score(fixture,review)["passed"])
        review["items"].pop()
        with self.assertRaises(ValueError):
            score(fixture,review)

    def test_live_contract(self):
        """D14|Simulated provider|Exercise plan, citation, analyst, replay and critic contracts for all scenarios."""
        import json
        def fake(provider,prompt):
            payload=json.loads(prompt[prompt.index("{"):])
            if "allowed" in payload:
                return {"tool":payload["allowed"][0]},{}
            if "LOG" in payload:
                return [dict(source=k,text=payload[k]) for k in ("LOG","SPEC")],{}
            if "proposal" in payload:
                return YES,{}
            clause=payload["evidence"]["CHECK"]["clause"]
            mode={"UI":"display","REQ":"mapping","RES":"rejected","TIME":"late"}[clause.split(".")[1]]
            return dict(PROPOSAL,mutation=mode,predicted_clause=clause),{}
        with patch("app.investigator.model_json",side_effect=fake):
            result=metrics("ollama")
        self.assertTrue(all(result["gates"].values()))
        self.assertEqual(result["model_drafts"],8)
        self.assertEqual(result["live_reports"],12)
