"""Arms S1 (Claude Sonnet) and S2 (Grok 4.7): one call, no tools, same task text. Claude goes through claude_cli."""
import gzip, json, re, subprocess, sys, time
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(Path.home() / "swhouse/libs/claude_cli"))
import tempfile
EMPTY = Path(tempfile.mkdtemp(prefix="pilot-empty-"))   # empty cwd: the model sees no project files
ASK = ("Implement this Python function so that it does exactly what its docstring says. Keep the signature and the "
       "name; standard library only. Reply with only the complete code (imports + function) in one ```python block.\n\n")


def call(arm, prompt):
    if arm == "S1":
        import claude_cli as cc
        cmd = ["claude", "-p", "--model", "sonnet", "--tools", "", "--strict-mcp-config", "--setting-sources", "",
               "--no-session-persistence", "--output-format", "json"]
        r = cc.run_command(cmd, input=prompt, cwd=EMPTY, timeout=900, seat="dtv8-pilot")
        d = json.loads(r.stdout)
        u = d.get("usage") or {}
        return d.get("result", ""), {k: u.get(k) for k in ("input_tokens", "cache_creation_input_tokens",
                                                            "cache_read_input_tokens", "output_tokens")}
    r = subprocess.run(["grok", "--model", "grok-4.7", "--no-memory", "--no-subagents", "--output-format", "plain",
                        "--max-turns", "6", "--tools", "", "-p", prompt], capture_output=True, text=True,
                       timeout=900, cwd=EMPTY)
    return r.stdout, {"chars_in": len(prompt), "chars_out": len(r.stdout)}


def run(arm, tid):
    rows = {json.loads(l)["task_id"]: json.loads(l) for l in gzip.open(HERE / "data/HumanEval.jsonl.gz", "rt")}
    t0 = time.time()
    try:
        text, usage = call(arm, ASK + rows[tid]["prompt"])
        err = None
    except Exception as e:  # noqa: BLE001
        text, usage, err = "", {}, str(e)[:300]
    m = re.findall(r"```(?:python)?\n(.*?)```", text, re.S)
    code = max(m, key=len) if m else text
    return {"arm": arm, "task": tid, "secs": round(time.time() - t0, 1), "calls": 1, "usage": usage, "err": err,
            "code": code}


if __name__ == "__main__":
    arm = sys.argv[1]
    for tid in json.load(open(HERE / "results/tasks.json")):
        out = run(arm, tid)
        with open(HERE / f"results/{arm}.jsonl", "a") as f:
            f.write(json.dumps(out) + "\n")
        print(arm, tid, out["secs"], out["err"], flush=True)
