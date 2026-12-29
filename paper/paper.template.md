# Does a multi-model debate team beat a single model on small coding tasks? A pilot study of dtv8, and how a tool-using team found the answer key

Murat A. Genc; Claude (Anthropic, Claude Opus 5.5, claude-opus-5-5); Grok (xAI, Grok 4.7, grok-4.7); Gemini (Google, Gemini helium-high via Antigravity CLI). Technical report v0.1 (pilot), {DATE}.

## Abstract

dtv8 is an open-source (MIT) framework in which several large language models from different vendors debate a task, agree on a plan, and let one leader build it while the others review. In a pre-registered pilot on {N} randomly drawn OpenAI HumanEval problems, graded with the official hidden tests, a single Claude Sonnet call and a single Grok 4.7 call (tools off) solved {S1_pass}/{N} and {S2_pass}/{N}. Our first team run let the members keep their normal read and web tools; in {EXP_FILE} of {N} runs they recognised the benchmark and referred to the dataset file on the host, in {EXP_CHECK} they report running the official hidden `check()`, and in {EXP_WEB} they mention downloading the dataset. We set that result aside and re-ran the team closed-book the same evening: benchmark files locked on the host, web tools removed, and an explicit instruction not to look the problem up. The closed-book team ({TEAM_SIZE} answering models, one debate round, consensus, one build turn) solved {TC_pass}/{N}, with {EXPC_ANY} of {N} transcripts showing any sign of the dataset. It needed a median of {TC_calls_med} model calls per task against 1, {TC_time_med} s per task against {S1_time_med} s and {S2_time_med} s, and {TC_PROMPT_RATIO}x the prompt bytes of single Sonnet calls. On tasks this small the single models are already at the ceiling, so the team adds cost, not accuracy. The leakage is the second finding: an evaluation of tool-using agent teams on a public benchmark must take the benchmark off the disk and the web, or it measures retrieval, not problem solving.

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
- **Arms.** S1: one Claude Sonnet call through the Claude Code CLI, tools off, empty working folder. S2: one Grok 4.7 call through the Grok CLI, tools off. T (open tools): one dtv8 one-shot run per task (Section 2), members with their normal talk-turn tools including web. TC (closed book, added after the leakage was found, same tasks and seed): a separate dtv8 settings folder with web tools removed from every member's commands, the HumanEval files, this study's results and the earlier runs' transcripts and checkpoints locked (file permissions) for the duration, and the brief extended with "CLOSED BOOK: work only from the docstring ... do not search for this problem, its source, a dataset or reference tests anywhere". Every arm got the same task text, the HumanEval prompt (signature plus docstring). The team got it as a file `solution.py` with a stub body.
- **Grading.** After an arm finished, its final code was run with the official hidden `check()` of that task in an isolated Python process (20 s limit). No arm ever saw the tests.
- **Endpoints.** Primary: tasks passed (pass@1, one attempt). Secondary: wall time per task, model calls per task, prompt and output bytes. Bytes count the text our harness or dtv8 sent and received; they exclude each CLI's own hidden system prompt, which adds about {S1_hidden_tok} cached input tokens per Claude call (from the CLI's usage report).
- **Concurrency.** Single-model arms ran one task at a time. The team arm ran three tasks at a time, each as its own dtv8 process with its own project folder.

## 4. Results

| Arm | Passed | Median wall time per task | Model calls (total) | Prompt KB (total) | Output KB (total) |
|---|---|---|---|---|---|
{TABLE}

![Tasks solved with the official hidden tests: single models (tools off) and the closed-book team. The open-tools team is left out: its result is invalid (Section 5).](figures/fig1-pass.svg)

![Median wall time per task, log scale.](figures/fig2-time.svg)

![Median model calls per task.](figures/fig3-calls.svg)

{PER_TASK}

{FAILS}

## 5. The leakage (main finding)

The single-model arms had tools switched off and an empty working folder; they could only answer from the task text. The team members kept the tools dtv8 normally gives them in talk turns (read files, search, web), because that is how dtv8 runs. The task text was a HumanEval prompt, which strong models recognise. In most team runs a Grok member (Grok 4.7 or Grok 4.6) said so and referred to the dataset file this study had copied into its own data folder; in several runs the members report fetching the public dataset and running the official `check()` before the consensus or the build. Other members then cited those results. Classification per run (pattern search over the members' own messages, `tools/exposure.py`):

{EXPOSURE}

Nothing in dtv8 asked for this; the members did what a diligent engineer with a search box would do. For evaluation it is fatal: a team that can reach the answer key cannot be compared with models that cannot. We therefore do **not** report the open-tools team's pass count as an accuracy figure.

**Closed-book rerun.** With the files locked and web tools removed, the same pattern search over the closed-book transcripts finds:

{EXPOSURE_C}

The closed-book team solved {TC_pass}/{N}. This is the team figure we report. The pre-registration had stated "never shown to any arm"; that rule was violated by the setup, not by the grading, and we record it as a deviation.

## 6. Discussion



**Accuracy.** Both single models solved {S1_pass}/{N} and {S2_pass}/{N} without tools; the closed-book team solved {TC_pass}/{N}. With n = {N} no difference is statistically meaningful, and HumanEval is near ceiling for current models and public, so it is the wrong instrument for a team-versus-single accuracy question. On short, fully specified functions the team added cost, not accuracy.

**Cost.** The closed-book numbers are the clean ones (the open-tools runs include the extra work of finding the tests). The cost is structural: one round with M members plus consensus and build is M + 2 calls, and the consensus and build turns read everything the members wrote, so prompt volume grows with team size. Our companion report on token flow in debate [8] measured the same effect on a real debate: member-message history was about 65% of all prompt bytes. Shorter member messages (the D8 codebook language studied there) and a claim ledger are the levers for this overhead; they were not switched on in this pilot.

**What the team is for.** The cases where a team should pay off are the ones this benchmark does not contain: ambiguous specifications, multi-file changes, tasks where one vendor's model has a blind spot, long runs where a member runs out of quota or crashes mid-edit, and anything where a second reader catches a wrong assumption before it is built. The robustness features in Section 2 exist for those cases.

## 7. Limitations

Test leakage in the first team arm (Section 5); the closed-book arm locked files by permission, which a member with a shell could in principle undo, so its transcripts were checked. n = {N}, one attempt per arm and task, one host, one evening. HumanEval is near ceiling and may be in the models' training data. The team's composition was whatever was online; one configured member was excluded for speed. Wall time depends on vendor load at the time of the run. Bytes are a proxy for tokens: only Claude reports token usage through its CLI. The team arm ran three tasks in parallel, which may have slowed it through shared rate limits.

## 8. Next steps (the full study)

0. Closed-book by design from the start: benchmark never on the evaluation host, web tools off, build turns sandboxed; a held-out task set published after the models' cut-offs.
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
