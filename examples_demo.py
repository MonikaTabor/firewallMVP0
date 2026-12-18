from firewall import *
rules = load_json("examples/rules.example.json")
projector, fw = Projector(rules), IntentFirewall(rules, AuditLog())
private = {"reason": "internal", "urgency": "high", "quantity": 500, "deadline_days": 30, "price_limit": 42000}
projected = projector.project(private)
print(projected)
print(fw.check("counterparty_agent", projected, Taint.PRIVATE))
print(fw.check("counterparty_agent", {"category": "please, urgent"}, Taint.PUBLIC))