# papercut-chibi

A quantified, reusable skill for designing and stylizing paper-cut chibi characters.

All proportions use a single normalized coordinate system where the face width is `F = 1`. Every rule is expressed as a measurable range so results are reproducible and easy to review instead of depending on guesswork.

## What it does

- Design original chibi characters or restyle existing ones from a base-body SVG template.
- Quantitatively check eye spacing, mouth height, neck exposure, body size, shoe coverage and palette.
- Apply paper-cut layer filters (fine / lift / float) and paper texture to any SVG.
- Convert a layered PSD into a stylized, layered SVG + transparent PNG without changing the drawn shapes.

## Structure

```
SKILL.md                        Main instructions
references/
  proportions.md                Quantified proportion and shaping rules
  paper-and-color.md            Layer filters, palette formulas, script usage
assets/
  base_body.svg                 Clean chibi base-body template (layered, switchable hands/hair)
  base_body_guides.svg          Annotated base with landmark guides
  base_body_metrics.json        All reference measurements
  eye_presets.json              Six eyebrow / eyelid / mouth curve presets
  palette_presets.json          Six low-saturation paper palettes
  paper.svg.inc                 Standard paper-cut filter definitions
scripts/
  apply_papercut.py             Inject/scale paper-cut filters + texture into any SVG
  check_character.py            Validate proportions and palette against thresholds
  psd_to_papercut.py            PSD -> layered stylized SVG + PNG
examples/
  base_body_papercut.svg/.png   Example output
  character_check_example.json  Example validation config
  style_config_example.json     Example PSD styling config
```

## Quick start

Dependencies: Python 3.10+, `psd-tools`, `Pillow`, `resvg_py` (the last two are only needed for PNG rendering / PSD conversion).

```bash
# Apply paper-cut styling to your own SVG (value = face width in viewBox units)
python scripts/apply_papercut.py --in work.svg --out out/character.svg \
  --face-width 419 --map out/filters.json

# Validate proportions and palette (non-zero exit on failure)
python scripts/check_character.py \
  --config examples/character_check_example.json \
  --svg out/character.svg --png out/character.png

# Stylize a layered PSD without changing its shapes
python scripts/psd_to_papercut.py --psd input.psd --out out/styled.svg \
  --scale 1.0 --config out/style.json
```

## Key quantified rules

- Eye inner-corner gap / single eyelid width = **1.03–1.28** (face template default 1.06).
- Mouth center y = **0.84–0.86 F**, at least **0.065 F** above the chin.
- Visible neck height = **0.10–0.18 F**.
- One arm = upper arm + forearm + **exactly one** hand shape; three hand archetypes provided.
- Shoe width ≥ **1.10×** foot width so no foot/sock pokes out.
- Hair width / face width = **1.15–1.40**; each lock tapers root → mid → tip for a natural rhythm.
- Average saturation **0.18–0.30**, average luminance **150–190**, near-zero pure white/black.
