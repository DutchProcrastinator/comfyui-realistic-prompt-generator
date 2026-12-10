# HANDOFF.md

## Completed
- Initialized continuity docs (`AGENTS.md`, `TASKS.md`, `DECISIONS.md`), added MIT `LICENSE`, and updated `pyproject.toml` and `README.md`.
- Renamed legacy `CR_Pony_*` classes/IDs to `RealisticPromptMaster`, `RealisticPromptSubjectFemale`, `RealisticPromptSubjectMale`, and bundled `RealisticPromptReferenceEncode` in `nodes.py`.
- Rewrote Flux `SCENARIOS_*` lists, hardened facial-reference cum-only guards, added solo peeing acts, sorted all dropdowns/widgets, and moved low Pony score tags to negative with `rating_lewd, rating_explicit` in positive + Danbooru/e621 tag compression.
- Added `user_custom_reference`..`_5` overrides, `image_1`–`image_5 (flux only)` outputs, built-in VAE megapixel scaling (`auto_total_megapixels`), and live green/red status orbs (`web/realistic_prompt_indicators.js`, `WEB_DIRECTORY = "./web"` in `__init__.py`).

## Current State
- `python3 -m py_compile __init__.py nodes.py` and `node --check web/realistic_prompt_indicators.js` pass; all node/mapping checks pass with mock ComfyUI objects.
- Not yet tested live inside ComfyUI after the latest `image_5` / `user_custom_reference_3`–`_5` and auto-VAE scaling changes.

## Next Step
- Restart ComfyUI, re-add `Realistic Master Prompt` and `Realistic Reference Encode` in your workflow, and test Flux/Pony outputs, orbs, and 5-slot reference scaling live (`nodes.py`, `web/realistic_prompt_indicators.js`).
- Update the `description` in `Comfy-Org/ComfyUI-Manager` PR #3697 (`custom-node-list.json`) to mention the bundled encoder and optional `IMAGE` input overrides.
