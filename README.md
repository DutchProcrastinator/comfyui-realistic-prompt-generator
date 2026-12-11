# comfyui-realistic-prompt-generator

Custom nodes for building prompts aimed at **Flux** (natural language) or **Pony** (score tags) in ComfyUI.

Category: **Realistic Prompt Generator**

## Nodes

| Node | Internal ID | Role |
|------|-------------|------|
| **Realistic Master Prompt** | `RealisticPromptMaster` | Scene + up to 4 subjects → positive & negative prompts, plus optional Flux reference images. Choose **flux** or **pony** style. |
| **Realistic Female Subject** | `RealisticPromptSubjectFemale` | Female subject (body, hair, clothing, material, expression, etc.) |
| **Realistic Male Subject** | `RealisticPromptSubjectMale` | Male subject |
| **Realistic Reference Encode** | `RealisticPromptReferenceEncode` | Multi-reference conditioning encoder (up to 5 images + `max_images_allowed` + optional Qwen-VL megapixel scaling and VAE `reference_latents`). |

## Flux vs Pony (`prompt_style`)

Set on **Master** and optionally on each **Subject**:

### Flux (default)
Natural prose, subject-forward, concrete medium/camera language:

```text
Photorealistic photograph of a 25-year-old Japanese woman with a curvy body, black wavy hair, brown eyes, with a gentle smile, with large perky breasts, wearing a red silk bikini, high heels, and a choker, sitting on a bed, in a cozy bedroom, soft natural window light, shot on 85mm portrait lens, medium shot.
```

### Pony
Score tags + compact subject tags:

```text
score_9, score_8_up, score_7_up, source_pony, rating_lewd, rating_explicit, 1girl, 25 years old, Japanese, black wavy hair, curvy body, brown eyes, large breasts, perky breasts, gentle smile, red silk bikini, sitting on a bed, cozy bedroom, soft lighting, 85mm
```

Match subject `prompt_style` to the master for best results (Flux subjects + Flux master, or Pony + Pony).

## Typical graph

Ready-to-load example workflows are included in [`examples/flux_workflow.json`](examples/flux_workflow.json) and [`examples/pony_workflow.json`](examples/pony_workflow.json) (all options at defaults).

1. **Female Subject** (or Male) → `subject_prompt`
2. Wire into Master **subject_1** (and 2–4 if needed)
3. Master: set `prompt_style`, location, lighting, camera, optional angle/framing
4. **Pony mode:** Connect Master `positive_prompt` and `negative_prompt (pony only)` to your CLIP Text Encode nodes.
5. **Flux / Edit mode with reference images:** Wire Master `positive_prompt` → `prompt`, `images_used (flux only)` → `max_images_allowed`, and `image_1`–`image_5 (flux only)` → `image_1`–`image_5` on **Realistic Reference Encode** (with `clip` and `vae`). No separate image-scale nodes are needed: the encoder downscales references itself (`vae_megapixels`, default 1.0 MP per image, snapped to `divisible_by`) and automatically shrinks each reference as more are active (`auto_total_megapixels`, default 2.0 MP shared, e.g. 1 MP each for 1–2 refs, 0.5 MP each for 4). Set your output size with an Empty Flux 2 Latent (e.g. 1024×1024).

Live status orbs on **Realistic Master Prompt** and **Realistic Reference Encode** light up **green** for slots actively used during generation and **red** for inactive/skipped slots.

## Subject tips

- Leave unused fields on **None** (no filler).
- **Color** + **Material** + **Clothing** combine into phrases like `red silk bikini`.
- **Random** is seed-stable (same seed → same pick).
- Clothing list is garment-oriented; prefer color/material dropdowns for fabric and hue.

## Master tips

- `location_pool` limits what **Random** location can pick (home, beach, studio, …).
- `camera_angle` / `shot_framing` / `composition` are optional; leave **None** if unused.
- Flux negatives stay short; Pony negatives include low scores.

## Add your own reference images

Reference images are optional and are not included in this repository. You can add your own images locally under the node's `images/` directory, using a subfolder for the reference type. For example:

```text
ComfyUI/custom_nodes/comfyui-realistic-prompt-generator/images/
├── random_girl/fit/
└── vibrator/
```

The node looks for images in the folder matching the selected reference type (for example, `random_girl/fit/` for a fit subject or `vibrator/` for a vibrator reference). Placeholder files keep the reference folders in this repository; image files themselves are ignored by Git, so your personal images stay on your machine and are not included when you push changes.

You can also bypass the local `images/` directories for any reference trigger by wiring a ComfyUI `Load Image` node into **Master**'s `user_custom_reference` … `user_custom_reference_5` inputs (up to 5) and selecting which trigger word each replaces in its matching `custom_reference_target` … `custom_reference_target_5` (`dildo`, `dragon dildo`, `vibrator`, `butt plug`, `facial`, `cum in mouth`, `subject 1`, etc.). When set, the node skips disk lookup for that trigger and uses only your supplied image.

For help finding and filtering candidate images, see [ReferenceFinder](https://github.com/DutchProcrastinator/ReferenceFinder), a local CLI tool that saves results into a folder named for your query. Copy any images you have permission to use into the matching reference folder above.

## Install & Quick Verification

Clone into `ComfyUI/custom_nodes/` and restart ComfyUI:

```bash
cd ComfyUI/custom_nodes
git clone https://github.com/DutchProcrastinator/comfyui-realistic-prompt-generator.git
```

Verify syntax and node registration from the repository root (no GPU/PyTorch required for core import):

```bash
python3 -m py_compile __init__.py nodes.py
python3 -c "import importlib.util; s=importlib.util.spec_from_file_location('m','__init__.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m); print(list(m.NODE_CLASS_MAPPINGS))"
python3 -m unittest discover -s tests -v
```

## Architecture Map

```text
comfyui-realistic-prompt-generator/
├── __init__.py       # ComfyUI entrypoint; loads nodes.py dynamically and exports node mappings + WEB_DIRECTORY
├── nodes.py          # Curated prompt vocabularies, Flux/Pony builders, reference-image loader, and 4 ComfyUI node classes
├── web/              # ComfyUI frontend extensions
│   └── realistic_prompt_indicators.js  # Draws live green/red status orbs on active/inactive slots during generation
├── examples/         # Ready-to-load ComfyUI example workflows (default settings)
│   ├── flux_workflow.json
│   └── pony_workflow.json
├── tests/            # Stdlib unit tests (no GPU/PyTorch required)
│   └── test_nodes.py # Covers package exports, Flux/Pony prompts, Master overrides, and Reference Encode
├── pyproject.toml    # Package and ComfyUI registry metadata ([tool.comfy])
├── LICENSE           # MIT License
├── images/           # Local-only reference image folders tracked via .gitkeep (image files are gitignored)
│   ├── random_girl/  # Body-type subfolders (thin, fit, chubby, obese) for female reference images
│   ├── random_man/   # Body-type subfolders (thin, fit, chubby, obese) for male reference images
│   └── <category>/   # Object/act reference folders (e.g. vibrator/, dildo/, facial/, bukkake/, ...)
├── AGENTS.md         # Auto-loaded project rules, coding standards, and agent continuity protocol
├── README.md         # Project overview, node usage, setup/verification commands, and architecture map
├── TASKS.md          # Living tracker for current focus, immediate next steps, bugs, and recent completions
└── DECISIONS.md      # Lightweight Architecture Decision Record (ADR) log
```


## Lewd / versatility controls

All default to **None** (no effect). Stack them for stronger results.

### On Female / Male Subject

| Control | What it does |
|---------|----------------|
| **intensity** | `sfw` → `suggestive` → `sexy` → `explicit` → `extreme` mood language |
| **clothing_state** | fully clothed, partially undressed, pulled aside, soaked, nude, … |
| **lewd_focus** | breasts / ass / thighs / cameltoe / sweaty / afterglow / presenting, … |
| **arousal** | flushed, heavy breathing, very aroused, afterglow, … |
| **skin_sheen** | light sweat, oil, wet skin, rain-soaked, … |
| **genital_visibility** | covered → cameltoe → exposed → spread |
| **viewer_relation** | looking at viewer, presenting, caught, POV, … |
| **tease_action** | biting lip, arching back, hand between thighs, clothed teasing, … |

### On Master

| Control | What it does |
|---------|----------------|
| **scenario_preset** | One-click scene mood (bedroom morning after, shower steam, office after hours, mirror selfie lewd, …). Can fill location/lighting when set to Random. |
| **scene_intensity** | Extra atmosphere phrases at scene level (`sexy`, `explicit`, …) |

### Example stack (Flux)

Subject: intensity=`explicit`, clothing_state=`partially undressed`, lewd_focus=`breasts focus`, arousal=`flushed with arousal`, viewer_relation=`seductive eye contact`  
Master: scenario=`bedroom morning after`, scene_intensity=`sexy`

Produces coherent erotic prose without hand-writing tags.

## Author & Credits

- **Author:** DutchProcrastinator ([GitHub](https://github.com/DutchProcrastinator))
- **Repository:** [comfyui-realistic-prompt-generator](https://github.com/DutchProcrastinator/comfyui-realistic-prompt-generator)
- **Built upon:** [Cyber-Realistic-Pony-Prompt-Generator](https://github.com/singulainthony/Cyber-Realistic-Pony-Prompt-Generator) by [singulainthony](https://github.com/singulainthony)
