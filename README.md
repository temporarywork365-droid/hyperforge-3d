# HyperForge 3D (v2.0 — Blender 5.3 Studio + UnrealBloom)

![HyperForge 3D — Blender 5.3 EEVEE Render of Veylopic Studio](docs/hero-preview.png)

**Zero-API-Cost 4-in-1 Blender 5.3 3D Cinema, AI Agent Theatre, Deterministic 3D Storyboard Compiler (`vox3d`) & Verified Repo-to-Skill Engine.**

No bloated web app. No SaaS paywall. No external `npm` dependencies required for the core CLI. Powered by **Blender 5.3 Headless Studio Rendering (AgX + EEVEE Raytraced Wet Reflections + Fog Glow Bloom + 3D Bezier Data Tubes + DOF)**, **Three.js UnrealBloom WebGL**, **FFmpeg H.264 + Ambient Synth Audio**, and a drop-in **AI Agent Skill (`SKILL.md`)**.

---

## What It Combines

| Engine | Input | Output |
| :--- | :--- | :--- |
| **`git-cinema`** | Any local folder, `--repo owner/name`, or `--snapshot` | Real Blender 5.3 `scene.blend` + `hero_frame.png` + `cinema.mp4` + UnrealBloom `cinema.html` |
| **`agent-theatre`** | AI Agent JSONL execution logs | 3D War-Room animation with moving actors, tool stations & glowing data pulses |
| **`vox3d`** | Declarative 3D Storyboard JSON (procedural towers OR native `.glb` models) | Deterministic Blender 5.3 + Three.js 3D animation + `cinema.mp4` |
| **`repo-to-skill`** | Any local folder or `--repo owner/name` | Audited `SKILL.md` + `references/repo-map.md` + 100-point `audit-report.json` |

---

## Quick Start

```bash
# 1. Render a REAL Blender 5.3 3D Cyberpunk Metropolis + MP4 (with synth audio) for any repo
node bin/hyperforge.mjs git-cinema --repo temporarywork365-droid/veylopic-studio --theme cyberpunk --blender --res 1280x720 --frames 72 --out dist/veylopic-cinema

# 2. Render a 9:16 Vertical Instagram / YouTube Reel directly from Blender 5.3
node bin/hyperforge.mjs git-cinema --input . --theme sunset --blender --res 1080x1920 --frames 120 --out dist/reel

# 3. Visualize AI Agent execution logs as a 3D War-Room animation
node bin/hyperforge.mjs agent-theatre --input examples/sample-agent-trace.jsonl --theme cyberpunk --blender --out dist/theatre

# 4. Compile a declarative 3D storyboard into a deterministic 3D world
node bin/hyperforge.mjs vox3d --input examples/cyberpunk-city.storyboard.json --theme sunset --blender --out dist/vox3d

# 5. Compile any GitHub repo into an audited AI Agent Skill (SKILL.md)
node bin/hyperforge.mjs repo-to-skill --repo temporarywork365-droid/veylopic-studio --out dist/skills

# 6. Run the full end-to-end automated test suite
npm test
```

## Install as an AI Agent Skill
Copy `skills/hyperforge-3d/` into your agent's skill directory:
- **Antigravity:** `~/.gemini/config/skills/hyperforge-3d/`
- **Claude Code:** `.claude/skills/hyperforge-3d/`
- **Cursor:** `.cursor/skills/hyperforge-3d/`

## License
MIT
