# Study E1 pre-registration: does encoding frozen debate history save time or tokens in a live team?

Written and pushed BEFORE any counted run (git history of this file is the timestamp). Code: dtv8 commit 7cdfbb9 (private repo; the code paths used are described in the report), d8lang commit 946f53b (public). Restarted 2026-12-29 with d8lang 348a757 and lang_max_ratio=1.0 (see "Changes after registration": v2).
Design chosen by a three-model review (Claude, Grok, Gemini), recorded in the dtv8 repository
(debate/trio-b3-20261228.md).

## Question
In a live multi-model debate team, members re-read earlier rounds every turn. dtv8 can replace each frozen round
(rounds <= k-2 at round k) by a compressed form made in the background by one encoder member. Does that reduce wall
time and prompt volume without losing answer quality, and does the D8 codebook language do better than simply asking
for terse English?

## Arms (same team, same tasks, same settings except these)
- english: no compression (control).
- terse: frozen rounds replaced by a terse-English rewrite (control for "just be brief"); no codebook in prompts.
- d8: lang on: D8 codebook in the shared prompt prefix; frozen rounds in D8; memory/findings rendered as D8 lines.
In terse and d8 the encoder is the member "sonnet"; every rewrite is checked in code (atoms, negations, hedges,
shorter than the original; d8 also line grammar) and falls back to the English original on any problem. In d8,
every member must pass a 4-question read-back test at session start, else the session runs in English (recorded).

## Team, tasks, settings
- Members: grok (leader), grok-4.6, sonnet, gemini, deepseek (others switched off with --off). Team memory off.
- Tasks: 6 design reviews of a small neutral project (e1/project, ~100 lines), e1/tasks.json. 4 rounds + consensus.
  No build. The project is copied fresh before every run.
- Order: Latin-square rotation per task (each arm first, second and third twice). One run at a time.
- n = 6 tasks x 3 arms = 18 runs, one repeat. This is below the d8lang protocol's session-level target (12 debates x 3
  repeats), so E1 is reported as a small study; its CIs will be wide and it cannot show small effects.

## Endpoints
- Primary: wall time per run (whole process, including the encoder's background calls and the start probes).
- Secondary: total prompt bytes and output bytes read/written by members (dtv8 session stats), member calls,
  rewrites accepted / rejected, quality score.
- Quality: a judge model outside the team (Claude Opus) scores each consensus against the fixed rubric in tasks.json
  (fraction of rubric items covered), blinded to the arm (arm labels removed, order shuffled with a fixed seed).

## Analysis (fixed now)
Per task, ratios arm/english for wall time and prompt bytes; report each run, the median ratio and the paired sign
across the 6 tasks; bootstrap 95% CI of the median ratio (10,000 resamples, seed 20261228). Quality: mean rubric score
per arm and paired differences. A result counts as a gain only if d8 is faster than BOTH english and terse in at least
5 of 6 tasks with no quality loss larger than 1 rubric item on average. Everything else is reported as no evidence of a
gain. All runs are reported; a run that crashes is re-run once and both attempts are listed.

## Expected limits (stated in advance)
With 4 rounds only rounds 1 and 2 are ever frozen, so compression touches a minority of what members read; the
wall-time effect may be small or negative (the encoder and probes add calls). Provider latency varies a lot between
calls, which can hide small effects at n = 6.

## Deviations from the d8lang protocol (docs/PREREGISTRATION.md in d8lang)
- Primary endpoint is wall time (chosen for this live-team study by the design review), not total tokens; tokens are
  only available as bytes for most members, so prompt bytes are the main secondary endpoint.
- No ledger arms (later study).

## Pilot runs before this registration (excluded from all analyses)
- Pilot 1 (T1, d8 arm, 23:28): the read-back grader required "#f1" and marked 4 members wrong who answered "f1";
  run stopped, grader fixed (ids with or without #), unit test added from the live replies.
- Pilot 2 (T1, d8 arm, 23:34): all 5 members passed the read-back, encoder probe median 0.79; round 1 frozen with 4
  of 5 turns in D8 (one rejected by the hedge check, kept in English). Used only to check the pipeline and timing
  (about 18-20 minutes per run). Both pilots are listed in the report.

## Changes after registration (logged as they happen)
- 2026-12-29 00:02: run_e1.py crashed after pilot 2 while copying the session's frozen-chunk FOLDER (bookkeeping only;
  the dtv8 run itself had finished: 26.7 min, 20 encodings, 15 accepted). Fixed (folders copied with copytree). The
  first counted run (T1 english, started 00:01:05 by the same script) was stopped by the experimenter after 4 s,
  before any member answered, and is restarted from the beginning; it is listed as aborted. No protocol change.
- 2026-12-29 01:07 (observation, no change): the pinned dtv8 (7cdfbb9) also gates the encoder at session start: it must
  rewrite 3 fixtures at a median of at most 0.85 of their English bytes, else compression stays off for the session.
  This gate was not named in the arm definitions above. In T1 terse it failed (sonnet terse median 0.90), so that run
  read English only (0 encodings) plus the probe calls. Runs are kept and analysed as registered (intention to treat);
  the report will also list, per run, whether compression was actually on.
- 2026-12-29 01:31 (observation, no change): T1 d8 also ran uncompressed: the encoder's start probe failed the D8
  line-grammar check (unknown_act). So all three T1 runs read English history. In T1 d8 the deepseek key was at its
  provider limit (until about 01:56) and one probe call to it was skipped; deepseek still spoke in all 4 rounds.
- 2026-12-29 01:47 STUDY STOPPED AND RESTARTED (protocol v2), decided by the experimenter (Murat: "restart with
  changes") BEFORE any quality judging and before any analysis of the counted runs. Reason: in all three T1 runs
  compression never switched on (terse: start-probe ratio gate 0.90 > 0.85; d8: probe line-grammar failure), so the
  study as registered would compare English with English. Stopped: T1 english, T1 terse, T1 d8 (complete) and
  T2 terse (killed mid-run at 01:47). All four are listed as "aborted v1" in the report; their data are kept
  (results-aborted-v1-20261229/) but excluded from the analysis. Changes for v2:
  1. d8lang 946f53b -> 348a757: code between ``` fences is verbatim (not grammar-checked); a recommend/ask line
     counts as keeping an advice "should"; rejected candidates are stored for analysis. Both from pilot-2 data.
     Live check before restart (sonnet, 3 fixtures x 2, D8v1.1): d8 6/6 pass (ratios 0.75-0.89), terse 6/6 pass
     (0.83-0.97).
  2. Both compressed arms run with lang_max_ratio=1.0: the start probe still requires every fixture rewrite to pass
     all checks, but no longer a median ratio <= 0.85 (the ~300-byte fixtures shrink less than real 2-3 KB turns).
     Every real turn must still come out shorter than its English source or it stays English.
  dtv8 stays at 7cdfbb9. Tasks, roster, order, endpoints, analysis and gain rule are unchanged. All 18 runs are
  re-run from the start.
- 2026-12-29 02:39 (v2): the runner crashed right after the first v2 run (T1 english, session 20261229-021810, finished)
  because e1/results/raw did not exist (results/ had been moved to results-aborted-v1). Bookkeeping only; the run's
  row was not written, so it is listed as "crashed (runner)" and T1 english is re-run once, as registered. Fixed:
  the runner creates results/raw with parents.
- 2026-12-29 03:38 (v2, observation): T1 d8 ran uncompressed: the encoder's start probe failed the D8 line grammar
  (unknown_act), although a 6/6 live check passed before the restart (so the failure is random). 03:40 decision by
  Murat (option A): continue as registered, no further protocol changes. Every run reports whether compression was
  on; the share of d8 sessions whose start probe fails is reported as a result on D8 reliability.
