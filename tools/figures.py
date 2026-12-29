"""Dependency-free SVG figures from results/graded.json."""
import json, statistics
from pathlib import Path
HERE = Path(__file__).resolve().parents[1]
ARMS = [("S1", "Single Sonnet"), ("S2", "Single Grok 4.7"), ("T", "Team, open tools"), ("TC", "Team, closed book")]
COL = {"S1": "#4C78A8", "S2": "#F58518", "T": "#B0B0B0", "TC": "#54A24B"}


def bar_svg(title, ylabel, vals, fmt, ymax=None, log=False):
    import math
    W, H, L, B, T = 640, 320, 70, 50, 40
    ymax = ymax or max(v for _, v in vals) * 1.15 or 1
    f = (lambda v: math.log10(max(v, 1)) / math.log10(ymax)) if log else (lambda v: v / ymax)
    bw = (W - L - 30) / len(vals)
    out = [f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" font-family="Helvetica,Arial" font-size="12">',
           f'<text x="{W/2}" y="20" text-anchor="middle" font-size="14" font-weight="bold">{title}</text>',
           f'<text x="16" y="{T+(H-T-B)/2}" transform="rotate(-90 16 {T+(H-T-B)/2})" text-anchor="middle">{ylabel}</text>',
           f'<line x1="{L}" y1="{H-B}" x2="{W-20}" y2="{H-B}" stroke="#333"/>', f'<line x1="{L}" y1="{T}" x2="{L}" y2="{H-B}" stroke="#333"/>']
    for i, (arm, v) in enumerate(vals):
        h = f(v) * (H - T - B); x = L + 10 + i * bw
        out.append(f'<rect x="{x:.1f}" y="{H-B-h:.1f}" width="{bw-20:.1f}" height="{h:.1f}" fill="{COL[arm]}"/>')
        out.append(f'<text x="{x+(bw-20)/2:.1f}" y="{H-B-h-5:.1f}" text-anchor="middle">{fmt(v)}</text>')
        out.append(f'<text x="{x+(bw-20)/2:.1f}" y="{H-B+18}" text-anchor="middle">{dict(ARMS)[arm]}</text>')
    out.append("</svg>")
    return "\n".join(out)


def main():
    g = json.load(open(HERE / "results/graded.json"))
    by = {a: [x for x in g if x["arm"] == a] for a, _ in ARMS}
    by = {a: xs for a, xs in by.items() if xs}
    d = HERE / "paper/figures"
    d.mkdir(parents=True, exist_ok=True)
    (d / "fig1-pass.svg").write_text(bar_svg("Tasks solved, hidden tests (n=10; open-tools team left out)", "tasks passed",
        [(a, sum(x["pass"] for x in xs)) for a, xs in by.items() if a != "T"], lambda v: f"{v}/10", ymax=10))
    (d / "fig2-time.svg").write_text(bar_svg("Median wall time per task (log scale)", "seconds",
        [(a, statistics.median(x["secs"] for x in xs)) for a, xs in by.items()], lambda v: f"{v:.0f} s",
        ymax=max(statistics.median(x["secs"] for x in xs) for xs in by.values()) * 2, log=True))
    calls = [(a, statistics.median((x.get("calls") or 1) for x in xs)) for a, xs in by.items()]
    (d / "fig3-calls.svg").write_text(bar_svg("Median model calls per task", "calls", calls, lambda v: f"{v:g}"))
    print("figures written")


if __name__ == "__main__":
    main()
