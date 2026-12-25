"""Procurement: sequential approval routing and shared budget reservation."""
from .common import Workflow, require, string, integer, record

class Procurement(Workflow):
    def __init__(self, config):
        super().__init__(config)
        self.state["remaining_budget_cents"] = dict(config["budget_cents"])

    def apply(self, state, kind, cid, when, p):
        if kind == "submit":
            require(cid not in state["cases"], "CASE_EXISTS")
            dept = string(p, "department")
            requester = string(p, "requester")
            amount = integer(p, "amount_cents")
            require(string(p, "currency") == self.config["currency"], "UNSUPPORTED_CURRENCY")
            require(dept in state["remaining_budget_cents"], "UNKNOWN_DEPARTMENT")
            require(amount <= state["remaining_budget_cents"][dept], "INSUFFICIENT_BUDGET")
            stages = [self.config["department_approvers"][dept]]
            if amount >= self.config["finance_threshold_cents"]:
                stages.append(self.config["finance_approver"])
            if amount >= self.config["executive_threshold_cents"]:
                stages.append(self.config["executive_approver"])
            require(requester not in stages and len(stages) == len(set(stages)), "APPROVER_CONFLICT")
            state["cases"][cid] = {"department": dept, "requester": requester, "amount_cents": amount,
                                  "currency": self.config["currency"], "status": "pending", "stages": stages,
                                  "stage_index": 0, "history": [], "reserved_cents": 0}
            return ["approval_requested:" + stages[0]]
        c = record(state, cid)
        require(kind == "decide", "UNKNOWN_EVENT_TYPE")
        require(c["status"] == "pending", "CASE_CLOSED")
        actor = string(p, "actor")
        decision = string(p, "decision")
        require(decision in ("approve", "reject"), "INVALID_DECISION")
        require(actor == c["stages"][c["stage_index"]], "UNAUTHORIZED_ACTOR")
        c["history"].append({"actor": actor, "decision": decision, "date": when.isoformat()})
        if decision == "reject":
            c["status"] = "rejected"
            return ["request_rejected"]
        c["stage_index"] += 1
        if c["stage_index"] < len(c["stages"]):
            return ["approval_requested:" + c["stages"][c["stage_index"]]]
        dept, amount = c["department"], c["amount_cents"]
        # Recheck after the final decision; another request might have reserved funds.
        if amount > state["remaining_budget_cents"][dept]:
            c["status"] = "budget_review"
            return ["budget_conflict_manual_review"]
        state["remaining_budget_cents"][dept] -= amount
        c.update(status="approved", reserved_cents=amount)
        return ["budget_reserved", "procurement_handoff_required"]
