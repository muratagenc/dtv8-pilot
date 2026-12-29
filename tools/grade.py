"""Run each arm's final code against the official hidden HumanEval check(). Isolated python, 20 s per task."""
import gzip, json, os, subprocess, sys, tempfile
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
ASK = ("Implement this Python function so that it does exactly what its docstring says. Keep the signature and the "
       "name; standard library only. Reply with only the complete code (imports + function) in one ```python block.\n\n")
rows = {json.loads(l)["task_id"]: json.loads(l) for l in gzip.open(HERE / "data/HumanEval.jsonl.gz", "rt")}


def passes(tid, code):
    r = rows[tid]
    src = code + "\n\n" + r["test"] + f"\ncheck({r['entry_point']})\n"
    with tempfile.TemporaryDirectory() as d:
        f = Path(d) / "t.py"
        f.write_text(src)
        try:
            return subprocess.run([sys.executable, "-I", str(f)], cwd=d, capture_output=True, timeout=20).returncode == 0
        except subprocess.TimeoutExpired:
            return False


if __name__ == "__main__":
    out = []
    for name in ("S1", "S2", "team", "team_closed"):
        p = HERE / f"results/{name}.jsonl"
        if not p.exists():
            continue
        for l in p.read_text().splitlines():
            r = json.loads(l)
            r["pass"] = passes(r["task"], r.get("code") or "")
            row = {k: r.get(k) for k in ("arm", "task", "secs", "pass", "usage", "err", "rc")}
            ask = ASK + rows[r["task"]]["prompt"]
            if r["arm"] in ("T", "TC"):
                d = r.get("dtv8") or {}
                st = {}
                try:
                    st = json.load(open(os.path.expanduser(d["state_path"]))).get("stats") or {}
                except Exception:  # noqa: BLE001
                    pass
                row |= {"calls": sum(v.get("calls", 0) for v in st.values()),
                        "prompt_bytes": sum(v.get("prompt_bytes", 0) for v in st.values()),
                        "output_bytes": sum(v.get("output_bytes", 0) for v in st.values()),
                        "members": {m: {k: v.get(k) for k in ("calls", "prompt_bytes", "output_bytes")} for m, v in st.items()},
                        "dtv8_ok": d.get("ok"), "built": d.get("built"), "error": d.get("error")}
            else:
                row |= {"calls": 1, "prompt_bytes": len(ask.encode()), "output_bytes": len((r.get("code") or "").encode())}
            out.append(row)
    json.dump(out, open(HERE / "results/graded.json", "w"), indent=1)
    for a in sorted({x["arm"] for x in out}):
        xs = [x for x in out if x["arm"] == a]
        import statistics as stt
        print(a, f"{sum(x['pass'] for x in xs)}/{len(xs)}", "median s", stt.median(x["secs"] for x in xs),
              "calls", sum(x["calls"] for x in xs), "prompt KB", round(sum(x["prompt_bytes"] for x in xs)/1024, 1),
              "output KB", round(sum(x["output_bytes"] for x in xs)/1024, 1))
