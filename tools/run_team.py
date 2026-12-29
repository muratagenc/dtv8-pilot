"""Arm T: one dtv8 one-shot run per task (1 debate round, consensus, build). Hidden tests never enter the folder."""
import gzip, json, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
DTV8 = Path.home() / "swhouse/projects/dtv8/dtv8.py"
OFF = "qwen,haiku,fable,gemini-hydrogen,gemini-carbon"
BRIEF = ("Implement the function in solution.py so that it does exactly what its docstring says. Keep the signature and "
         "the function name. Edit only solution.py; standard library only. No tests are provided: reason about the "
         "examples and edge cases carefully.")


def run(tid, work):
    rows = {json.loads(l)["task_id"]: json.loads(l) for l in gzip.open(HERE / "data/HumanEval.jsonl.gz", "rt")}
    r = rows[tid]
    proj = Path(work) / tid.replace("/", "_")
    proj.mkdir(parents=True, exist_ok=True)
    (proj / "solution.py").write_text(r["prompt"] + "    pass\n")
    t0 = time.time()
    p = subprocess.run([sys.executable, str(DTV8), str(proj), "--ask", BRIEF, "--rounds", "1", "--consensus", "--build",
                        "--off", OFF, "--json"], capture_output=True, text=True, timeout=3600)
    secs = time.time() - t0
    try:
        res = json.loads(p.stdout)
    except Exception:  # noqa: BLE001
        res = {"raw_tail": p.stdout[-800:], "stderr_tail": p.stderr[-800:]}
    code = (proj / "solution.py").read_text()
    return {"arm": "T", "task": tid, "secs": round(secs, 1), "rc": p.returncode, "dtv8": res, "code": code}


if __name__ == "__main__":
    out = run(sys.argv[1], sys.argv[2])
    with open(HERE / "results/team.jsonl", "a") as f:
        f.write(json.dumps(out) + "\n")
    print(out["task"], out["secs"], out["rc"])
