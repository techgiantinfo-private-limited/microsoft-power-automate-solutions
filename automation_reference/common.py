"""Deterministic event handling; no external calls or credentials."""
from copy import deepcopy
from datetime import date
import json

class RuleError(ValueError):
    """An event violates a documented business rule."""

def require(condition, code):
    if not condition:
        raise RuleError(code)

def string(obj, key):
    value = obj.get(key)
    require(isinstance(value, str) and bool(value.strip()), "INVALID_" + key.upper())
    return value.strip()

def integer(obj, key, minimum=1):
    value = obj.get(key)
    require(type(value) is int and value >= minimum, "INVALID_" + key.upper())
    return value

def day(value):
    require(isinstance(value, str), "INVALID_DATE")
    try:
        parsed = date.fromisoformat(value)
        require(parsed.isoformat() == value, "INVALID_DATE")
        return parsed
    except ValueError:
        raise RuleError("INVALID_DATE") from None

def record(state, case_id):
    require(case_id in state["cases"], "CASE_NOT_FOUND")
    return state["cases"][case_id]

class Workflow:
    def __init__(self, config):
        self.config = deepcopy(config)
        self.state = {"cases": {}}
        self.seen = {}
        self.audit = []
        self.last_day = None

    def process(self, event):
        # Envelope errors are input-file errors, not business decisions.
        if not isinstance(event, dict):
            raise RuleError("INVALID_EVENT")
        eid = string(event, "event_id")
        kind = string(event, "type")
        case_id = string(event, "case_id")
        when = day(event.get("date"))
        payload = event.get("payload", {})
        require(isinstance(payload, dict), "INVALID_PAYLOAD")
        fingerprint = json.dumps(event, sort_keys=True, separators=(",", ":"))
        entry = {"event_id": eid, "type": kind, "case_id": case_id, "date": when.isoformat()}
        if eid in self.seen:
            entry.update(result="ignored" if self.seen[eid] == fingerprint else "rejected",
                         code="DUPLICATE_EVENT" if self.seen[eid] == fingerprint else "EVENT_ID_CONFLICT")
            self.audit.append(entry)
            return
        self.seen[eid] = fingerprint
        draft = deepcopy(self.state)
        try:
            require(self.last_day is None or when >= self.last_day, "OUT_OF_ORDER_DATE")
            effects = self.apply(draft, kind, case_id, when, payload)
        except RuleError as exc:
            entry.update(result="rejected", code=str(exc))
        else:
            self.state = draft
            self.last_day = when
            entry.update(result="accepted", effects=effects)
        self.audit.append(entry)

    def run(self, events):
        require(isinstance(events, list), "INVALID_EVENT_LIST")
        for event in events:
            self.process(event)
        return deepcopy({"state": self.state, "audit": self.audit})
