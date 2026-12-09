# DECISIONS.md — Architecture Decision Log

Lightweight Architecture Decision Record (ADR) log formatted as `[Date] Decision — Reason`.

- `[2026-12-09]` Dynamic module loading of `nodes.py` via `importlib.util.spec_from_file_location` in `__init__.py` — Ensures ComfyUI can load the custom node cleanly regardless of package context or hyphens in the repository directory name.
- `[2026-12-09]` Retain legacy internal node IDs (`CR_Pony_Master`, `CR_Pony_Subject_Female`, `CR_Pony_Subject_Male`) while mapping friendly display names (`Realistic Master Prompt`, `Realistic Female Subject`, `Realistic Male Subject`) — Preserves backward compatibility with existing ComfyUI workflow JSONs inherited from Cyber-Realistic-Pony-Prompt-Generator.
- `[2026-12-09]` Support dual prompt formats (`flux` natural prose default vs `pony` score/tag syntax) and emit an empty negative prompt (`""`) in Flux mode — Flux ignores negative prompts and degrades with long boilerplate, while returning `""` keeps ComfyUI node wiring compatible across both modes.
- `[2026-12-09]` Lazy-import `torch`, `PIL`, and `numpy` inside `_load_image_tensor` and `_blank_image_tensor` in `nodes.py` — Keeps core prompt generation runnable and testable with Python's standard library alone without requiring a full PyTorch/ComfyUI environment at import time.
- `[2026-12-09]` Track empty reference-image subdirectories under `images/` via `.gitkeep` while gitignoring all files under `/images/**` — Preserves expected folder paths for reference-image auto-discovery without ever committing personal or third-party media files.
- `[2026-12-09]` Use deterministic seed-based RNG (`random.Random(seed)` / `get_smart_random`) for all `"Random"` dropdowns and reference-image picks — Guarantees repeatable prompt and image outputs for a given ComfyUI seed.
