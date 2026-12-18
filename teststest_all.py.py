import pytest
from firewall import *
rules = load_json("examples/rules.example.json")
p, fw = Projector(rules), IntentFirewall(rules, AuditLog())

def test_backstage_never_leaves():
    assert p.project({"internal_reasoning":"x","reason":"y","quantity":500}) == {"_projected":True,"quantity_bucket":"medium"}
def test_unknown_stops():
    with pytest.raises(ProjectionError): p.project({"counterparty":"unmapped"})
def test_boundary_escalates():
    with pytest.raises(ProjectionError): p.project({"price_limit":90000})
def test_combination_blocked():
    with pytest.raises(ProjectionError): p.project({"quantity":5000,"deadline_days":3,"price_limit":90000})
def test_free_text_rejected():
    assert not fw.check("counterparty_agent", {"category":"urgent please"}).allowed
def test_private_requires_projection():
    assert not fw.check("counterparty_agent", {"category":"service"}, Taint.PRIVATE).allowed
def test_concession_clipped():
    assert all(p.concession(90,100,r) <= 100 for r in range(12))
def test_rejection_bucketed():
    assert p.rejection(2) == "not_acceptable_in_current_band"