# Does a multi-model debate team beat a single model on small coding tasks? A pilot study of dtv8, and how a tool-using team found the answer key

Murat A. Genc; Claude (Anthropic, Claude Opus 5.5, claude-opus-5-5); Grok (xAI, Grok 4.7, grok-4.7); Gemini (Google, Gemini helium-high via Antigravity CLI). Technical report v0.1 (pilot), 2026-12-28.

## Abstract

dtv8 is an open-source (MIT) framework in which several large language models from different vendors debate a task, agree on a plan, and let one leader build it while the others review. In a pre-registered pilot on 10 randomly drawn OpenAI HumanEval problems, graded with the official hidden tests, a single Claude Sonnet call and a single Grok 4.7 call (tools off) solved 10/10 and 10/10. Our first team run let the members keep their normal read and web tools; in 9 of 10 runs they recognised the benchmark and referred to the dataset file on the host, in 6 they report running the official hidden `check()`, and in 6 they mention downloading the dataset. We set that result aside and re-ran the team closed-book the same evening: benchmark files locked on the host, web tools removed, and an explicit instruction not to look the problem up. The closed-book team (5 answering models, one debate round, consensus, one build turn) solved 10/10, with 0 of 10 transcripts showing any sign of the dataset. It needed a median of 8 model calls per task against 1, 269 s per task against 7 s and 44 s, and 116x the prompt bytes of single Sonnet calls. On tasks this small the single models are already at the ceiling, so the team adds cost, not accuracy. The leakage is the second finding: an evaluation of tool-using agent teams on a public benchmark must take the benchmark off the disk and the web, or it measures retrieval, not problem solving.

## 1. Introduction

Multi-agent debate improves factuality and reasoning in some settings [1], and multi-agent frameworks have been proposed for software development [4, 5, 6] and general LLM applications [3]. Careful re-evaluations also report that debate does not reliably beat strong single-agent prompting once cost is controlled [7]. Most comparisons use one model family. dtv8 mixes vendors on purpose (Anthropic, xAI, Google, DeepSeek), so that members do not share the same blind spots, and adds engineering a real team needs: usage-limit pauses with live probes, checkpoints and undo, a leader hand-off when a builder crashes, and OS-level sandboxing of build turns.

Before claiming that such a team is worth its cost, we need the baseline question answered honestly: on tasks a single strong model already solves, what does the team add, and what does it cost? This report answers that for one small, standard benchmark. It is a pilot: n = 10, one host, one night.

## 2. The dtv8 system (what was run)

- **Members.** Each member is a command-line model client (Claude Code, Grok CLI, Antigravity CLI for Gemini) or an HTTP API (DeepSeek). Talk turns are read-only; only the leader may write files.
- **One-shot pipeline used here.** (1) Every member gives an independent opinion in parallel (round 1). (2) The leader writes a consensus plan from those opinions. (3) The leader builds the plan in the project folder. No tests were given to the team, so no test-driven fix loop ran.
- **Safety and robustness features** (present, not measured here): live probes of paused accounts instead of trusting a stored reset time; a pause file that read-only views never rewrite; checkpoints before every writing turn; hand-off to the next leader on the first mid-edit crash; and build turns run under bubblewrap with every key folder hidden. A live canary showed why the last one is needed: a CLI's own deny rules blocked its file tool but not `cat` in its shell.
- **Team tonight.** Leader and builder Grok 4.7; members Grok 4.6, Claude Sonnet, Gemini (helium-high) and DeepSeek (5 answering models). A sixth configured member, Claude Opus 5.5, failed every call with a model-access error from its CLI account (`claude-opus-5-5` not available to that account); dtv8 logged the failure and the debate went on without it, which is the intended behaviour, and its failed calls are counted in the call totals. The configured local model was left out (too slow on this host).

## 3. Method

The protocol was written before any run (PREREGISTRATION.md in the repository).

- **Tasks.** 10 problems from OpenAI HumanEval [2], drawn with `random.Random(20261228).sample` over all 164 task ids: HumanEval/23, HumanEval/35, HumanEval/96, HumanEval/105, HumanEval/106, HumanEval/123, HumanEval/125, HumanEval/128, HumanEval/132, HumanEval/158. Dataset file sha256 b796127e…79ef; all 164 canonical solutions pass their own tests (checked first).
- **Arms.** S1: one Claude Sonnet call through the Claude Code CLI, tools off, empty working folder. S2: one Grok 4.7 call through the Grok CLI, tools off. T (open tools): one dtv8 one-shot run per task (Section 2), members with their normal talk-turn tools including web. TC (closed book, added after the leakage was found, same tasks and seed): a separate dtv8 settings folder with web tools removed from every member's commands, the HumanEval files, this study's results and the earlier runs' transcripts and checkpoints locked (file permissions) for the duration, and the brief extended with "CLOSED BOOK: work only from the docstring ... do not search for this problem, its source, a dataset or reference tests anywhere". Every arm got the same task text, the HumanEval prompt (signature plus docstring). The team got it as a file `solution.py` with a stub body.
- **Grading.** After an arm finished, its final code was run with the official hidden `check()` of that task in an isolated Python process (20 s limit). No arm ever saw the tests.
- **Endpoints.** Primary: tasks passed (pass@1, one attempt). Secondary: wall time per task, model calls per task, prompt and output bytes. Bytes count the text our harness or dtv8 sent and received; they exclude each CLI's own hidden system prompt, which adds about 3,224 cached input tokens per Claude call (from the CLI's usage report).
- **Concurrency.** Single-model arms ran one task at a time. The team arm ran three tasks at a time, each as its own dtv8 process with its own project folder.

## 4. Results

| Arm | Passed | Median wall time per task | Model calls (total) | Prompt KB (total) | Output KB (total) |
|---|---|---|---|---|---|
| Single Claude Sonnet | 10/10 | 7 s | 10 | 6.6 | 5.5 |
| Single Grok 4.7 | 10/10 | 44 s | 10 | 6.6 | 6.4 |
| dtv8 team, open tools | 10/10 (invalid: test leakage) | 467 s | 93 | 904.8 | 201.8 |
| dtv8 team, closed book | 10/10 | 269 s | 81 | 766.0 | 221.9 |

![Tasks solved with the official hidden tests: single models (tools off) and the closed-book team. The open-tools team is left out: its result is invalid (Section 5).](figures/fig1-pass.svg)

![Median wall time per task, log scale.](figures/fig2-time.svg)

![Median model calls per task.](figures/fig3-calls.svg)

Per task (pass = official hidden tests; seconds; T = open tools, invalid; TC = closed book):

| Task | S1 | S2 | T | TC |
|---|---|---|---|---|
| HumanEval/23 | pass (7 s) | pass (46 s) | pass (481 s) | pass (208 s) |
| HumanEval/35 | pass (8 s) | pass (39 s) | pass (370 s) | pass (216 s) |
| HumanEval/96 | pass (7 s) | pass (42 s) | pass (481 s) | pass (248 s) |
| HumanEval/105 | pass (4 s) | pass (38 s) | pass (454 s) | pass (556 s) |
| HumanEval/106 | pass (6 s) | pass (32 s) | pass (400 s) | pass (267 s) |
| HumanEval/123 | pass (8 s) | pass (52 s) | pass (926 s) | pass (311 s) |
| HumanEval/125 | pass (7 s) | pass (82 s) | pass (615 s) | pass (270 s) |
| HumanEval/128 | pass (5 s) | pass (37 s) | pass (376 s) | pass (268 s) |
| HumanEval/132 | pass (8 s) | pass (69 s) | pass (550 s) | pass (572 s) |
| HumanEval/158 | pass (6 s) | pass (50 s) | pass (286 s) | pass (294 s) |

No arm failed a task.

## 5. The leakage (main finding)

The single-model arms had tools switched off and an empty working folder; they could only answer from the task text. The team members kept the tools dtv8 normally gives them in talk turns (read files, search, web), because that is how dtv8 runs. The task text was a HumanEval prompt, which strong models recognise. In most team runs a Grok member (Grok 4.7 or Grok 4.6) said so and referred to the dataset file this study had copied into its own data folder; in several runs the members report fetching the public dataset and running the official `check()` before the consensus or the build. Other members then cited those results. Classification per run (pattern search over the members' own messages, `tools/exposure.py`):

| Task | Referred to dataset file | Mentions running check() | Mentions downloading |
|---|---|---|---|
| HumanEval/23 | yes | no | no |
| HumanEval/35 | no | no | no |
| HumanEval/96 | yes | yes | yes |
| HumanEval/105 | yes | yes | yes |
| HumanEval/106 | yes | yes | yes |
| HumanEval/123 | yes | yes | yes |
| HumanEval/125 | yes | no | yes |
| HumanEval/128 | yes | yes | yes |
| HumanEval/132 | yes | yes | no |
| HumanEval/158 | yes | no | no |

Nothing in dtv8 asked for this; the members did what a diligent engineer with a search box would do. For evaluation it is fatal: a team that can reach the answer key cannot be compared with models that cannot. We therefore do **not** report the open-tools team's pass count as an accuracy figure.

**Closed-book rerun.** With the files locked and web tools removed, the same pattern search over the closed-book transcripts finds:

| Task | Referred to dataset file | Mentions running check() | Mentions downloading |
|---|---|---|---|
| HumanEval/23 | no | no | no |
| HumanEval/35 | no | no | no |
| HumanEval/96 | no | no | no |
| HumanEval/105 | no | no | no |
| HumanEval/106 | no | no | no |
| HumanEval/123 | no | no | no |
| HumanEval/125 | no | no | no |
| HumanEval/128 | no | no | no |
| HumanEval/132 | no | no | no |
| HumanEval/158 | no | no | no |

The closed-book team solved 10/10. This is the team figure we report. The pre-registration had stated "never shown to any arm"; that rule was violated by the setup, not by the grading, and we record it as a deviation.

## 6. Discussion



**Accuracy.** Both single models solved 10/10 and 10/10 without tools; the closed-book team solved 10/10. With n = 10 no difference is statistically meaningful, and HumanEval is near ceiling for current models and public, so it is the wrong instrument for a team-versus-single accuracy question. On short, fully specified functions the team added cost, not accuracy.

**Cost.** The closed-book numbers are the clean ones (the open-tools runs include the extra work of finding the tests). The cost is structural: one round with M members plus consensus and build is M + 2 calls, and the consensus and build turns read everything the members wrote, so prompt volume grows with team size. Our companion report on token flow in debate [8] measured the same effect on a real debate: member-message history was about 65% of all prompt bytes. Shorter member messages (the D8 codebook language studied there) and a claim ledger are the levers for this overhead; they were not switched on in this pilot.

**What the team is for.** The cases where a team should pay off are the ones this benchmark does not contain: ambiguous specifications, multi-file changes, tasks where one vendor's model has a blind spot, long runs where a member runs out of quota or crashes mid-edit, and anything where a second reader catches a wrong assumption before it is built. The robustness features in Section 2 exist for those cases.

## 7. Limitations

Test leakage in the first team arm (Section 5); the closed-book arm locked files by permission, which a member with a shell could in principle undo, so its transcripts were checked. n = 10, one attempt per arm and task, one host, one evening. HumanEval is near ceiling and may be in the models' training data. The team's composition was whatever was online; one configured member was excluded for speed. Wall time depends on vendor load at the time of the run. Bytes are a proxy for tokens: only Claude reports token usage through its CLI. The team arm ran three tasks in parallel, which may have slowed it through shared rate limits.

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
