# TASKS.md — Project State & Continuity Tracker

## Current Focus
- Sorted all dropdown option lists logically (consistent `None`/`Random` headers, natural progressions for scales, A–Z for catalogs, short-tags-first A–Z for acts/positions) and reorganized `INPUT_TYPES` widget order across `CR_Pony_Master`, `CR_Pony_Subject_Female`, and `CR_Pony_Subject_Male` in `nodes.py`.

## Immediate Next Steps
1. Restart ComfyUI and refresh/re-add the nodes in any existing saved workflows so the reordered widget positions align cleanly, then test both Flux and Pony outputs live.
2. Add a lightweight stdlib unit test script covering `CR_Pony_Master`, `CR_Pony_Subject_Female`, and `CR_Pony_Subject_Male` (dropdown defaults/uniqueness, Pony tag coverage & compression, Flux scenario hygiene, toy trigger deduplication, facial-reference guards, and seed determinism).

## Active Bugs / Blockers
- None currently tracked.

## Recently Completed
- `[2026-12-09]` Sorted all dropdown option lists logically and reordered `INPUT_TYPES` widgets into clean thematic groups across `CR_Pony_Master`, `CR_Pony_Subject_Female`, and `CR_Pony_Subject_Male` in `nodes.py`.
- `[2026-12-09]` `340065c` — Added canonical Danbooru/e621/Pony tag maps (`BREAST_SIZE_PONY`, `BREAST_SHAPE_PONY`, `BODY_TYPE_PONY`, `BUTT_FEATURE_PONY`, `SOLO_NSFW_PONY`, all 114 `SCENARIOS_PONY` entries) and Pony prose compressors across Subject and Master Pony modes.
- `[2026-12-09]` `cfbde41` — Fixed Pony score and rating tags in `nodes.py` and `README.md` (moved `score_6_up`/`score_5_up`/`score_4_up` to negative, added `rating_lewd, rating_explicit` to positive).
- `[2026-12-09]` `fcc7899` — Rewrote all 8 `SCENARIOS_*` lists for Flux clarity, wired per-toy `_TOY_PART_HINTS`, deduplicated composite toy triggers, protected clothed scenarios from auto-`bottomless`, suppressed clashing random locations, improved subject prefix trimming, and fixed `"shot on shot on film"`.
- `[2026-12-09]` `9c08bc0` — Added explicit cum-only reference guard across all Flux `facial_reference` modes in `nodes.py` to prevent copying hair, face, facial expression, clothes, or body from the reference image.
