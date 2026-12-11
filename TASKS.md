# TASKS.md — Project State & Continuity Tracker

## Current Focus
- Added `OUTPUT_NODE = True` to `RealisticPromptMaster` and `RealisticPromptReferenceEncode` in `nodes.py` so ComfyUI dispatches `{"ui": ...}` payloads to `onExecuted` in `web/realistic_prompt_indicators.js` (turning grey orbs green/red after execution).

## Immediate Next Steps
1. Restart ComfyUI and run a prompt to confirm the status orbs turn green/red on `RealisticPromptMaster` and `RealisticPromptReferenceEncode`.

## Active Bugs / Blockers
- None.

## Recently Completed
- `[2026-12-11]` Set `OUTPUT_NODE = True` on `RealisticPromptMaster` and `RealisticPromptReferenceEncode` in `nodes.py` so `onExecuted` receives `ui` status payloads.
- `[2026-12-11]` Added `examples/pony_workflow.json` (cleaned, default settings with `prompt_style="pony"`) and asserted its presence in `tests/test_nodes.py`.
- `[2026-12-11]` Added `examples/flux_workflow.json` (cleaned, default settings) and `TestExampleWorkflows` sync validation in `tests/test_nodes.py`.
- `[2026-12-11]` Added stdlib unit test suite (`tests/test_nodes.py`) covering all 4 nodes (`python3 -m unittest discover -s tests -v`).
- `[2026-12-11]` Updated `Comfy-Org/ComfyUI-Manager` PR #3697 (`custom-node-list.json`) description to mention `Realistic Reference Encode` and optional `IMAGE` overrides.
