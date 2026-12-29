# Pilot pre-registration (file written 2026-12-28 21:18 EST, before any run)

Question: on small, well-specified coding tasks, does a multi-model debate team (dtv8) solve more tasks than a single
model, and what does it cost in wall time, model calls and tokens?

- Tasks: 10 OpenAI HumanEval problems, chosen by `random.Random(20261228).sample(all 164 ids, 10)` (results/tasks.json).
  Dataset file sha256 b796127e...79ef; all 164 canonical solutions pass their tests (checked before the runs).
- Arms (same task text for every arm: the HumanEval prompt = signature + docstring):
  S1 single Claude Sonnet (one call, no tools), S2 single Grok 4.7 (one call, no tools),
  T  dtv8 team: 1 debate round, consensus, one build turn by the leader, no hidden tests.
- Grading: the official hidden `check()` of each task, run after the arm finished; never shown to any arm.
- Endpoints: pass@1 per arm (primary); wall time per task; model calls; tokens where the CLI reports them.
- One attempt per task per arm. No re-runs to improve a score. Failures and timeouts count as fails.
- Known limits stated up front: n=10 is a pilot (no significance claims); HumanEval is near ceiling for current models
  and may be in their training data; one hardware host; team = the members online tonight.

## Deviations (logged as they happened)
- Team arm, first try on HumanEval/23 stopped in preflight before any model saw the task: grok-4.6 is a required member in
  the dtv8 config and had been switched off. Harness fixed (grok-4.6 stays in); that try is not counted as an attempt.
  Team = Grok 4.7 (leader/builder), Grok 4.6, Claude Opus 5.5, Claude Sonnet, Gemini (helium-high), DeepSeek.
- Claude Opus 5.5 (member "opus") failed every team call: its CLI account returned "issue with the selected model
  (claude-opus-5-5)". Not fixed during the runs (one attempt per task); reported in the paper. Answering team: Grok 4.7
  (leader/builder), Grok 4.6, Claude Sonnet, Gemini, DeepSeek.
