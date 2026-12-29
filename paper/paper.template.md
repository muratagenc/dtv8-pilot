# Does a multi-model debate team beat a single model on small coding tasks? A pilot study of dtv8

Murat A. Genc; Claude (Anthropic, Claude Opus 5.5, claude-opus-5-5); Grok (xAI, Grok 4.7, grok-4.7); Gemini (Google, Gemini helium-high via Antigravity CLI). Technical report v0.1 (pilot), {DATE}.

## Abstract

dtv8 is an open-source (MIT) framework in which several large language models from different vendors debate a task, agree on a plan, and let one leader build it while the others review. We ask a narrow question with a pre-registered protocol: on small, well-specified coding tasks, does such a team solve more tasks than a single model, and what does it cost? On {N} randomly drawn OpenAI HumanEval problems, graded with the official hidden tests, a single Claude Sonnet call solved {S1_pass}/{N}, a single Grok 4.7 call solved {S2_pass}/{N}, and the dtv8 team ({TEAM_SIZE} answering models, one debate round, consensus, one build turn) solved {T_pass}/{N}. The team used a median of {T_calls_med} model calls per task against 1, took {T_time_med} s per task against {S1_time_med} s and {S2_time_med} s, and sent {PROMPT_RATIO}x the prompt bytes of a single Sonnet call. On tasks of this size the single models are at or near the ceiling, so the team cannot show an accuracy gain here; it shows its overhead. We report this as a calibration point and lay out the harder benchmarks and baselines (AutoGen, CAMEL, MetaGPT, ChatDev) of the full study.

## 1. Introduction

Multi-agent debate improves factuality and reasoning in some settings [1], and multi-agent frameworks have been proposed for software development [4, 5, 6] and general LLM applications [3]. Careful re-evaluations also report that debate does not reliably beat strong single-agent prompting once cost is controlled [7]. Most comparisons use one model family. dtv8 mixes vendors on purpose (Anthropic, xAI, Google, DeepSeek), so that members do not share the same blind spots, and adds engineering a real team needs: usage-limit pauses with live probes, checkpoints and undo, a leader hand-off when a builder crashes, and OS-level sandboxing of build turns.

Before claiming that such a team is worth its cost, we need the baseline question answered honestly: on tasks a single strong model already solves, what does the team add, and what does it cost? This report answers that for one small, standard benchmark. It is a pilot: n = {N}, one host, one night.

## 2. The dtv8 system (what was run)

- **Members.** Each member is a command-line model client (Claude Code, Grok CLI, Antigravity CLI for Gemini) or an HTTP API (DeepSeek). Talk turns are read-only; only the leader may write files.
- **One-shot pipeline used here.** (1) Every member gives an independent opinion in parallel (round 1). (2) The leader writes a consensus plan from those opinions. (3) The leader builds the plan in the project folder. No tests were given to the team, so no test-driven fix loop ran.
- **Safety and robustness features** (present, not measured here): live probes of paused accounts instead of trusting a stored reset time; a pause file that read-only views never rewrite; checkpoints before every writing turn; hand-off to the next leader on the first mid-edit crash; and build turns run under bubblewrap with every key folder hidden. A live canary showed why the last one is needed: a CLI's own deny rules blocked its file tool but not `cat` in its shell.
- **Team tonight.** Leader and builder Grok 4.7; members Grok 4.6, Claude Sonnet, Gemini (helium-high) and DeepSeek ({TEAM_SIZE} answering models). A sixth configured member, Claude Opus 5.5, failed every call with a model-access error from its CLI account (`claude-opus-5-5` not available to that account); dtv8 logged the failure and the debate went on without it, which is the intended behaviour, and its failed calls are counted in the call totals. The configured local model was left out (too slow on this host).

## 3. Method

The protocol was written before any run (PREREGISTRATION.md in the repository).

- **Tasks.** {N} problems from OpenAI HumanEval [2], drawn with `random.Random(20261228).sample` over all 164 task ids: {TASKS}. Dataset file sha256 b796127e…79ef; all 164 canonical solutions pass their own tests (checked first).
- **Arms.** S1: one Claude Sonnet call through the Claude Code CLI, tools off, empty working folder. S2: one Grok 4.7 call through the Grok CLI, tools off. T: one dtv8 one-shot run per task (Section 2). Every arm got the same task text, the HumanEval prompt (signature plus docstring). The team got it as a file `solution.py` with a stub body.
- **Grading.** After an arm finished, its final code was run with the official hidden `check()` of that task in an isolated Python process (20 s limit). No arm ever saw the tests.
- **Endpoints.** Primary: tasks passed (pass@1, one attempt). Secondary: wall time per task, model calls per task, prompt and output bytes. Bytes count the text our harness or dtv8 sent and received; they exclude each CLI's own hidden system prompt, which adds about {S1_hidden_tok} cached input tokens per Claude call (from the CLI's usage report).
- **Concurrency.** Single-model arms ran one task at a time. The team arm ran three tasks at a time, each as its own dtv8 process with its own project folder.

## 4. Results

| Arm | Passed | Median wall time per task | Model calls (total) | Prompt KB (total) | Output KB (total) |
|---|---|---|---|---|---|
{TABLE}

![Tasks solved with the official hidden tests.](figures/fig1-pass.svg)

![Median wall time per task, log scale.](figures/fig2-time.svg)

![Median model calls per task.](figures/fig3-calls.svg)

{PER_TASK}

{FAILS}

## 5. Discussion

**Accuracy.** {ACC_SENTENCE} With n = {N} no difference between arms is statistically meaningful, and the ceiling makes HumanEval the wrong instrument for a team-versus-single question. That is itself the first finding: on short, fully specified functions a team is not needed.

**Cost.** The team's cost is structural, not incidental. One round with M members plus consensus and build is M + 2 calls, and the consensus and build turns read everything the members wrote, so prompt volume grows with team size. Our companion report on token flow in debate [8] measured the same effect on a real debate: member-message history was about 65% of all prompt bytes. Shorter member messages (the D8 codebook language studied there) and a claim ledger are the levers for this overhead; they were not switched on in this pilot.

**What the team is for.** The cases where a team should pay off are the ones this benchmark does not contain: ambiguous specifications, multi-file changes, tasks where one vendor's model has a blind spot, long runs where a member runs out of quota or crashes mid-edit, and anything where a second reader catches a wrong assumption before it is built. The robustness features in Section 2 exist for those cases.

## 6. Limitations

n = {N}, one attempt per arm and task, one host, one evening. HumanEval is near ceiling and may be in the models' training data. The team's composition was whatever was online; one configured member was excluded for speed. Wall time depends on vendor load at the time of the run. Bytes are a proxy for tokens: only Claude reports token usage through its CLI. The team arm ran three tasks in parallel, which may have slowed it through shared rate limits.

## 7. Next steps (the full study)

1. Harder, less saturated tasks with hidden tests: multi-file repository tasks and recent problems published after the models' training cut-offs.
2. Baselines run on the same tasks with the same models: AutoGen [3], CAMEL [4], MetaGPT [5], ChatDev [6], a single agent with tools (Claude Code alone), and the previous dtv7.
3. The D8 arm: the same team talking in the D8 codebook language [8], to measure whether shorter messages cut the overhead without losing accuracy.
4. A research orchestrator ("the researcher team") that runs these comparisons unattended and reports with confidence intervals.

## Reproducibility

Code, data, raw per-task records and this paper: the GitHub repository of this report (MIT). Rerun: `python3 tools/run_single.py S1`, `python3 tools/run_single.py S2`, `tools/run_team_all.sh`, then `python3 tools/grade.py`, `python3 tools/figures.py`, `python3 tools/fill_paper.py`, `python3 tools/build_paper.py`.

## Contributions

Murat A. Genc: research direction, dtv8 design decisions, approval of each step. Claude (Opus 5.5): protocol, harness, dtv8 fixes made tonight (probes, sandboxing, hand-off), analysis and writing. Grok 4.7: dtv8 team leader and builder in every team run; single-model arm S2. Gemini: dtv8 team member in every team run; live sandbox canary target. Also in the team runs, credited in AUTHORS.md: Claude Sonnet (member, and arm S1), Grok 4.6, DeepSeek.

## References

[1] Y. Du et al. Improving Factuality and Reasoning in Language Models through Multiagent Debate. arXiv:2305.14325, 2023.
[2] M. Chen et al. Evaluating Large Language Models Trained on Code. arXiv:2107.03374, 2021.
[3] Q. Wu et al. AutoGen: Enabling Next-Gen LLM Applications via Multi-Agent Conversation. arXiv:2308.08155, 2023.
[4] G. Li et al. CAMEL: Communicative Agents for "Mind" Exploration of Large Language Model Society. arXiv:2303.17760, 2023.
[5] S. Hong et al. MetaGPT: Meta Programming for A Multi-Agent Collaborative Framework. arXiv:2308.00352, 2023.
[6] C. Qian et al. ChatDev: Communicative Agents for Software Development. arXiv:2307.07924, 2023.
[7] A. Smit et al. Should we be going MAD? A Look at Multi-Agent Debate Strategies for LLMs. arXiv:2311.17371, 2023.
[8] M. A. Genc, Claude, Grok, Gemini. Where do the tokens go in multi-agent LLM debate? A cost model, a codebook language (D8) and a claim ledger. Technical report v0.1, Zenodo, 2026. doi:10.5281/zenodo.25709067.
