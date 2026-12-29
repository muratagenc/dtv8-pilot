# dtv8 pilot: a multi-model debate team vs single models on HumanEval

Data, harness and paper for the pilot study of **dtv8**, a multi-model debate-and-build team (MIT).
Protocol: [PREREGISTRATION.md](PREREGISTRATION.md). Paper: `paper/paper.pdf` (when built).

- `data/HumanEval.jsonl.gz`: OpenAI HumanEval (MIT, Chen et al. 2021), sha256 b796127e...79ef.
- `tools/run_single.py`: single-model arms (one call, no tools). `tools/run_team.py`: dtv8 one-shot arm.
- `tools/grade.py`: official hidden `check()` per task. `tools/figures.py`, `tools/build_paper.py`.
- `results/`: raw per-task records (`*.jsonl`) and `graded.json`.
