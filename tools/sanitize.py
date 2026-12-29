"""Before publishing: replace this machine's paths in results/*.jsonl and graded.json (home -> ~, work dirs -> <work>)."""
import re
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
HOME = str(Path.home())
for f in list((HERE / "results").glob("*.jsonl")) + [HERE / "results/graded.json"]:
    s = f.read_text()
    s = re.sub(r"/tmp/[A-Za-z0-9._/-]*?/(pilotT|pilotCB|pilot-empty-[A-Za-z0-9_]+)", r"<work>/\1", s)
    s = s.replace(HOME, "~")
    f.write_text(s)
    left = [w for w in ("/tmp/claude", HOME.rsplit("/", 1)[-1]) if w in s]
    print(f.name, "clean" if not left else f"STILL HAS {left}")
