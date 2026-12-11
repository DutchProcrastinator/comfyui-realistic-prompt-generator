# TASKS.md — Project State & Continuity Tracker

## Current Focus
- Expanded all 8 `SCENARIOS_*` lists (and `SCENARIOS_PONY`) in `nodes.py` to 100 entries each, plus added new verb-only acts to `SEX_ACT_LESBIAN_SHORT` and `SEX_ACT_SOLO_SHORT`.

## Immediate Next Steps
1. None — ready for next feature or maintenance task.

## Active Bugs / Blockers
- None.

## Recently Completed
- `[2026-12-11]` Expanded all 8 `SCENARIOS_*` lists (Solo, Solo Toys, Straight, Lesbian, Lesbian Toys, Gay, Threesome, Foursome) and `SCENARIOS_PONY` to 100 entries each in `nodes.py`, and added new verb-only acts to `SEX_ACT_LESBIAN_SHORT` and `SEX_ACT_SOLO_SHORT`.
- `[2026-12-11]` Removed status orbs UI extension (`web/realistic_prompt_indicators.js`, `WEB_DIRECTORY`, `OUTPUT_NODE = True`, and README mention).
- `[2026-12-11]` Added `examples/pony_workflow.json` (cleaned, default settings with `prompt_style="pony"`) and asserted its presence in `tests/test_nodes.py`.
- `[2026-12-11]` Added `examples/flux_workflow.json` (cleaned, default settings) and `TestExampleWorkflows` sync validation in `tests/test_nodes.py`.
- `[2026-12-11]` Added stdlib unit test suite (`tests/test_nodes.py`) covering all 4 nodes (`python3 -m unittest discover -s tests -v`).
