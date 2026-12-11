# TASKS.md — Project State & Continuity Tracker

## Current Focus
- Added cleaned default Flux and Pony example workflows (`examples/flux_workflow.json`, `examples/pony_workflow.json`) with automated workflow-sync validation in `tests/test_nodes.py`.

## Immediate Next Steps
1. Investigate why status orbs in `web/realistic_prompt_indicators.js` do not render in the ComfyUI UI.

## Active Bugs / Blockers
- Status orbs in `web/realistic_prompt_indicators.js` do not render in ComfyUI UI; deferred for later investigation.

## Recently Completed
- `[2026-12-11]` Added `examples/pony_workflow.json` (cleaned, default settings with `prompt_style="pony"`) and asserted its presence in `tests/test_nodes.py`.
- `[2026-12-11]` Added `examples/flux_workflow.json` (cleaned, default settings) and `TestExampleWorkflows` sync validation in `tests/test_nodes.py`.
- `[2026-12-11]` Added stdlib unit test suite (`tests/test_nodes.py`) covering all 4 nodes (`python3 -m unittest discover -s tests -v`).
- `[2026-12-11]` Updated `Comfy-Org/ComfyUI-Manager` PR #3697 (`custom-node-list.json`) description to mention `Realistic Reference Encode` and optional `IMAGE` overrides.
- `[2026-12-11]` Verified live in ComfyUI: Flux/Pony outputs, 5-slot reference scaling, and VRAM (~20 GB with 4 references).
