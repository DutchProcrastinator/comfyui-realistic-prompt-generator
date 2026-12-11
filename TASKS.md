# TASKS.md — Project State & Continuity Tracker

## Current Focus
- Expanded vocabulary option lists in `nodes.py` (camera/lighting/framing, subject/appearance, and NSFW/tease/color options) up to their non-repetitive limits.

## Immediate Next Steps
1. None — ready for next feature or maintenance task.

## Active Bugs / Blockers
- None.

## Recently Completed
- `[2026-12-11]` Expanded vocabulary option lists in `nodes.py` (`LIGHTING`, `CAMERAS`, `CAMERA_ANGLES`, `SHOT_FRAMING`, `COMPOSITIONS`, `ETHNICITIES`, `SKIN_TYPES`, `HAIR_COLORS`, `HAIR_LENGTHS`, `EYE_COLORS`, `FEMALE_HAIRSTYLES`, `MALE_HAIRSTYLES`, `HEADWEAR`, `FOOTWEAR`, `ACCESSORIES`, `FEMALE_BODY_TYPES`, `MALE_BODY_TYPES`, `BREAST_SHAPES`, `NIPPLES`, `LEG_FEATURES`, `BUTT_FEATURES`, `PUBIC_HAIR`, `FACE_SHAPES`, `EXPRESSIONS`, `COLORS`, `CUM_OPTIONS`, `SOLO_NSFW`, `VIEWER_RELATION`, `TEASE_ACTIONS`).
- `[2026-12-11]` Fixed reversed positive/negative prompt links in `examples/pony_workflow.json` and changed `vl_megapixels` default to `0.0` in `nodes.py` (`RealisticPromptReferenceEncode`) and `examples/flux_workflow.json`.
- `[2026-12-11]` Expanded all 8 `SCENARIOS_*` lists (Solo, Solo Toys, Straight, Lesbian, Lesbian Toys, Gay, Threesome, Foursome) and `SCENARIOS_PONY` to 100 entries each in `nodes.py`, and added new verb-only acts to `SEX_ACT_LESBIAN_SHORT` and `SEX_ACT_SOLO_SHORT`.
- `[2026-12-11]` Removed status orbs UI extension (`web/realistic_prompt_indicators.js`, `WEB_DIRECTORY`, `OUTPUT_NODE = True`, and README mention).
- `[2026-12-11]` Added `examples/pony_workflow.json` (cleaned, default settings with `prompt_style="pony"`) and asserted its presence in `tests/test_nodes.py`.
