"""paper/paper.template.md + results/graded.json -> paper/paper.md (every number comes from the data)."""
import datetime as dt, json, statistics as st
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
NAMES = {"S1": "Single Claude Sonnet", "S2": "Single Grok 4.7", "T": "dtv8 team, open tools", "TC": "dtv8 team, closed book"}
g = json.load(open(HERE / "results/graded.json"))
tasks = json.load(open(HERE / "results/tasks.json"))
by = {a: [x for x in g if x["arm"] == a] for a in ("S1", "S2", "T", "TC")}
med = lambda a, k: st.median(x[k] for x in by[a]) if by[a] else float("nan")
tot = lambda a, k: sum(x[k] for x in by[a])
passed = lambda a: sum(x["pass"] for x in by[a])
s1raw = [json.loads(l) for l in open(HERE / "results/S1.jsonl")]
hidden = st.median((r["usage"].get("cache_creation_input_tokens") or 0) + (r["usage"].get("cache_read_input_tokens") or 0)
                   for r in s1raw if r.get("usage"))
rows = "\n".join(f"| {NAMES[a]} | {passed(a)}/{len(by[a])}{' (invalid: test leakage)' if a == 'T' else ''} | {med(a, 'secs'):.0f} s | {tot(a, 'calls')} | "
                 f"{tot(a, 'prompt_bytes')/1024:.1f} | {tot(a, 'output_bytes')/1024:.1f} |" for a in by if by[a])
per = ["Per task (pass = official hidden tests; seconds; T = open tools, invalid; TC = closed book):", "", "| Task | S1 | S2 | T | TC |", "|---|---|---|---|---|"]
for t in tasks:
    cells = []
    for a in ("S1", "S2", "T", "TC"):
        x = next((x for x in by[a] if x["task"] == t), None)
        cells.append("not run" if x is None else f"{'pass' if x['pass'] else 'FAIL'} ({x['secs']:.0f} s)")
    per.append(f"| {t} | " + " | ".join(cells) + " |")
fails = [f"{NAMES[x['arm']]} failed {x['task']}" + (f" (error: {x['err']})" if x.get("err") else "") +
         (f" (dtv8: {x['error']})" if x.get("error") else "") for x in g if not x["pass"]]
fails_txt = ("Failures: " + "; ".join(fails) + ".") if fails else "No arm failed a task."
mx = max(passed(a) for a in by if by[a])
best = [NAMES[a] for a in by if by[a] and passed(a) == mx]
acc = (f"All arms that ran solved {mx}/{len(tasks)}." if len(best) == sum(1 for a in by if by[a])
       else f"The most tasks were solved by: {', '.join(best)} ({mx}/{len(tasks)}).")
team_members = sorted({m for x in by["TC"] for m, v in (x.get("members") or {}).items() if (v.get("output_bytes") or 0) > 0})
import sys; sys.path.insert(0, str(HERE / "tools"))
from exposure import classify
ex = classify()
exc = classify("team_closed.jsonl")
yn = lambda b: "yes" if b else "no"
exp_rows = ["| Task | Referred to dataset file | Mentions running check() | Mentions downloading |", "|---|---|---|---|"]
exp_rows += [f"| {t} | {yn(ex[t]['file'])} | {yn(ex[t]['check'])} | {yn(ex[t]['web'])} |" for t in tasks if t in ex]
exc_rows = ["| Task | Referred to dataset file | Mentions running check() | Mentions downloading |", "|---|---|---|---|"]
exc_rows += [f"| {t} | {yn(exc[t]['file'])} | {yn(exc[t]['check'])} | {yn(exc[t]['web'])} |" for t in tasks if t in exc]
v = {"EXPOSURE": "\n".join(exp_rows), "EXPOSURE_C": "\n".join(exc_rows),
     "EXPC_ANY": sum(any(e.values()) for e in exc.values()), "TC_pass": passed("TC"), "TC_time_med": f"{med('TC', 'secs'):.0f}",
     "TC_calls_med": f"{med('TC', 'calls'):g}", "TC_PROMPT_RATIO": f"{tot('TC', 'prompt_bytes') / max(1, tot('S1', 'prompt_bytes')):.0f}", "EXP_FILE": sum(e["file"] for e in ex.values()),
     "EXP_CHECK": sum(e["check"] for e in ex.values()), "EXP_WEB": sum(e["web"] for e in ex.values()),
     "DATE": dt.date.today().isoformat(), "N": len(tasks), "TASKS": ", ".join(tasks),
     "S1_pass": passed("S1"), "S2_pass": passed("S2"), "T_pass": passed("T"),
     "TEAM_SIZE": len(team_members), "T_calls_med": f"{med('T', 'calls'):g}",
     "T_time_med": f"{med('T', 'secs'):.0f}", "S1_time_med": f"{med('S1', 'secs'):.0f}", "S2_time_med": f"{med('S2', 'secs'):.0f}",
     "PROMPT_RATIO": f"{tot('T', 'prompt_bytes') / max(1, tot('S1', 'prompt_bytes')):.0f}",
     "S1_hidden_tok": f"{hidden:,.0f}", "TABLE": rows, "PER_TASK": "\n".join(per), "FAILS": fails_txt, "ACC_SENTENCE": acc}
s = (HERE / "paper/paper.template.md").read_text()
for k, val in v.items():
    s = s.replace("{" + k + "}", str(val))
assert "{" not in s.split("## References")[0].replace("{prompt}", ""), [l for l in s.splitlines() if "{" in l][:3]
(HERE / "paper/paper.md").write_text(s)
print("paper.md written; team members seen:", team_members)
