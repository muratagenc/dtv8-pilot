"""Study E1 quality judge (pre-registered): a model outside the team scores each consensus against its task's rubric.

Blinding: runs are shuffled with seed 20261228 and shown as "consensus C01..C18" with the arm removed; the judge sees
one consensus at a time. Usage: python3 e1/tools/judge_e1.py JUDGE_BACKEND   (BACKEND as in d8lang tools/encode.py,
e.g. "cmd:claude -p --model opus --tools '' --strict-mcp-config --setting-sources '' --no-session-persistence").
Writes e1/results/judge.jsonl: {"label", "task", "arm", "covered": [0/1...], "score", "raw"}.
"""
from __future__ import annotations
import json, random, re, shlex, subprocess, sys
from pathlib import Path

E1 = Path(__file__).resolve().parents[1]
PROMPT = """You grade a design-review answer against a fixed checklist. For each checklist item, decide whether the
answer clearly makes that point (same meaning; wording may differ). Do not reward points that are not on the list.
Reply with ONE line of JSON only, no code fence: {{"covered": [1 or 0 for each item, in order]}}

=== TASK
{ask}
=== CHECKLIST
{items}
=== ANSWER ({label})
{answer}
"""


def call(backend: str, prompt: str) -> str:
    kind, _, spec = backend.partition(":")
    if kind != "cmd":
        raise SystemExit("use a cmd: backend")
    return subprocess.run(shlex.split(spec), input=prompt, capture_output=True, text=True, timeout=900).stdout


def main(backend: str) -> None:
    tasks = {t["id"]: t for t in json.loads((E1 / "tasks.json").read_text())}
    runs = [json.loads(x) for x in (E1 / "results" / "runs.jsonl").read_text().splitlines() if x.strip()]
    runs = [r for r in runs if r.get("exit") == 0 and r.get("consensus")]
    random.Random(20261228).shuffle(runs)
    out = E1 / "results" / "judge.jsonl"
    done = {json.loads(x)["key"] for x in out.read_text().splitlines()} if out.exists() else set()
    for i, r in enumerate(runs, 1):
        key = f"{r['task']}:{r['arm']}:{r['time']}"
        if key in done:
            continue
        t = tasks[r["task"]]
        label = f"consensus C{i:02d}"
        items = "\n".join(f"{k + 1}. {x}" for k, x in enumerate(t["rubric"]))
        raw = call(backend, PROMPT.format(ask=t["ask"], items=items, label=label, answer=r["consensus"]))
        covered = None
        for cand in [raw.strip(), *re.findall(r"\{.*\}", raw, re.S)]:
            try:
                v = json.loads(cand)
            except ValueError:
                continue
            if isinstance(v, dict) and isinstance(v.get("covered"), list) and len(v["covered"]) == len(t["rubric"]):
                covered = [1 if x in (1, True, "1") else 0 for x in v["covered"]]
                break
        row = {"key": key, "label": label, "task": r["task"], "arm": r["arm"], "covered": covered,
               "score": (sum(covered) / len(covered)) if covered else None, "raw": raw[-400:]}
        with open(out, "a") as f:
            f.write(json.dumps(row) + "\n")
        print(label, r["task"], "score", row["score"], flush=True)


if __name__ == "__main__":
    main(sys.argv[1])
