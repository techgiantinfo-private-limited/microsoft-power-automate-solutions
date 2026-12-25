"""Onboarding: checklist materialization, completion, reminders and escalation."""
from datetime import timedelta
from .common import Workflow, require, string, day, record

class Onboarding(Workflow):
    def apply(self, state, kind, cid, when, p):
        if kind == "submit":
            require(cid not in state["cases"], "CASE_EXISTS")
            employee = string(p, "employee_id")
            dept = string(p, "department")
            start = day(p.get("start_date"))
            require(start >= when, "START_IN_PAST")
            require(dept in self.config["department_tasks"], "UNKNOWN_DEPARTMENT")
            require(not any(c["employee_id"] == employee for c in state["cases"].values()),
                    "EMPLOYEE_ALREADY_ONBOARDED")
            tasks = {}
            for spec in self.config["common_tasks"] + self.config["department_tasks"][dept]:
                tasks[spec["id"]] = {"owner": spec["owner"],
                                     "due_date": (start + timedelta(days=spec["offset_days"])).isoformat(),
                                     "status": "pending", "reminded": False, "escalated": False}
            state["cases"][cid] = {"employee_id": employee, "department": dept,
                                  "start_date": start.isoformat(), "status": "in_progress", "tasks": tasks}
            return ["employee_record_created", *["task_assigned:" + key for key in tasks]]
        c = record(state, cid)
        if kind == "complete_task":
            require(c["status"] == "in_progress", "CASE_CLOSED")
            task_id = string(p, "task_id")
            require(task_id in c["tasks"], "UNKNOWN_TASK")
            task = c["tasks"][task_id]
            require(task["status"] == "pending", "TASK_ALREADY_COMPLETE")
            require(string(p, "actor") == task["owner"], "UNAUTHORIZED_ACTOR")
            task.update(status="complete", completed_date=when.isoformat())
            effects = ["task_completed:" + task_id]
            if all(t["status"] == "complete" for t in c["tasks"].values()):
                c["status"] = "complete"
                effects.append("onboarding_completed")
            return effects
        if kind == "tick":
            effects = []
            if c["status"] != "in_progress":
                return effects
            for key, task in c["tasks"].items():
                if task["status"] != "pending":
                    continue
                overdue = (when - day(task["due_date"])).days
                if overdue >= 1 and not task["reminded"]:
                    task["reminded"] = True
                    effects.append("reminder:" + key)
                if overdue >= self.config["escalation_after_days"] and not task["escalated"]:
                    task["escalated"] = True
                    effects.append("escalation:" + key)
            return effects
        require(False, "UNKNOWN_EVENT_TYPE")
