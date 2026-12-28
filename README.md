# HyperForge 3D — v4.0 Apex Multi-Shot Director Edition

![HyperForge 3D v4.0 — Golden-Hour 3D Metropolis & Holographic Monolith](docs/hero-preview.png)

> **Zero-API-Cost 5-in-1 Multi-Shot Blender 5.3 Hollywood Director Engine, AI Agent Theatre, Deterministic 3D Storyboard Compiler (`vox3d`), CC0/Khronos `.glb` 3D Asset Manager & Verified Repo-to-Skill Compiler.**

![4-Shot Multi-Camera Director Contact Sheet](docs/qa-contact-sheet.png)

![Shot 2 Close-Up — 59-Material Skeletal-Animated Humanoid Robot Mech](docs/mech-closeup.png)

---

## Why HyperForge 3D v4.0 Is Different

Most "code-to-video" or AI 3D repos either charge expensive cloud API credits or render dark, static primitive boxes on a flat black void. **HyperForge 3D v4.0** runs **100% locally at ₹0 / \$0 API cost** on your own machine using **Blender 5.3 + Node.js 20+ + FFmpeg**:

- **Physical Multi-Scattering Sky + Fast Global Illumination (EEVEE Next):** Rich Golden-Hour, Daylight Studio, Sunset, Matrix & Noir physical atmospheres—**0% crushed black (`blackdetect` verified)**.
- **19 Bundled Real `.glb` 3D Models + 3,300-Asset On-Demand Catalog:**
  - **8 Multi-Story 3D Architectural Skyscrapers & Commercial Buildings** (`skyscraper-a..e.glb`, `building-a..f.glb`)
  - **59-Material Skeletal-Animated Humanoid Robot Mech** (`mech-brainstem.glb`) + **Animated Running Fox & Walker** (`fox-animated.glb`, `cesium-man.glb`)
  - **4 Sculpted 3D Sports & Futuristic Vehicles** (`car-future.glb`, `car-sports.glb`, `car-police.glb`, `car-suv.glb`) with **4 individually spinning wheels** & clearcoat automotive paint
  - **4 Sci-Fi Banking Spacecraft & Glass Hangars** (`speeder-a.glb`, `craft-racer.glb`, `craft-cargo.glb`, `hangar-roundglass.glb`) with glowing plasma thruster plumes
- **4 Automatic Hollywood Camera Cuts (Timeline Markers) + Real 3D Shutter Motion Blur:**
  1. **Shot 1 (`30mm` Low Boulevard Tracking):** Speeding clearcoat cars with spinning wheels & staggered rising 3D skyscrapers
  2. **Shot 2 (`42mm f/4.5` Shallow-DOF Hero Orbit):** Articulated 59-material Humanoid Robot Mech in live skeletal motion on the glowing Command Plaza
  3. **Shot 3 (`26mm` Aerial Chase Cam):** Banking 3D Sci-Fi Speeder blasting through the skyscraper canyon
  4. **Shot 4 (`24mm` Grand Crane Finale):** Full Golden-Hour Metropolis reveal + extruded Gold & Obsidian-Cyan 3D Monument Title
- **Beat-Synced `-14 LUFS` Multi-Layer Cinema Soundtrack + Automated Video QA:** Synthesizes sub-bass impact drops synced to every camera cut, normalizes audio via `loudnorm`, renders `qa_contact_sheet.png`, and verifies zero black frames.

---

## Five Unified Engines in One CLI

| Command | Input | Output |
| :--- | :--- | :--- |
| **`git-cinema`** | Local folder, `--repo owner/name`, or `--snapshot` | 4-Shot Blender 5.3 `cinema.mp4` + `qa_contact_sheet.png` + `scene.blend` + UnrealBloom `cinema.html` |
| **`agent-theatre`** | AI Agent JSONL execution trace | 3D War-Room animation with moving actors, tool stations & data arcs |
| **`vox3d`** | Declarative 3D Storyboard JSON | Deterministic Blender 5.3 + Three.js UnrealBloom 3D scene |
| **`assets`** | Category & `.glb` model name | Lists 19 bundled `.glb` assets or pulls new CC0 models from `Touhid-HZ/shooter-asset-library` |
| **`repo-to-skill`** | Local folder or `--repo owner/name` | Verified `SKILL.md` + `references/repo-map.md` + 100-point `audit-report.json` |

---

## Quick Start

```bash
# 1. Render a full 4-Shot Multi-Camera Blender 5.3 Hollywood Trailer + QA Contact Sheet
node bin/hyperforge.mjs git-cinema --repo temporarywork365-droid/veylopic-studio --theme cyberpunk --blender --res 1280x720 --frames 144 --samples 20 --out dist/apex-cinema

# 2. Render a 9:16 Vertical Instagram / YouTube Reel (1080x1920)
node bin/hyperforge.mjs git-cinema --input . --theme sunset --blender --res 1080x1920 --frames 144 --out dist/apex-reel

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
- Architectural buildings, vehicles & spacecraft: CC0 1.0 Universal (Kenney.nl via `Touhid-HZ/shooter-asset-library`).
- Rigged skeletal test characters (`BrainStem`, `Fox`, `CesiumMan`): `KhronosGroup/glTF-Sample-Assets`.

## License
MIT
