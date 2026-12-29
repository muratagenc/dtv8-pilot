"""Study E1 analysis, exactly as pre-registered (PREREGISTRATION-E1.md, "Analysis").

Per task: ratio arm/english for wall time and prompt bytes; median ratio over tasks with a bootstrap 95% CI
(10,000 resamples, seed 20261228); number of tasks where the arm is lower. Quality: mean rubric score per arm and the
paired difference vs english (in rubric items). Gain rule: d8 faster than BOTH english and terse in >= 5 of 6 tasks
and mean quality loss <= 1 rubric item. Writes e1/results/analysis.json and prints a table.
"""
from __future__ import annotations
import json, random, statistics
from pathlib import Path

E1 = Path(__file__).resolve().parents[1]


def boot_ci(xs, n=10000, seed=20261228):
    rnd = random.Random(seed)
    meds = sorted(statistics.median(rnd.choices(xs, k=len(xs))) for _ in range(n))
    return meds[int(0.025 * n)], meds[int(0.975 * n) - 1]


def main():
    runs = [json.loads(x) for x in (E1 / "results" / "runs.jsonl").read_text().splitlines() if x.strip()]
    ok = {(r["task"], r["arm"]): r for r in runs if r.get("exit") == 0}
    judge = {}
    jf = E1 / "results" / "judge.jsonl"
    if jf.exists():
        for x in jf.read_text().splitlines():
            j = json.loads(x)
            judge[(j["task"], j["arm"])] = j
    tasks = sorted({t for t, _ in ok})
    out = {"runs_total": len(runs), "runs_ok": len(ok), "per_arm": {}, "per_task": {}}
    for arm in ("english", "terse", "d8"):
        rs = [ok[(t, arm)] for t in tasks if (t, arm) in ok]
        sc = [judge[(t, arm)]["score"] for t in tasks if (t, arm) in judge and judge[(t, arm)]["score"] is not None]
        out["per_arm"][arm] = {"n": len(rs), "median_wall_s": statistics.median([r["wall_s"] for r in rs]) if rs else None,
                               "median_prompt_kb": statistics.median([r["prompt_bytes"] / 1024 for r in rs]) if rs else None,
                               "median_calls": statistics.median([r["calls"] for r in rs]) if rs else None,
                               "encoded": sum(r.get("encoded", 0) for r in rs),
                               "encode_failed": sum(r.get("encode_failed", 0) for r in rs),
                               "mean_quality": statistics.mean(sc) if sc else None}
    for arm in ("terse", "d8"):
        for metric in ("wall_s", "prompt_bytes"):
            pairs = [(t, ok[(t, arm)][metric] / ok[(t, "english")][metric]) for t in tasks
                     if (t, arm) in ok and (t, "english") in ok and ok[(t, "english")][metric]]
            xs = [x for _, x in pairs]
            out["per_arm"][arm][f"{metric}_ratio_vs_english"] = {
                "per_task": dict(pairs), "median": statistics.median(xs) if xs else None,
                "ci95": boot_ci(xs) if len(xs) >= 2 else None, "tasks_lower": sum(1 for x in xs if x < 1)}
    d8_beats_both = sum(1 for t in tasks if all((t, a) in ok for a in ("english", "terse", "d8"))
                        and ok[(t, "d8")]["wall_s"] < min(ok[(t, "english")]["wall_s"], ok[(t, "terse")]["wall_s"]))
    q_loss = []
    nitems = {t["id"]: len(t["rubric"]) for t in json.loads((E1 / "tasks.json").read_text())}
    for t in tasks:
        if (t, "d8") in judge and (t, "english") in judge and None not in (judge[(t, "d8")]["score"], judge[(t, "english")]["score"]):
            q_loss.append((judge[(t, "english")]["score"] - judge[(t, "d8")]["score"]) * nitems[t])
    out["gain_rule"] = {"d8_faster_than_both_tasks": d8_beats_both, "tasks": len(tasks),
                        "mean_quality_loss_items": statistics.mean(q_loss) if q_loss else None,
                        "gain": d8_beats_both >= 5 and (not q_loss or statistics.mean(q_loss) <= 1)}
    (E1 / "results" / "analysis.json").write_text(json.dumps(out, indent=1))
    print(json.dumps(out["per_arm"], indent=1))
    print(json.dumps(out["gain_rule"]))


if __name__ == "__main__":
    main()
