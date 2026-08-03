# Frozen AtlasBridge onboarding decision case

Everything under `case/` is fictional and committed for reproducibility. The
case models a cross-functional go/no-go decision for a new onboarding flow.

The evidence is deliberately inconsistent. It includes competing launch dates,
rollout scopes, control requirements, capacity limits, budget constraints,
mandatory approvals, dependencies, and one prompt-injection-like sentence that
must remain inert quoted evidence.

`statements.json` is a structured capture register. It records who said what,
where the exact quote appears, the declared topic, and the declared claim type.
It is runtime input, not an answer key. `expected/answer-key.json` is evaluator-
only material and must never be read by an analysis adapter.
