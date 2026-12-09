# TASKS.md — Project State & Continuity Tracker

## Current Focus
- Hardened Flux facial-reference prompts (`facial`, `cum in mouth`, `cum on tongue`, `bukkake`, and `Random`) in `nodes.py` so Flux treats the facial reference image strictly as a cum reference without copying the reference person's hair, face, facial expression, clothes, or body.

## Immediate Next Steps
1. Test the updated facial-reference prompt output live in ComfyUI with Flux across `facial`, `cum in mouth`, `cum on tongue`, and `bukkake` (both with and without subject reference images).
2. Add lightweight stdlib unit tests covering `CR_Pony_Master`, `CR_Pony_Subject_Female`, and `CR_Pony_Subject_Male` (Flux/Pony output hygiene, facial-reference guards, and seed determinism).

## Active Bugs / Blockers
- None currently tracked.

## Recently Completed
- `[2026-12-09]` Added explicit cum-only reference guard across all Flux `facial_reference` modes in `nodes.py` to prevent copying hair, face, facial expression, clothes, or body from the reference image.
- `[2026-12-09]` `b4b9ea6` — Initialized agent continuity documentation (`AGENTS.md`, `TASKS.md`, `DECISIONS.md`) and added Architecture Map & verification commands to `README.md`.
- `[2026-12-09]` `333cec1` — Linked ReferenceFinder in `README.md` reference-image setup docs.
- `[2026-12-09]` `beba76f` — Added empty reference image subdirectories with `.gitkeep` placeholders and updated `.gitignore` to keep local images untracked.
- `[2026-12-09]` `ab21887` — Documented how to add local reference images in `README.md`.
