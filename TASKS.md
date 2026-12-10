# TASKS.md — Project State & Continuity Tracker

## Current Focus
- Removed the 5 debug outputs (`subject_1_image`, `subject_2_image`, `toy_image`, `facial_image`, `images_used`) from `RealisticPromptMaster` in `nodes.py` and clearly labeled `negative_prompt (pony only)` and `image_count` / `image_1`–`image_4` `(flux only)`.

## Immediate Next Steps
1. Update the `description` in `Comfy-Org/ComfyUI-Manager` PR #3697 (`custom-node-list.json`) to mention the optional `IMAGE` input overrides instead of `(not image input sockets)`.
2. Restart ComfyUI, update any saved workflows to the renamed `RealisticPrompt*` nodes with the streamlined 7-output Master layout, and test Flux/Pony outputs live.
3. Add a lightweight stdlib unit test script covering `RealisticPromptMaster`, `RealisticPromptSubjectFemale`, and `RealisticPromptSubjectMale`.

## Active Bugs / Blockers
- None currently tracked.

## Recently Completed
- `[2026-12-10]` Removed debug outputs (`subject_1_image`, `subject_2_image`, `toy_image`, `facial_image`, `images_used`) from `RealisticPromptMaster` and labeled `negative_prompt (pony only)` and `image_count`/`image_1`–`image_4` `(flux only)`.
- `[2026-12-10]` `347fd0f` — Added MIT `LICENSE` file in repository root, referenced it in `pyproject.toml`, and updated the Architecture Map in `README.md`.
- `[2026-12-10]` `c391949` — Renamed legacy `CR_Pony_*` classes and ComfyUI node IDs to `RealisticPromptMaster`, `RealisticPromptSubjectFemale`, `RealisticPromptSubjectMale` (and base `RealisticPromptSubject`).
- `[2026-12-10]` `4e20f7b` — Added solo peeing acts (`peeing while squatted`, `standing pee`, `spread legs pee`), strengthened behind-the-scenes Pony tag simplification, and added `user_custom_reference` (+ `_2`) / `custom_reference_target` (+ `_2`) overrides on Master.
- `[2026-12-09]` `ac7cbc0` — Sorted all dropdown option lists logically and reordered `INPUT_TYPES` widgets into clean thematic groups across all 3 nodes in `nodes.py`.
