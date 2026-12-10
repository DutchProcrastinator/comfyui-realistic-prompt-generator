# TASKS.md — Project State & Continuity Tracker

## Current Focus
- Added solo peeing acts (`peeing while squatted`, `standing pee`, `spread legs pee`), strengthened behind-the-scenes Pony tag simplification across all complex poses/clothing/mood controls, and added `user_custom_reference` (+ `_2`) / `custom_reference_target` (+ `_2`) image overrides on `CR_Pony_Master` in `nodes.py`.

## Immediate Next Steps
1. Restart ComfyUI and test `user_custom_reference` + `custom_reference_target` wired from a `Load Image` node, plus the new solo peeing acts and simplified Pony outputs.
2. Add a lightweight stdlib unit test script covering `CR_Pony_Master`, `CR_Pony_Subject_Female`, and `CR_Pony_Subject_Male` (dropdown defaults/uniqueness, Pony tag simplification, custom reference directory bypass, toy trigger deduplication, facial-reference guards, and seed determinism).

## Active Bugs / Blockers
- None currently tracked.

## Recently Completed
- `[2026-12-10]` Added solo peeing acts (`peeing while squatted`, `standing pee`, `spread legs pee`), strengthened behind-the-scenes Pony tag simplification (`_PONY_CLOTHING_PATTERNS`, expanded `_PONY_POSE_PATTERNS`, and Subject mood/state/viewer/tease Pony maps), and added `user_custom_reference` (+ `_2`) / `custom_reference_target` (+ `_2`) overrides on `CR_Pony_Master`.
- `[2026-12-09]` `ac7cbc0` — Sorted all dropdown option lists logically and reordered `INPUT_TYPES` widgets into clean thematic groups across `CR_Pony_Master`, `CR_Pony_Subject_Female`, and `CR_Pony_Subject_Male` in `nodes.py`.
- `[2026-12-09]` `340065c` — Added canonical Danbooru/e621/Pony tag maps (`BREAST_SIZE_PONY`, `BREAST_SHAPE_PONY`, `BODY_TYPE_PONY`, `BUTT_FEATURE_PONY`, `SOLO_NSFW_PONY`, all 114 `SCENARIOS_PONY` entries) and Pony prose compressors across Subject and Master Pony modes.
- `[2026-12-09]` `cfbde41` — Fixed Pony score and rating tags in `nodes.py` and `README.md` (moved `score_6_up`/`score_5_up`/`score_4_up` to negative, added `rating_lewd, rating_explicit` to positive).
- `[2026-12-09]` `fcc7899` — Rewrote all 8 `SCENARIOS_*` lists for Flux clarity, wired per-toy `_TOY_PART_HINTS`, deduplicated composite toy triggers, protected clothed scenarios from auto-`bottomless`, suppressed clashing random locations, improved subject prefix trimming, and fixed `"shot on shot on film"`.
