"""Unit and fixture regression tests; run from repository root."""
import json
import unittest
from copy import deepcopy
from pathlib import Path
from automation_reference.cli import MODELS
from automation_reference.common import RuleError, day

ROOT = Path(__file__).resolve().parents[1]

def fixture(key):
    cls, name = MODELS[key]
    base = ROOT / "demos" / name
    cfg = json.loads((base / "configuration/reference-config.json").read_text())
    events = json.loads((base / "sample-data/events.json").read_text())
    expected = json.loads((base / "expected-output/result.json").read_text())
    return cls(cfg), events, expected

def evt(eid, kind, cid, date="2027-01-04", **payload):
    return dict(event_id=eid,type=kind,case_id=cid,date=date,payload=payload)

class CommonTests(unittest.TestCase):
    def test_invalid_date(self):
        for value in ("2027-02-30", "20270101", 1, None):
            with self.subTest(value=value), self.assertRaises(RuleError):
                day(value)
    def test_invalid_envelope(self):
        w,_,_=fixture("onboarding")
        with self.assertRaises(RuleError): w.process({})
    def test_invalid_payload(self):
        w,e,_=fixture("onboarding")
        e[0]["payload"]=[]
        with self.assertRaises(RuleError): w.process(e[0])
    def test_duplicate_identity(self):
        w,e,_=fixture("onboarding")
        w.process(e[0]); before=deepcopy(w.state); w.process(e[0])
        self.assertEqual(w.state,before)
        self.assertEqual(w.audit[-1]["code"],"DUPLICATE_EVENT")
    def test_id_conflict(self):
        w,e,_=fixture("onboarding")
        w.process(e[0]); altered=deepcopy(e[0]); altered["payload"]["department"]="finance"; w.process(altered)
        self.assertEqual(w.audit[-1]["code"],"EVENT_ID_CONFLICT")
        self.assertEqual(w.state["cases"]["EMP-REQ-01"]["department"],"operations")
    def test_case_missing(self):
        w,_,_=fixture("onboarding"); w.process(evt("x","tick","missing"))
        self.assertEqual(w.audit[-1]["code"],"CASE_NOT_FOUND")
    def test_out_of_order(self):
        w,e,_=fixture("onboarding"); w.process(e[0]); w.process(evt("x","tick","EMP-REQ-01","2027-01-03"))
        self.assertEqual(w.audit[-1]["code"],"OUT_OF_ORDER_DATE")
    def test_rejection_atomic(self):
        w,e,_=fixture("onboarding"); w.process(e[0]); before=deepcopy(w.state); w.process(e[3])
        self.assertEqual(w.state,before)
    def test_rejected_event_replay(self):
        w,e,_=fixture("onboarding"); w.process(e[0]); w.process(e[3]); w.process(e[3])
        self.assertEqual(w.audit[-1]["code"],"DUPLICATE_EVENT")
    def test_snapshot_not_mutable(self):
        w,e,_=fixture("onboarding"); result=w.run(e[:1]); result["state"]["cases"].clear()
        self.assertTrue(w.state["cases"])

class OnboardingTests(unittest.TestCase):
    def setUp(self):
        self.w,self.e,self.expected=fixture("onboarding")
        self.cid="EMP-REQ-01"
    def initial(self): self.w.process(self.e[0])
    def task(self,name): return self.w.state["cases"][self.cid]["tasks"][name]
    def test_fixture_regression(self): self.assertEqual(self.w.run(self.e),self.expected)
    def test_department_checklist(self):
        self.initial(); self.assertEqual(set(self.w.state["cases"][self.cid]["tasks"]),{"hr-record","it-access","ops-orientation"})
    def test_due_date_offsets(self):
        self.initial(); self.assertEqual(self.task("hr-record")["due_date"],"2027-01-06")
        self.assertEqual(self.task("ops-orientation")["due_date"],"2027-01-09")
    def test_unknown_department(self):
        self.e[0]["payload"]["department"]="invalid"; self.initial()
        self.assertEqual(self.w.audit[-1]["code"],"UNKNOWN_DEPARTMENT")
    def test_past_start(self):
        self.e[0]["payload"]["start_date"]="2027-01-01"; self.initial()
        self.assertEqual(self.w.audit[-1]["code"],"START_IN_PAST")
    def test_invalid_employee(self):
        self.e[0]["payload"]["employee_id"]=" "; self.initial()
        self.assertEqual(self.w.audit[-1]["code"],"INVALID_EMPLOYEE_ID")
    def test_duplicate_case(self):
        self.initial(); e=deepcopy(self.e[0]); e["event_id"]="new"; self.w.process(e)
        self.assertEqual(self.w.audit[-1]["code"],"CASE_EXISTS")
    def test_duplicate_employee(self):
        self.initial(); e=deepcopy(self.e[0]); e.update(event_id="new",case_id="new"); self.w.process(e)
        self.assertEqual(self.w.audit[-1]["code"],"EMPLOYEE_ALREADY_ONBOARDED")
    def test_correct_completion(self):
        self.initial(); self.w.process(self.e[2]); self.assertEqual(self.task("hr-record")["status"],"complete")
    def test_wrong_actor(self):
        self.initial(); self.w.process(self.e[3]); self.assertEqual(self.w.audit[-1]["code"],"UNAUTHORIZED_ACTOR")
    def test_unknown_task(self):
        self.initial(); self.w.process(evt("x","complete_task",self.cid,task_id="bad",actor="hr-team"))
        self.assertEqual(self.w.audit[-1]["code"],"UNKNOWN_TASK")
    def test_task_double_completion(self):
        self.initial(); self.w.process(self.e[2]); e=deepcopy(self.e[2]); e["event_id"]="x"; self.w.process(e)
        self.assertEqual(self.w.audit[-1]["code"],"TASK_ALREADY_COMPLETE")
    def test_no_reminder_before_due(self):
        self.initial(); self.w.process(evt("x","tick",self.cid)); self.assertEqual(self.w.audit[-1]["effects"],[])
    def test_escalation_and_reminder_once(self):
        self.w.run(self.e[:6]); effects=[x for a in self.w.audit for x in a.get("effects",[])]
        for item in ("reminder:it-access","escalation:it-access","reminder:ops-orientation","escalation:ops-orientation"):
            self.assertEqual(effects.count(item),1)
        self.assertNotIn("reminder:hr-record",effects)
    def test_complete_case(self):
        self.w.run(self.e); self.assertEqual(self.w.state["cases"][self.cid]["status"],"complete")
    def test_closed_case_no_reminders(self):
        self.w.run(self.e); self.w.process(evt("x","tick",self.cid,"2027-02-01")); self.assertEqual(self.w.audit[-1]["effects"],[])

class ProcurementTests(unittest.TestCase):
    def setUp(self): self.w,self.e,self.expected=fixture("procurement")
    def submit(self,amount=100000,**overrides):
        p=dict(department="operations",requester="buyer",amount_cents=amount,currency="USD"); p.update(overrides)
        self.w.process(evt("s","submit","X",**p))
    def decide(self,actor,decision="approve",eid="d"):
        self.w.process(evt(eid,"decide","X",actor=actor,decision=decision))
    def case(self): return self.w.state["cases"]["X"]
    def test_fixture_regression(self): self.assertEqual(self.w.run(self.e),self.expected)
    def test_low_amount_route(self):
        self.submit(99999); self.assertEqual(self.case()["stages"],["ops-manager"])
    def test_finance_boundary(self):
        self.submit(100000); self.assertEqual(self.case()["stages"],["ops-manager","finance-controller"])
    def test_executive_boundary(self):
        self.submit(500000); self.assertEqual(self.case()["stages"],["ops-manager","finance-controller","executive-reviewer"])
    def test_zero_amount(self):
        self.submit(0); self.assertEqual(self.w.audit[-1]["code"],"INVALID_AMOUNT_CENTS")
    def test_noninteger_amount(self):
        self.submit(12.5); self.assertEqual(self.w.audit[-1]["code"],"INVALID_AMOUNT_CENTS")
    def test_boolean_amount(self):
        self.submit(True); self.assertEqual(self.w.audit[-1]["code"],"INVALID_AMOUNT_CENTS")
    def test_wrong_currency(self):
        self.submit(currency="EUR"); self.assertEqual(self.w.audit[-1]["code"],"UNSUPPORTED_CURRENCY")
    def test_unknown_department(self):
        self.submit(department="sales"); self.assertEqual(self.w.audit[-1]["code"],"UNKNOWN_DEPARTMENT")
    def test_over_budget(self):
        self.submit(900001); self.assertEqual(self.w.audit[-1]["code"],"INSUFFICIENT_BUDGET")
    def test_self_approval_conflict(self):
        self.submit(requester="ops-manager"); self.assertEqual(self.w.audit[-1]["code"],"APPROVER_CONFLICT")
    def test_out_of_order_approver(self):
        self.submit(); self.decide("finance-controller"); self.assertEqual(self.w.audit[-1]["code"],"UNAUTHORIZED_ACTOR")
    def test_bad_decision(self):
        self.submit(); self.decide("ops-manager","maybe"); self.assertEqual(self.w.audit[-1]["code"],"INVALID_DECISION")
    def test_intermediate_approval_no_reserve(self):
        self.submit(); self.decide("ops-manager"); self.assertEqual(self.case()["reserved_cents"],0)
        self.assertEqual(self.case()["status"],"pending")
    def test_final_reservation(self):
        self.submit(99999); self.decide("ops-manager"); self.assertEqual(self.case()["reserved_cents"],99999)
        self.assertEqual(self.w.state["remaining_budget_cents"]["operations"],800001)
    def test_rejection_no_reservation(self):
        self.submit(); self.decide("ops-manager","reject"); self.assertEqual(self.case()["status"],"rejected")
        self.assertEqual(self.w.state["remaining_budget_cents"]["operations"],900000)
    def test_concurrent_budget_conflict(self):
        self.w.run(self.e); self.assertEqual(self.w.state["cases"]["PR-102"]["status"],"budget_review")
        self.assertEqual(self.w.state["cases"]["PR-102"]["reserved_cents"],0)
        self.assertEqual(self.w.state["remaining_budget_cents"]["operations"],350000)
    def test_closed_no_double_reserve(self):
        self.submit(99999); self.decide("ops-manager"); self.decide("ops-manager",eid="new")
        self.assertEqual(self.w.audit[-1]["code"],"CASE_CLOSED")
        self.assertEqual(self.w.state["remaining_budget_cents"]["operations"],800001)

class DocumentTests(unittest.TestCase):
    def setUp(self): self.w,self.e,self.expected=fixture("documents")
    def submit(self,version=1,**overrides):
        p=dict(version=version,category="policy",owner="owner",expiry_date="2027-03-01"); p.update(overrides)
        self.w.process(evt("s"+str(version),"submit","X",**p))
    def decide(self,actor="document-reviewer",version=1,decision="approve",eid="d",date="2027-01-04"):
        self.w.process(evt(eid,"decide","X",date,actor=actor,version=version,decision=decision))
    def case(self): return self.w.state["cases"]["X"]
    def test_fixture_regression(self): self.assertEqual(self.w.run(self.e),self.expected)
    def test_review_stages(self):
        self.submit(); self.assertEqual(self.case()["stages"],["document-reviewer","compliance-reviewer"])
    def test_unknown_category(self):
        self.submit(category="bad"); self.assertEqual(self.w.audit[-1]["code"],"UNKNOWN_CATEGORY")
    def test_owner_conflict(self):
        self.submit(owner="document-reviewer"); self.assertEqual(self.w.audit[-1]["code"],"REVIEWER_CONFLICT")
    def test_expiry_in_past(self):
        self.submit(expiry_date="2027-01-04"); self.assertEqual(self.w.audit[-1]["code"],"INVALID_EXPIRY")
    def test_invalid_first_version(self):
        self.submit(2); self.assertEqual(self.w.audit[-1]["code"],"INVALID_VERSION")
    def test_revision_archive(self):
        self.submit(); self.decide(); self.submit(2)
        self.assertEqual(self.case()["previous_versions"][0]["version"],1)
        self.assertEqual(self.case()["previous_versions"][0]["history"][0]["decision"],"approve")
        self.assertEqual(self.case()["history"],[])
    def test_skip_version(self):
        self.submit(); self.submit(3); self.assertEqual(self.w.audit[-1]["code"],"INVALID_VERSION")
    def test_stale_decision(self):
        self.submit(); self.submit(2); self.decide(version=1); self.assertEqual(self.w.audit[-1]["code"],"STALE_VERSION")
    def test_incorrect_approver(self):
        self.submit(); self.decide(actor="compliance-reviewer"); self.assertEqual(self.w.audit[-1]["code"],"UNAUTHORIZED_ACTOR")
    def test_invalid_decision(self):
        self.submit(); self.decide(decision="other"); self.assertEqual(self.w.audit[-1]["code"],"INVALID_DECISION")
    def test_policy_approval(self):
        self.submit(); self.decide(); self.assertEqual(self.case()["status"],"in_review")
        self.decide(actor="compliance-reviewer",eid="d2"); self.assertEqual(self.case()["status"],"approved")
    def test_procedure_single_stage(self):
        self.submit(category="procedure"); self.decide(); self.assertEqual(self.case()["status"],"approved")
    def test_rejection(self):
        self.submit(); self.decide(decision="reject"); self.assertEqual(self.case()["status"],"rejected")
    def test_expired_decision(self):
        self.submit(); self.decide(date="2027-03-01"); self.assertEqual(self.w.audit[-1]["code"],"DOCUMENT_EXPIRED")
    def test_reminder_once(self):
        self.w.run(self.e[:9])
        self.assertEqual(sum(a.get("effects",[]).count("renewal_reminder") for a in self.w.audit),1)
    def test_expiration(self):
        self.w.run(self.e); self.assertEqual(self.w.state["cases"]["DOC-101"]["status"],"expired")
        self.assertEqual(self.w.audit[-1]["effects"],["document_expired_manual_review"])
    def test_pending_expiration(self):
        self.submit(); self.w.process(evt("t","tick","X","2027-03-01"))
        self.assertEqual(self.case()["status"],"expired")

if __name__ == "__main__":
    unittest.main()
