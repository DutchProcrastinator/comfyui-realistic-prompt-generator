# TASKS.md — Project State & Continuity Tracker

## Current Focus
- Rewrote all 8 `SCENARIOS_*` lists and Flux assembly helpers in `nodes.py` for plain photographic English, visible-only toy geometry, per-toy orientation hints, deduplicated composite toy triggers, clothed-scenario bottom-access protection, and random location conflict suppression.

## Immediate Next Steps
1. Test the updated scenarios (`scenario_solo`, `scenario_solo_toys`, `scenario_lesbian_toys`, etc.) and facial-reference guards live in ComfyUI with Flux.
2. Add a lightweight stdlib unit test script covering `CR_Pony_Master`, `CR_Pony_Subject_Female`, and `CR_Pony_Subject_Male` (scenario clarity audit, toy trigger deduplication, facial-reference guards, and seed determinism).

## Active Bugs / Blockers
- None currently tracked.

## Recently Completed
- `[2026-12-09]` Rewrote all 8 `SCENARIOS_*` lists for Flux clarity, wired per-toy `_TOY_PART_HINTS`, deduplicated composite toy triggers, protected clothed scenarios from auto-`bottomless`, suppressed clashing random locations, improved subject prefix trimming, and fixed `"shot on shot on film"`.
- `[2026-12-09]` `9c08bc0` — Added explicit cum-only reference guard across all Flux `facial_reference` modes in `nodes.py` to prevent copying hair, face, facial expression, clothes, or body from the reference image.
- `[2026-12-09]` `b4b9ea6` — Initialized agent continuity documentation (`AGENTS.md`, `TASKS.md`, `DECISIONS.md`) and added Architecture Map & verification commands to `README.md`.
- `[2026-12-09]` `333cec1` — Linked ReferenceFinder in `README.md` reference-image setup docs.
- `[2026-12-09]` `beba76f` — Added empty reference image subdirectories with `.gitkeep` placeholders and updated `.gitignore` to keep local images untracked.
