# TASKS.md — Project State & Continuity Tracker

## Current Focus
- Unit test suite (`tests/test_nodes.py`) and ComfyUI-Manager PR #3697 description updated; live ComfyUI workflow verified (Flux/Pony outputs, 5-slot reference scaling, and ~20 GB VRAM with 4 references).

## Immediate Next Steps
1. Investigate why status orbs in `web/realistic_prompt_indicators.js` do not render in the ComfyUI UI.

## Active Bugs / Blockers
- Status orbs in `web/realistic_prompt_indicators.js` do not render in ComfyUI UI; deferred for later investigation.

## Recently Completed
- `[2026-12-11]` Added stdlib unit test suite (`tests/test_nodes.py`) covering all 4 nodes (`python3 -m unittest discover -s tests -v`).
- `[2026-12-11]` Updated `Comfy-Org/ComfyUI-Manager` PR #3697 (`custom-node-list.json`) description to mention `Realistic Reference Encode` and optional `IMAGE` overrides.
- `[2026-12-11]` Verified live in ComfyUI: Flux/Pony outputs, 5-slot reference scaling, and VRAM (~20 GB with 4 references).
- `[2026-12-10]` Added `image_5 (flux only)` output and `user_custom_reference_3`–`_5` (+ targets) on Master; orbs cover slot 5.
- `[2026-12-10]` Added built-in reference scaling + automatic per-image budget to `RealisticPromptReferenceEncode`, made `prompt`/`max_images_allowed` `forceInput` sockets, renamed Master output to `images_used (flux only)`.
