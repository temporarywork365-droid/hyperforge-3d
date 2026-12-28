---
name: hyperforge-3d
description: >-
  Titan v5.0 Hardware Path-Traced Cycles OptiX RTX + EEVEE Blender 5.3 Multi-Shot 3D Director Engine,
  AI Agent Theatre, Deterministic 3D Storyboard Compiler (Vox3D), CC0 3D .glb Asset Manager, and
  Verified Repo-to-Skill Compiler. Use this skill when the user wants to turn any GitHub repo or
  codebase into a true raytraced 4-shot Golden-Hour 3D Neo-Metropolis film (with Curtain-Wall Glass
  skyscrapers, infinite skyline & orbital spire, shimmering ocean bay, streetlamps, LED clearcoat cars
  with spinning wheels, banking spacecraft, and a 59-material skeletal-animated humanoid robot mech),
  visualize AI agent logs in 3D, compile a 3D storyboard, pull CC0 .glb assets, or compile any GitHub
  repository into an audited SKILL.md package.
---

# HyperForge 3D (v5.0 — Titan Cycles OptiX RTX Director Edition)

**HyperForge 3D** combines five deterministic, zero-API-cost CLI engines into one unified agent skill:

1. **`git-cinema`** — Compiles any local folder or GitHub repo (`--repo owner/name`) into a **4-Shot Multi-Camera Blender 5.3 Hollywood Trailer** featuring Physical Multi-Scattering Sky + Fast GI Global Illumination (zero crushed black), 19 real `.glb` 3D assets (skyscrapers, spinning-wheel sports cars, banking spacecraft, and a 59-material articulated humanoid robot mech), real 3D shutter Motion Blur, `-14 LUFS` beat-synced cinema soundtrack, and automated 4x3 Contact Sheet + `blackdetect` Video QA.
2. **`agent-theatre`** — Turns AI agent JSONL execution logs into a 3D War-Room animation.
3. **`vox3d`** — Compiles declarative 3D storyboards (procedural shapes + real `.glb` models) into deterministic Blender 5.3 + Three.js UnrealBloom animations.
4. **`assets`** — Lists bundled CC0/Khronos `.glb` models (`assets/models/`) or pulls new `.glb` assets on-demand from `Touhid-HZ/shooter-asset-library` (3,300+ models).
5. **`repo-to-skill`** — Compiles any local or GitHub repository into a verified `SKILL.md` + `references/repo-map.md` + 100-point `audit-report.json`.

## CLI Path
`C:\Users\Asus\.gemini\antigravity\scratch\hyperforge-3d\bin\hyperforge.mjs`

## Core Commands

### 1. Render a True Raytraced Cycles OptiX RTX 4-Shot 3D Movie (`git-cinema --blender`)
```bash
node bin/hyperforge.mjs git-cinema --repo owner/repo --theme cyberpunk --blender --engine auto --res 1280x720 --frames 120 --samples 22 --out dist/titan-rtx
# Force Cycles OptiX RTX: --engine cycles | Force EEVEE: --engine eevee | 9:16 Reel: --res 1080x1920
```
Outputs:
- `cinema.mp4` — 4-camera edited H.264 MP4 + `-14 LUFS` beat-synced sci-fi soundtrack
- `qa_contact_sheet.png` — 4x3 multi-shot QA frame grid (`qaPass: true` verified via `blackdetect`)
- `hero_frame.png` & `shot2_mech_hero.png` — High-res Golden-Hour Metropolis & Mech Hero stills
- `scene.blend` — Editable 4-camera Blender 5.3 project with Timeline Marker cuts
- `cinema.html` — Interactive Three.js `UnrealBloomPass` WebGL viewer

### 2. Manage & Pull CC0 3D `.glb` Assets (`assets`)
```bash
node bin/hyperforge.mjs assets
node bin/hyperforge.mjs assets --category vehicles --file k-car-ambulance.glb
```

### 3. AI Agent Logs → 3D War-Room (`agent-theatre`)
```bash
node bin/hyperforge.mjs agent-theatre --input examples/sample-agent-trace.jsonl --blender --out dist/theatre
```

### 4. Storyboard → Deterministic 3D World (`vox3d`)
Follow [references/storyboard-schema.md](./references/storyboard-schema.md) to write `storyboard.json`, then run:
```bash
node bin/hyperforge.mjs vox3d --input path/to/storyboard.json --theme sunset --blender --out dist/vox3d
```

### 5. Any GitHub Repo → Audited `SKILL.md` (`repo-to-skill`)
```bash
node bin/hyperforge.mjs repo-to-skill --repo owner/repo --out dist/skills
```

## Verification Checklist
1. Confirm CLI exits with `0` and check `blender.qa.qaPass === true` (proves 0% black frames).
2. Inspect `qa_contact_sheet.png` to verify all 4 camera shots (`Boulevard Action`, `Mech Hero`, `Speeder Chase`, `Epic Finale`) are bright, sharp, and properly framed.
3. Run `npm test` after any engine edit to verify all 7 automated test suites pass.
