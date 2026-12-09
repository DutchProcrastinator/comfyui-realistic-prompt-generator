# TASKS.md — Project State & Continuity Tracker

## Current Focus
- Project documentation and agent continuity system initialized (`AGENTS.md`, `README.md`, `TASKS.md`, `DECISIONS.md`); repository is clean and ready for the next feature or maintenance task.

## Immediate Next Steps
1. Identify the next feature, refactor, or bugfix target in `nodes.py` (e.g., modularizing data lists/helpers or expanding prompt options).
2. Add lightweight stdlib unit tests covering `CR_Pony_Master`, `CR_Pony_Subject_Female`, and `CR_Pony_Subject_Male` (Flux and Pony output hygiene + seed determinism).

## Active Bugs / Blockers
- None currently tracked.

## Recently Completed
- `[2026-12-09]` Initialized agent continuity documentation (`AGENTS.md`, `TASKS.md`, `DECISIONS.md`) and added Architecture Map & verification commands to `README.md`.
- `[2026-12-09]` `333cec1` — Linked ReferenceFinder in `README.md` reference-image setup docs.
- `[2026-12-09]` `beba76f` — Added empty reference image subdirectories with `.gitkeep` placeholders and updated `.gitignore` to keep local images untracked.
- `[2026-12-09]` `ab21887` — Documented how to add local reference images in `README.md`.
- `[2026-12-09]` `24aa10b` — Initial commit with ComfyUI custom nodes (`__init__.py`, `nodes.py`), `pyproject.toml`, and `README.md`.
