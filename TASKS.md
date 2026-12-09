# TASKS.md — Project State & Continuity Tracker

## Current Focus
- Added full Danbooru/e621/Pony tag translation and prose compression in `nodes.py` so Pony mode outputs compact, native tags (`BREAST_SIZE_PONY` up through `gigantic breasts` / `hyper breasts`, `BREAST_SHAPE_PONY`, `BODY_TYPE_PONY`, `BUTT_FEATURE_PONY`, `SOLO_NSFW_PONY`, all 114 `SCENARIOS_PONY` mappings, plus `_pony_location_tags`, `_pony_pose_tags`, `_pony_clothing_tags`, and upgraded `_flux_subject_to_pony_tags`) while preserving rich prose for Flux mode.

## Immediate Next Steps
1. Test the updated Pony tag outputs (extreme breast sizes, long locations/poses/clothing, and all scenario categories) and Flux outputs live in ComfyUI.
2. Add a lightweight stdlib unit test script covering `CR_Pony_Master`, `CR_Pony_Subject_Female`, and `CR_Pony_Subject_Male` (Pony tag coverage & compression, Flux scenario hygiene, toy trigger deduplication, facial-reference guards, and seed determinism).

## Active Bugs / Blockers
- None currently tracked.

## Recently Completed
- `[2026-12-09]` Added canonical Danbooru/e621/Pony tag maps (`BREAST_SIZE_PONY`, `BREAST_SHAPE_PONY`, `BODY_TYPE_PONY`, `BUTT_FEATURE_PONY`, `SOLO_NSFW_PONY`, all 114 `SCENARIOS_PONY` entries) and Pony prose compressors (`_pony_location_tags`, `_pony_pose_tags`, `_pony_clothing_tags`, `_pony_dedupe_tags`) across Subject and Master Pony modes.
- `[2026-12-09]` `cfbde41` — Fixed Pony score and rating tags in `nodes.py` and `README.md` (moved `score_6_up`/`score_5_up`/`score_4_up` to negative, added `rating_lewd, rating_explicit` to positive).
- `[2026-12-09]` `fcc7899` — Rewrote all 8 `SCENARIOS_*` lists for Flux clarity, wired per-toy `_TOY_PART_HINTS`, deduplicated composite toy triggers, protected clothed scenarios from auto-`bottomless`, suppressed clashing random locations, improved subject prefix trimming, and fixed `"shot on shot on film"`.
- `[2026-12-09]` `9c08bc0` — Added explicit cum-only reference guard across all Flux `facial_reference` modes in `nodes.py` to prevent copying hair, face, facial expression, clothes, or body from the reference image.
- `[2026-12-09]` `b4b9ea6` — Initialized agent continuity documentation (`AGENTS.md`, `TASKS.md`, `DECISIONS.md`) and added Architecture Map & verification commands to `README.md`.
