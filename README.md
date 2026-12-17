# Intent Firewall

Deterministic outbound firewall for agent-to-agent communication.
The model proposes a message. Code decides if it leaves.

## The gap this fills

Agent does not publish a rule set for intent projection.
Agent publishes three other things, and the pattern has to be assembled from them.

### 1. LlamaFirewall
Open guardrails: PromptGuard 2 on input, AlignmentCheck audits reasoning
for goal hijacking, CodeShield checks generated code.
This is a scanner, not a projection. It detects attacks.
It does not generalize intent for a counterparty.

### 2. PrivacyLib + Policy Zones
Enforcement at the data access boundary, not in the prompt.
Agent session context travels with the tool call.
An enforcing module can block the operation.
An observing module only records it.
The decision does not depend on the agent following instructions.

This is the same pattern as our enforcer, applied by Meta on data input,
applied here on output to a counterparty.

### 3. AgentDAM / data minimization
An agent should use sensitive information only when necessary for the task.
Models routinely use it when it is not necessary.

So Meta proves the problem, provides a scanner and a boundary enforcer,
but does not publish the rules for what may be shown to the other side,
at what granularity, in a negotiation.

Those rules exist in the literature outside Meta:
dual firewalls as projection onto task context, a closed protocol on input
and abstraction on output instead of disclose-or-redact, and behavioral
leakage: the private limit leaks from concession trajectory, timing,
and convergence patterns, even when message content is clean.

Meta provides the scanner and the data-boundary enforcer.
This project adds the missing layer at the output boundary:
intent projection rules into a closed language.

## First reference rule set

These are not magic numbers. They are rule types with example parameters,
to be replaced locally. Real thresholds are never committed.
See `examples/rules.example.json`.

### Why each rule exists
- **Suppress** reason, urgency, walk-away, margin, internal reasoning,
  system context: not necessary for the task, data minimization.
- **Category / bucket / time_window**: projection onto task granularity,
  not redaction. Unmapped category stops projection. No guessing.
- **Band without numbers**: a limit never leaves as a value,
  only as an identifier of unknown width.
- **Combination limit**: individually safe fields can jointly reveal pressure.
- **Behavior**: minimum response delay, round limit, randomized concessions
  clipped to the private limit, bucketed rejection. Otherwise trajectory
  reveals the boundary. In research, such randomization reduced inference
  accuracy by 43-50% while keeping success above 90%.
- **Observe vs enforce + audit**: as in PrivacyLib, recording and blocking
  are separate. Every decision is logged.
- **Escalation / boundary**: defined triggers do not leave without
  principal approval. Competence boundary means escalate, not improvise.

## Conversational rules
- Show result, not backstage
- Apply instructions, do not quote them
- Unknown means stop, not guess
- Competence boundary means escalate
- No free text with private data

## Architecture
1. **Projection** (`firewall/projection.py`): private -> closed public values,
   mechanical rules, combination limits, escalation, behavior.
2. **Enforcement** (`firewall/enforcer.py`): deny by default, allowlist,
   closed values, no free text, private taint requires projection,
   whole message rejected on violation.
3. **Taint** (`firewall/taint.py`): public / internal / private, highest wins.
4. **Audit** (`firewall/audit.py`): observe only, enforcement is separate.

## What this is not
Not a prompt asking the model to be discreet. Not redaction.
Not intelligent generalization by a language model.
Not a scanner for incoming attacks.
It is policy enforcement outside the model, at the output boundary.

## Run
python -m examples.demo
pytest

## Local parameters
Copy `examples/rules.example.json` to `rules.local.json`, set real thresholds
there. `rules.local.json` is gitignored. Example parameters are fictional.
