# TASKS.md — Project State & Continuity Tracker

## Current Focus
- Updated Pony prompt tags in `nodes.py` (and example in `README.md`): moved low scores (`score_6_up`, `score_5_up`, `score_4_up`) out of positive into negative, kept `score_9, score_8_up, score_7_up` in positive, and added `rating_lewd, rating_explicit` to positive (omitted only when `scene_intensity == "sfw"`).

## Immediate Next Steps
1. Test the updated Pony tags and Flux scenarios/facial-reference guards live in ComfyUI.
2. Add a lightweight stdlib unit test script covering `CR_Pony_Master`, `CR_Pony_Subject_Female`, and `CR_Pony_Subject_Male` (Flux/Pony prompt hygiene, Pony score/rating placement, toy trigger deduplication, facial-reference guards, and seed determinism).

## Active Bugs / Blockers
- None currently tracked.

## Recently Completed
- `[2026-12-09]` Fixed Pony score and rating tags in `nodes.py` and `README.md` (moved `score_6_up`/`score_5_up`/`score_4_up` to negative, added `rating_lewd, rating_explicit` to positive).
- `[2026-12-09]` `fcc7899` — Rewrote all 8 `SCENARIOS_*` lists for Flux clarity, wired per-toy `_TOY_PART_HINTS`, deduplicated composite toy triggers, protected clothed scenarios from auto-`bottomless`, suppressed clashing random locations, improved subject prefix trimming, and fixed `"shot on shot on film"`.
- `[2026-12-09]` `9c08bc0` — Added explicit cum-only reference guard across all Flux `facial_reference` modes in `nodes.py` to prevent copying hair, face, facial expression, clothes, or body from the reference image.
- `[2026-12-09]` `b4b9ea6` — Initialized agent continuity documentation (`AGENTS.md`, `TASKS.md`, `DECISIONS.md`) and added Architecture Map & verification commands to `README.md`.
- `[2026-12-09]` `333cec1` — Linked ReferenceFinder in `README.md` reference-image setup docs.
