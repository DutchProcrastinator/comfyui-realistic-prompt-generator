# TASKS.md — Project State & Continuity Tracker

## Current Focus
- Bundled `RealisticPromptReferenceEncode` (`Realistic Reference Encode`) directly in `nodes.py` and added the ComfyUI frontend extension (`web/realistic_prompt_indicators.js`, exported via `WEB_DIRECTORY = "./web"`) to draw live green/red status orbs on active/inactive slots on both `RealisticPromptMaster` and `RealisticPromptReferenceEncode`.

## Immediate Next Steps
1. Restart ComfyUI, wire `RealisticPromptMaster` → `RealisticPromptReferenceEncode` (`positive_prompt` → `prompt`, `image_count (flux only)` → `max_images_allowed`, `image_1`–`image_4 (flux only)` → `image_1`–`image_4`), and verify green/red orbs and multi-image conditioning live.
2. Update the `description` in `Comfy-Org/ComfyUI-Manager` PR #3697 (`custom-node-list.json`) to reflect the optional `IMAGE` input overrides and bundled multi-reference encoder.
3. Add a lightweight stdlib unit test script covering all 4 nodes (`RealisticPromptMaster`, `RealisticPromptSubjectFemale`, `RealisticPromptSubjectMale`, `RealisticPromptReferenceEncode`).

## Active Bugs / Blockers
- None currently tracked.

## Recently Completed
- `[2026-12-10]` Added `RealisticPromptReferenceEncode` node (`nodes.py`), `WEB_DIRECTORY = "./web"` (`__init__.py`), and `web/realistic_prompt_indicators.js` drawing live green/red status orbs on active/inactive slots during generation.
- `[2026-12-10]` `659e113` — Removed debug outputs (`subject_1_image`, `subject_2_image`, `toy_image`, `facial_image`, `images_used`) from `RealisticPromptMaster` and labeled `negative_prompt (pony only)` and `image_count`/`image_1`–`image_4` `(flux only)`.
- `[2026-12-10]` `347fd0f` — Added MIT `LICENSE` file in repository root, referenced it in `pyproject.toml`, and updated the Architecture Map in `README.md`.
- `[2026-12-10]` `c391949` — Renamed legacy `CR_Pony_*` classes and ComfyUI node IDs to `RealisticPromptMaster`, `RealisticPromptSubjectFemale`, `RealisticPromptSubjectMale` (and base `RealisticPromptSubject`).
- `[2026-12-10]` `4e20f7b` — Added solo peeing acts (`peeing while squatted`, `standing pee`, `spread legs pee`), strengthened behind-the-scenes Pony tag simplification, and added `user_custom_reference` (+ `_2`) / `custom_reference_target` (+ `_2`) overrides on Master.
