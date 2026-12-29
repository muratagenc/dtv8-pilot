# Study E1 results: English vs terse English vs D8 in a 5-model debate room

Run 2026-12-29 02:40-10:03 EST under protocol v2 (see PREREGISTRATION-E1.md and its change log). 6 tasks x 3 arms,
one run each, 18 of 18 runs finished (exit 0, consensus reached). Quality was judged blind by Claude Opus (outside
the team) against each task's fixed checklist. Analysis: `tools/analyze_e1.py`, output `data/v2/analysis.json`.

## Primary result (pre-registered rule)

**No gain.** The rule asked for D8 to be faster than both other arms in at least 5 of 6 tasks, with a quality loss of
at most 1 checklist item. D8 was fastest in 2 of 6 tasks (T1, T4), and in both of those its compression was **off**
(see below), so neither win comes from the D8 language.

| Arm | Median wall time | vs English (median ratio, 95% CI) | Median calls | Median prompt KB | Mean quality |
|---|---|---|---|---|---|
| English | 22.7 min | 1 | 18 | 487 | 0.86 |
| Terse | 21.5 min | 0.99 (0.87-1.40) | 36.5 | 518 | 0.89 |
| D8 | 23.2 min | 0.96 (0.86-1.13) | 18.5 | 514 | 0.82 |

Both CIs include 1: no arm is measurably faster than English.

## Per run

| Task | English min / q | Terse min / q | D8 min / q | D8 compression |
|---|---|---|---|---|
| T1 | 20.8 / 1.0 | 18.7 / 1.0 | 18.6 / 1.0 | off (start check failed) |
| T2 | 19.3 / 0.8 | 19.9 / 1.0 | 22.0 / 0.8 | on (16 turns) |
| T3 | 21.8 / 1.0 | 22.3 / 0.8 | 24.4 / 0.8 | on (15 turns) |
| T4 | 35.0 / 1.0 | 33.7 / 0.8 | 30.3 / 1.0 | off (start check failed) |
| T5 | 23.6 / 0.6 | 41.7 / 1.0 | 24.3 / 0.8 | off (start check failed) |
| T6 | 24.6 / 0.75 | 20.7 / 0.75 | 21.0 / 0.5 | off (start check failed) |

Terse compression was on in all 6 runs (start-check median ratio 0.89-0.93).

## Findings

1. **D8 was unreliable.** The encoder (Sonnet) failed D8's start check (`unknown_act`: a line broke the grammar) in
   4 of 6 sessions, so those sessions ran in plain English. A live check before the restart had passed 6 of 6, so
   the failure is random per session. Within sessions that did compress, 1 of 32 encodings was rejected.
2. **Where D8 compressed (T2, T3), it was slower and used more prompt bytes than English** (wall +14% and +12%;
   prompt bytes +37% and +22%), with equal or lower quality.
3. **Compression did not cut prompt bytes.** Every compressed message costs an extra encoder call (calls roughly
   double: 36-41 vs 17-20), and those calls send their own prompts. The messages are likely a small part of each prompt
   next to the code and files the agents read, so shorter messages save little.
4. **Run-to-run noise is about +/-15%.** The 4 uncompressed D8 sessions ran the same protocol as English and still
   differed from it by 0.85-1.03x in wall time. Any real effect of the language smaller than that cannot be seen with
   one run per cell.
5. **Quality held up in all arms** (0.82-0.89 mean); the D8 arm's mean loss vs English was 0.17 checklist items,
   inside the allowed 1 item. With one run per cell this difference is not meaningful.

## What did not go as planned (all reported)

- Protocol v1 was stopped after its first counted runs: the start gate switched compression off in T1 terse (ratio
  0.90 over the 0.85 limit) and T1 d8. Fix (d8lang 348a757, `lang_max_ratio=1.0`) and restart as v2; v1 data is kept
  in `data/aborted-v1/` and excluded from the analysis.
- The runner crashed once right after the first v2 run (`results/raw` missing after a folder move). Fixed; T1 english
  was rerun as registered.
- After T1 d8 failed its start check, the owner chose to continue as registered (no third protocol change); see the
  change log.

## Data

`data/v2/` (runs.jsonl, judge.jsonl, analysis.json, raw/ session files) and `data/aborted-v1/`. Local paths were
replaced by `<WORK>/`, `<HOME>/` and `<TMP>`, and the sidecar field `key` (a turn content hash) was renamed
`turn_hash` by `tools/sanitize_e1.py`.

## What this means for dtv8

In this setup, an invented compact language between agents did not save wall time, and its reliability was the main
problem. Next steps worth testing: (a) a check that retries the encoder instead of switching D8 off for the whole
session, (b) compressing only long messages, so the extra encoder call pays off, (c) 3+ runs per cell to get under
the 15% noise.
