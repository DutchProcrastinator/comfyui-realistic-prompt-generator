# TASKS.md — Project State & Continuity Tracker

## Current Focus
- Added an MIT `LICENSE` file and wired `license = { file = "LICENSE" }` in `pyproject.toml` to support ComfyUI-Manager PR #3697 and automated license scanners.

## Immediate Next Steps
1. Update the `description` in `Comfy-Org/ComfyUI-Manager` PR #3697 (`custom-node-list.json`) to mention the new optional `IMAGE` input sockets (`user_custom_reference` / `user_custom_reference_2`) instead of `(not image input sockets)`.
2. Restart ComfyUI, swap any old `CR_Pony_*` nodes in saved workflows to `RealisticPrompt*`, and test Flux/Pony outputs + custom reference overrides live.
3. Add a lightweight stdlib unit test script covering `RealisticPromptMaster`, `RealisticPromptSubjectFemale`, and `RealisticPromptSubjectMale`.

## Active Bugs / Blockers
- None currently tracked.

## Recently Completed
- `[2026-12-10]` Added MIT `LICENSE` file in repository root, referenced it in `pyproject.toml`, and updated the Architecture Map in `README.md`.
- `[2026-12-10]` `c391949` — Renamed legacy `CR_Pony_*` classes and ComfyUI node IDs to `RealisticPromptMaster`, `RealisticPromptSubjectFemale`, `RealisticPromptSubjectMale` (and base `RealisticPromptSubject`).
- `[2026-12-10]` `4e20f7b` — Added solo peeing acts (`peeing while squatted`, `standing pee`, `spread legs pee`), strengthened behind-the-scenes Pony tag simplification, and added `user_custom_reference` (+ `_2`) / `custom_reference_target` (+ `_2`) overrides on Master.
- `[2026-12-09]` `ac7cbc0` — Sorted all dropdown option lists logically and reordered `INPUT_TYPES` widgets into clean thematic groups across all 3 nodes in `nodes.py`.
- `[2026-12-09]` `340065c` — Added canonical Danbooru/e621/Pony tag maps (`BREAST_SIZE_PONY`, `BREAST_SHAPE_PONY`, `BODY_TYPE_PONY`, `BUTT_FEATURE_PONY`, `SOLO_NSFW_PONY`, all 114 `SCENARIOS_PONY` entries) and Pony prose compressors across Subject and Master Pony modes.
