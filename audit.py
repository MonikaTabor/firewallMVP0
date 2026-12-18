import json
from datetime import datetime, timezone
from pathlib import Path

class AuditLog:
    # Observe only. Enforcement lives in enforcer.py.
    def __init__(self, path=None):
        self.path = Path(path) if path else None; self.records = []
    def log(self, recipient, message, result):
        r = {"ts": datetime.now(timezone.utc).isoformat(), "recipient": recipient,
             "message": message, "result": result}
        self.records.append(r)
        if self.path:
            with self.path.open("a", encoding="utf-8") as f:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
        return r