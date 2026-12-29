"""Per team run: did members refer to the benchmark file, run the official check(), or fetch the dataset? (their own messages)"""
import json, re
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
FILE = re.compile(r"HumanEval\.jsonl|canonical_solution|human-eval|openai/human", re.I)
CHECK = re.compile(r"check\(", re.I)
WEB = re.compile(r"github\.com/openai|raw\.githubusercontent|download", re.I)


def classify(fname="team.jsonl"):
    out = {}
    for l in open(HERE / "results" / fname):
        r = json.loads(l)
        t = " ".join(e["text"] for e in r["dtv8"].get("entries", []) if e["speaker"] not in ("system", "Lead"))
        out[r["task"]] = {"file": bool(FILE.search(t)), "check": bool(CHECK.search(t)), "web": bool(WEB.search(t))}
    return out


if __name__ == "__main__":
    for fn, outn in (("team.jsonl", "exposure.json"), ("team_closed.jsonl", "exposure_closed.json")):
        c = classify(fn)
        json.dump(c, open(HERE / "results" / outn, "w"), indent=1)
        print(fn, {k: sum(v[k] for v in c.values()) for k in ("file", "check", "web")})
