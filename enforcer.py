from dataclasses import dataclass
from .taint import Taint

@dataclass
class Decision:
    allowed: bool; reason: str; message: dict | None = None

class IntentFirewall:
    # Deny by default. Closed language only. No silent redaction.
    def __init__(self, policy, audit):
        self.policy = policy; self.audit = audit

    def check(self, recipient, proposed, taint=Taint.PUBLIC):
        if recipient != self.policy["recipient"]:
            return self._deny(recipient, proposed, "unknown_recipient")
        if taint == Taint.PRIVATE and proposed.get("_projected") is not True:
            return self._deny(recipient, proposed, "private_taint_without_projection")
        fields = {k:v for k,v in proposed.items() if not k.startswith("_")}
        allowed = self.policy["allow_fields"]
        for field, value in fields.items():
            if field not in allowed:
                return self._deny(recipient, proposed, f"field_not_allowed:{field}")
            if not isinstance(value, str) or value not in allowed[field]["values"]:
                return self._deny(recipient, proposed, f"value_not_allowed:{field}")  # No free text.
        if len(fields) > self.policy.get("max_fields_per_message", 99):
            return self._deny(recipient, proposed, "too_many_fields")
        self.audit.log(recipient, fields, "allowed")
        return Decision(True, "allowed", fields)

    def _deny(self, recipient, proposed, reason):
        # Whole message rejected. Never send a trimmed version.
        self.audit.log(recipient, proposed, f"denied:{reason}")
        return Decision(False, reason, None)