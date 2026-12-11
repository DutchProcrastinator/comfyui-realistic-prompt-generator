# AGENTS.md — Project Rules & Agent Continuity

## Project Overview
- **Purpose:** ComfyUI custom node pack (`comfyui-realistic-prompt-generator`) for building structured photorealistic prompts in natural-language **Flux** or tag-based **Pony** format, with optional local reference-image loading.
- **Tech Stack:** Python 3 (stdlib `os`, `random`, `re`, `importlib.util` for core logic), ComfyUI Custom Node API (`NODE_CLASS_MAPPINGS`, `NODE_DISPLAY_NAME_MAPPINGS`), `pyproject.toml` (`[tool.comfy]`), and lazy runtime imports (`torch`, `numpy`, `Pillow`) for ComfyUI `IMAGE` tensor `(1, H, W, 3)` loading.

## Cold-Start Rules (Mandatory)
On every new chat or Turn 1, **BEFORE** exploring the codebase or editing any files:
1. Read `README.md` for project purpose, setup, and architecture map.
2. Read `TASKS.md` for current focus, immediate next steps, and active bugs/blockers.
3. Read `DECISIONS.md` for intentional technical choices so you do not undo them.

## State Sync Rules (Mandatory)
Before concluding any task or when asked for a handoff:
1. **Verify first:** Ensure code compiles and all checks/tests pass before updating `TASKS.md`.
2. **Update `TASKS.md`:** Refresh *Current Focus*, *Immediate Next Steps* (1–3 exact steps with file paths), *Active Bugs / Blockers*, and *Recently Completed* (pruned to the last 5 items).
3. **Update `README.md`:** If architecture, nodes, folder layout, or setup/run commands changed.
4. **Update `DECISIONS.md`:** Log any non-obvious technical or architectural choices as `[YYYY-MM-DD] Decision — Reason`.

## Coding Standards
- **Workflow compatibility:** Never rename internal ComfyUI node IDs (`RealisticPromptMaster`, `RealisticPromptSubjectFemale`, `RealisticPromptSubjectMale`, `RealisticPromptReferenceEncode`) or break existing input/output sockets without documenting a migration in `DECISIONS.md`.
- **Example workflows:** Keep `examples/*.json` in sync whenever node inputs, outputs, or widget order change (verified by `tests/test_nodes.py`).
- **Lazy ML/ComfyUI dependencies:** Keep `torch`, `PIL`, `numpy`, `comfy.utils`, and `node_helpers` imported lazily inside image-loading/encoding functions so `nodes.py` stays importable in pure Python environments.
- **Determinism:** Use seeded `random.Random(seed)` / `get_smart_random(...)` for all `"Random"` selections; never rely on global `random` state.
- **Prompt hygiene:**
  - Leave unused dropdowns on `"None"` so they emit zero filler text.
  - Flux mode outputs clean natural-language prose (no underscores, deduplicated) and an empty negative string (`""`).
  - Pony mode outputs score/tag syntax and explicit negative prompts.
- **Logging:** Prefix stdout diagnostics with `[RealisticPrompt]`.
- **Documentation size:** Keep this `AGENTS.md` under 150 lines.

## Folder Conventions
- `/` (repo root): ComfyUI entrypoint (`__init__.py`), node implementations (`nodes.py`), package metadata (`pyproject.toml`), `LICENSE`, and continuity docs (`AGENTS.md`, `README.md`, `TASKS.md`, `DECISIONS.md`).
- `web/`: ComfyUI frontend JS extensions served via `WEB_DIRECTORY = "./web"` (e.g., `realistic_prompt_indicators.js` status orbs).
- `examples/`: Ready-to-load ComfyUI example workflow JSONs (e.g., `flux_workflow.json`) with all options set to defaults.
- `images/<category>/` & `images/random_{girl,man}/<body_type>/`: User-supplied local reference images. Subdirectories are tracked via `.gitkeep` only. **Never commit or force-add image files** (`.gitignore` excludes `/images/**`).

## Verification & Git Hygiene
- **Keep commits atomic:** One logical change per commit; do not mix unrelated refactors with feature/fix work.
- **Auto-commit & push:** After verifying changes and syncing `TASKS.md`, always commit and push to `origin/main` without asking first.
- **Verify before updating `TASKS.md` or committing:**
  ```bash
  python3 -m py_compile __init__.py nodes.py
  python3 -c "import importlib.util; s=importlib.util.spec_from_file_location('m','__init__.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); assert set(m.NODE_CLASS_MAPPINGS)=={'RealisticPromptMaster','RealisticPromptSubjectFemale','RealisticPromptSubjectMale','RealisticPromptReferenceEncode'}"
  ```
- Run any project test suite (e.g., `pytest` / `python3 -m unittest`) if tests exist before marking work complete.
