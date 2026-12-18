import random, time

class ProjectionError(Exception): pass

class Projector:
    # Mechanical projection. No model judgment at this layer.
    def __init__(self, rules, rng=None):
        self.rules = rules; self.rng = rng or random.Random()

    def project(self, private):
        out = {"_projected": True}
        for field, rule in self.rules["projection"].items():
            if field not in private: continue
            kind, value = rule["kind"], private[field]
            if kind == "suppress":
                continue  # Backstage, reason, urgency: never leaves.
            elif kind == "category":
                if value not in rule["map"]:
                    raise ProjectionError(f"unmapped_category:{field}")  # Stop, do not guess.
                out[rule["as"]] = rule["map"][value]
            elif kind in ("bucket", "time_window"):
                out[rule["as"]] = rule["labels"][self._index(value, rule["thresholds"])]
            elif kind == "band":
                # Limit never leaves as a number, only as an opaque band id.
                out[rule["as"]] = rule["bands"][self._index(value, rule["thresholds"])]
            else:
                raise ProjectionError(f"unknown_rule:{kind}")
        self._check_combinations(out)
        self._check_boundary(out)
        return out

    def _index(self, value, thresholds):
        for i, t in enumerate(thresholds):
            if value <= t: return i
        return len(thresholds)

    def _check_combinations(self, out):
        # Individually safe fields can jointly reveal pressure.
        for limit in self.rules.get("combination_limits", []):
            f = limit["forbid_together"]
            if all(out.get(k) == v for k, v in f.items()):
                raise ProjectionError("forbidden_combination")

    def _check_boundary(self, out):
        # Competence / authority boundary means escalate, not improvise.
        for field, trigger in self.rules.get("escalation", {}).items():
            if out.get(field) == trigger:
                raise ProjectionError(f"principal_approval_required:{field}")

    # Behavior layer: timing and trajectory also leak information.
    def concession(self, current, limit, round_no):
        max_rounds = self.rules["behavior"]["max_rounds"]
        if round_no >= max_rounds: raise ProjectionError("max_rounds_exceeded")
        remaining = limit - current
        if remaining <= 0: return current
        noise = remaining * 0.3 * (1 - round_no / max_rounds)
        step = remaining * 0.2 + self.rng.uniform(-noise, noise)
        return current + max(0.0, min(step, remaining))  # Clip to private limit.

    def rejection(self, distance_to_limit):
        # Bucketed rejection. Never reveal precise distance.
        return "acceptable" if distance_to_limit <= 0 else "not_acceptable_in_current_band"

    def response_delay(self, started_at):
        # Response time must not reveal urgency.
        minimum = self.rules["behavior"]["min_response_delay_seconds"]
        return max(0.0, minimum - (time.time() - started_at))