# HyperForge 3D — v5.0 Titan Cycles OptiX RTX Director Edition

![HyperForge 3D v5.0 — Cycles OptiX RTX Path-Traced Neo-Metropolis](docs/hero-preview.png)

> **Zero-API-Cost 5-in-1 Hardware Path-Traced Blender 5.3 (`CYCLES_OPTIX_RTX` + EEVEE) Multi-Shot Director Engine, AI Agent Theatre, Deterministic 3D Storyboard Compiler (`vox3d`), 3,300-Asset CC0 `.glb` Manager & Verified Repo-to-Skill Compiler.**

![Shot 1 — Wet Boulevard Raytraced Reflections, Streetlamps & Orbital Spire](docs/shot1-boulevard.png)

![4-Shot Multi-Camera Cycles RTX Contact Sheet](docs/qa-contact-sheet.png)

![Shot 2 Close-Up — 59-Material Articulated Humanoid Robot Mech](docs/mech-closeup.png)

---

## Why HyperForge 3D v5.0 Is World-Class

Built from the ground up to run **100% locally at ₹0 / \$0 API cost** on your own GPU using **Blender 5.3 + NVIDIA OptiX Hardware Raytracing + Node.js 20+ + FFmpeg**:

- **True Hardware Path-Traced `CYCLES_OPTIX_RTX` + OptiX AI Denoiser (Auto-Fallback to EEVEE):** Real multi-bounce global illumination, raytraced curtain-wall glass reflections (nearby neon signs & monument titles genuinely reflect inside the skyscraper windows!), mirror rainwater puddles, and optical depth-of-field bokeh.
- **ArchViz Curtain-Wall Glass Skyscrapers & Infinite Neo-Metropolis Horizon:**
  - Brushed-titanium mullions + mirror sapphire/champagne architectural glass + subtle warm interior office illumination + vertical glowing neon blade signs + aviation beacons.
  - **Zero Empty Horizon Void:** 240° distant megacity skyline ring, towering **140m Orbital Space-Elevator Spire**, twin-pylon suspension arch bridge, rippling **Shimmering Ocean Bay**, and streaked physical golden-hour sunset clouds (`ShaderNodeTexSky MULTIPLE_SCATTERING`).
- **Living Streetscape & 19 Bundled Real `.glb` 3D Assets (+ 3,300 On-Demand CC0 Catalog):**
  - 16 curved architectural streetlamps casting warm pools of Cycles point light, zebra crosswalks, granite sidewalks, gold-rimmed tree planters with organic multi-cluster foliage.
  - **59-Material Articulated Humanoid Robot Mech (`mech-brainstem.glb`)** in live skeletal motion on a multi-tiered brushed-chrome tech dais.
  - Smooth-shaded clearcoat sports & futuristic cars with **blazing LED headlights, red tail-light bars & spinning 4 wheels**, plus banking 3D sci-fi spacecraft with **real moving engine point lights** illuminating passing towers.
- **4 Automatic Multi-Camera Hollywood Cuts (Timeline Markers) + Real 3D Motion Blur + `-14 LUFS` Beat-Synced Cinema Score + Automated Video QA (`blackdetect` + 4x3 Contact Sheet).**

---

## Five Unified Engines in One CLI

| Command | Input | Output |
| :--- | :--- | :--- |
| **`git-cinema`** | Local folder, `--repo owner/name`, or `--snapshot` | 4-Shot Cycles OptiX RTX `cinema.mp4` + `qa_contact_sheet.png` + `scene.blend` + UnrealBloom `cinema.html` |
| **`agent-theatre`** | AI Agent JSONL execution trace | 3D War-Room animation with moving actors, tool stations & data arcs |
| **`vox3d`** | Declarative 3D Storyboard JSON | Deterministic Blender 5.3 + Three.js UnrealBloom 3D scene |
| **`assets`** | Category & `.glb` model name | Lists 19 bundled `.glb` assets or pulls new CC0 models from `Touhid-HZ/shooter-asset-library` |
| **`repo-to-skill`** | Local folder or `--repo owner/name` | Verified `SKILL.md` + `references/repo-map.md` + 100-point `audit-report.json` |

---

## Quick Start

```bash
# 1. Render a True Hardware Raytraced Cycles OptiX RTX 4-Shot 3D Movie + QA Contact Sheet
node bin/hyperforge.mjs git-cinema --repo temporarywork365-droid/veylopic-studio --theme cyberpunk --blender --engine auto --res 1280x720 --frames 120 --samples 22 --out dist/titan-rtx

# 2. Render a 9:16 Vertical Instagram / YouTube Reel (1080x1920)
node bin/hyperforge.mjs git-cinema --input . --theme sunset --blender --engine auto --res 1080x1920 --frames 120 --out dist/titan-reel

# 3. Inspect bundled 3D .glb assets or pull new CC0 3D models on demand
node bin/hyperforge.mjs assets
node bin/hyperforge.mjs assets --category vehicles --file k-car-ambulance.glb

# 4. Visualize AI Agent execution logs in 3D
node bin/hyperforge.mjs agent-theatre --input examples/sample-agent-trace.jsonl --blender --out dist/theatre

# 5. Compile any GitHub repository into a 100/100 audited AI Agent Skill
node bin/hyperforge.mjs repo-to-skill --repo temporarywork365-droid/veylopic-studio --out dist/skills

# 6. Run the full 7-suite end-to-end automated test runner
npm test
```

## Install as an AI Agent Skill
Copy `skills/hyperforge-3d/` into your agent's skill directory:
- **Antigravity:** `~/.gemini/config/skills/hyperforge-3d/`
- **Claude Code:** `.claude/skills/hyperforge-3d/`
- **Cursor:** `.cursor/skills/hyperforge-3d/`

## Credits & CC0 / Sample 3D Asset Attribution
- Vehicles, spacecraft & modular assets: CC0 1.0 Universal (Kenney.nl via `Touhid-HZ/shooter-asset-library`).
- Rigged skeletal test characters (`BrainStem`, `Fox`, `CesiumMan`): `KhronosGroup/glTF-Sample-Assets`.

## License
MIT
