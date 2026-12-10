# TASKS.md — Project State & Continuity Tracker

## Current Focus
- `RealisticPromptReferenceEncode` now scales references itself (`vae_megapixels`, `auto_total_megapixels`, `upscale_method`, `divisible_by`), with `prompt` and `max_images_allowed` as wireable sockets; Master's count output renamed to `images_used (flux only)`.

## Immediate Next Steps
1. Restart ComfyUI, re-add `Realistic Master Prompt` and `Realistic Reference Encode`, wire `positive_prompt` → `prompt`, `images_used (flux only)` → `max_images_allowed`, `image_1`–`image_4` → `image_1`–`image_4`, plus `clip` and `vae`; use a plain Empty Flux 2 Latent (1024×1024). Verify the orbs and that VRAM is fine with 3–4 references.
2. Update the `description` in `Comfy-Org/ComfyUI-Manager` PR #3697 (`custom-node-list.json`) to mention the bundled reference encoder and optional `IMAGE` overrides.
3. Add a lightweight stdlib unit test script covering all 4 nodes (including the auto reference scaling).

## Active Bugs / Blockers
- None currently tracked.

## Recently Completed
- `[2026-12-10]` Added `image_5 (flux only)` output and `user_custom_reference_3`–`_5` (+ targets) on Master; orbs cover slot 5.
- `[2026-12-10]` Added built-in reference scaling + automatic per-image budget to `RealisticPromptReferenceEncode`, made `prompt`/`max_images_allowed` `forceInput` sockets, renamed Master output to `images_used (flux only)`.
- `[2026-12-10]` `1576549` — Added `RealisticPromptReferenceEncode` node, `WEB_DIRECTORY = "./web"`, and live green/red status orbs.
- `[2026-12-10]` `659e113` — Removed debug outputs from `RealisticPromptMaster` and labeled Pony/Flux-only outputs.
- `[2026-12-10]` `347fd0f` — Added MIT `LICENSE` and referenced it in `pyproject.toml`.
- `[2026-12-10]` `c391949` — Renamed legacy `CR_Pony_*` classes and node IDs to `RealisticPrompt*`.
