"""Document review: version-bound decisions, expiry and renewal reminders."""
from copy import deepcopy
from .common import Workflow, require, string, integer, day, record

class Documents(Workflow):
    def apply(self, state, kind, cid, when, p):
        if kind == "submit":
            version = integer(p, "version")
            category = string(p, "category")
            owner = string(p, "owner")
            expiry = day(p.get("expiry_date"))
            require(expiry > when, "INVALID_EXPIRY")
            require(category in self.config["category_reviewers"], "UNKNOWN_CATEGORY")
            stages = self.config["category_reviewers"][category]
            require(owner not in stages and len(stages) == len(set(stages)), "REVIEWER_CONFLICT")
            previous = state["cases"].get(cid)
            require(version == (previous["version"] + 1 if previous else 1), "INVALID_VERSION")
            archive = deepcopy(previous["previous_versions"]) if previous else []
            if previous:
                archive.append({k: deepcopy(v) for k, v in previous.items() if k != "previous_versions"})
            state["cases"][cid] = {"version": version, "category": category, "owner": owner,
                                  "expiry_date": expiry.isoformat(), "status": "in_review",
                                  "stages": stages, "stage_index": 0, "history": [],
                                  "renewal_reminded": False, "previous_versions": archive}
            return ["review_requested:" + stages[0]]
        c = record(state, cid)
        expiry = day(c["expiry_date"])
        if kind == "decide":
            require(integer(p, "version") == c["version"], "STALE_VERSION")
            require(c["status"] == "in_review", "CASE_CLOSED")
            require(when < expiry, "DOCUMENT_EXPIRED")
            actor = string(p, "actor")
            decision = string(p, "decision")
            require(decision in ("approve", "reject"), "INVALID_DECISION")
            require(actor == c["stages"][c["stage_index"]], "UNAUTHORIZED_ACTOR")
            c["history"].append({"actor": actor, "decision": decision, "date": when.isoformat()})
            if decision == "reject":
                c["status"] = "rejected"
                return ["revision_required"]
            c["stage_index"] += 1
            if c["stage_index"] == len(c["stages"]):
                c["status"] = "approved"
                return ["document_approved"]
            return ["review_requested:" + c["stages"][c["stage_index"]]]
        if kind == "tick":
            if c["status"] not in ("approved", "in_review"):
                return []
            if when >= expiry:
                c["status"] = "expired"
                return ["document_expired_manual_review"]
            if c["status"] == "approved" and (expiry - when).days <= self.config["renewal_notice_days"] and not c["renewal_reminded"]:
                c["renewal_reminded"] = True
                return ["renewal_reminder"]
            return []
        require(False, "UNKNOWN_EVENT_TYPE")
