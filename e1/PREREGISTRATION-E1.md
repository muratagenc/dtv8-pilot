# Study E1 pre-registration: does encoding frozen debate history save time or tokens in a live team?

Written and pushed BEFORE any counted run (git history of this file is the timestamp). Code: dtv8 commit 7cdfbb9 (private repo; the code paths used are described in the report), d8lang commit 946f53b (public).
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
