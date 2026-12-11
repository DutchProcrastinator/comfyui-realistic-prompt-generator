# TASKS.md — Project State & Continuity Tracker

## Current Focus
- Added 9 distinct, non-toy lesbian scenarios to `SCENARIOS_LESBIAN` (and `SCENARIOS_PONY`) in `nodes.py`.

## Immediate Next Steps
1. None — ready for next feature or maintenance task.

## Active Bugs / Blockers
- None.

## Recently Completed
- `[2026-12-11]` Added 9 distinct, non-duplicate lesbian scenarios (without toys) to `SCENARIOS_LESBIAN` and `SCENARIOS_PONY` in `nodes.py`.
- `[2026-12-11]` Removed status orbs UI extension (`web/realistic_prompt_indicators.js`, `WEB_DIRECTORY`, `OUTPUT_NODE = True`, and README mention).
- `[2026-12-11]` Added `examples/pony_workflow.json` (cleaned, default settings with `prompt_style="pony"`) and asserted its presence in `tests/test_nodes.py`.
- `[2026-12-11]` Added `examples/flux_workflow.json` (cleaned, default settings) and `TestExampleWorkflows` sync validation in `tests/test_nodes.py`.
- `[2026-12-11]` Added stdlib unit test suite (`tests/test_nodes.py`) covering all 4 nodes (`python3 -m unittest discover -s tests -v`).
