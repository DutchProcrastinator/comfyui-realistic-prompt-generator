# TASKS.md — Project State & Continuity Tracker

## Current Focus
- Renamed all internal node classes and ComfyUI node IDs from legacy `CR_Pony_*` to `RealisticPromptMaster`, `RealisticPromptSubjectFemale`, `RealisticPromptSubjectMale` (and internal base `RealisticPromptSubject`) across `nodes.py` and continuity/project docs.

## Immediate Next Steps
1. Restart ComfyUI, replace any legacy `CR_Pony_*` nodes in saved workflows with `RealisticPromptMaster` / `RealisticPromptSubjectFemale` / `RealisticPromptSubjectMale`, and test Flux/Pony outputs + custom reference overrides live.
2. Add a lightweight stdlib unit test script covering `RealisticPromptMaster`, `RealisticPromptSubjectFemale`, and `RealisticPromptSubjectMale` (dropdown defaults/uniqueness, Pony tag simplification, custom reference directory bypass, toy trigger deduplication, facial-reference guards, and seed determinism).

## Active Bugs / Blockers
- None currently tracked.

## Recently Completed
- `[2026-12-10]` Renamed legacy `CR_Pony_*` classes and ComfyUI node IDs to `RealisticPromptMaster`, `RealisticPromptSubjectFemale`, `RealisticPromptSubjectMale` (and base `RealisticPromptSubject`) across `nodes.py`, `README.md`, `AGENTS.md`, `TASKS.md`, and `DECISIONS.md`.
- `[2026-12-10]` `4e20f7b` — Added solo peeing acts (`peeing while squatted`, `standing pee`, `spread legs pee`), strengthened behind-the-scenes Pony tag simplification, and added `user_custom_reference` (+ `_2`) / `custom_reference_target` (+ `_2`) overrides on Master.
- `[2026-12-09]` `ac7cbc0` — Sorted all dropdown option lists logically and reordered `INPUT_TYPES` widgets into clean thematic groups across all 3 nodes in `nodes.py`.
- `[2026-12-09]` `340065c` — Added canonical Danbooru/e621/Pony tag maps (`BREAST_SIZE_PONY`, `BREAST_SHAPE_PONY`, `BODY_TYPE_PONY`, `BUTT_FEATURE_PONY`, `SOLO_NSFW_PONY`, all `SCENARIOS_PONY` entries) and Pony prose compressors across Subject and Master Pony modes.
- `[2026-12-09]` `cfbde41` — Fixed Pony score and rating tags in `nodes.py` and `README.md` (moved `score_6_up`/`score_5_up`/`score_4_up` to negative, added `rating_lewd, rating_explicit` to positive).
