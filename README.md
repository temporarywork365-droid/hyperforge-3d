# HyperForge 3D

**Zero-API-Cost 4-in-1 3D Cinema, AI Agent Theatre, Deterministic 3D Storyboard Compiler (`vox3d`) & Verified Repo-to-Skill Engine.**

No bloated web app. No SaaS paywall. No external `npm` dependencies required for the core CLI. Just pure Node.js 20+, Three.js deterministic WebGL output, FFmpeg MP4 export, and a drop-in **AI Agent Skill (`SKILL.md`)** for Antigravity, Claude Code, Cursor, and Codex.

---

## What It Combines

| Engine | Input | Output |
| :--- | :--- | :--- |
| **`git-cinema`** | Any local folder or `--repo owner/name` | 3D Sci-Fi City fly-through (`scene.json` + Three.js `cinema.html` + optional `preview.mp4`) |
| **`agent-theatre`** | AI Agent JSONL execution logs | 3D War-Room animation with moving actors, tool stations & glowing data pulses |
| **`vox3d`** | Declarative 3D Storyboard JSON (supports procedural geometry + CC0 `.glb` models) | Deterministic Three.js 3D animation + `window.__renderFrame(t)` capture hook |
| **`repo-to-skill`** | Any local folder or `--repo owner/name` | Audited `SKILL.md` + `references/repo-map.md` + 100-point `audit-report.json` |

---

## Quick Start

```bash
# 1. Compile any GitHub repository into a 3D Sci-Fi City fly-through + MP4
node bin/hyperforge.mjs git-cinema --repo temporarywork365-droid/veylopic-studio --theme cyberpunk --mp4 --out dist/veylopic-cinema

# 2. Visualize AI Agent execution logs as a 3D War-Room animation
node bin/hyperforge.mjs agent-theatre --input examples/sample-agent-trace.jsonl --theme cyberpunk --mp4 --out dist/theatre

# 3. Compile a declarative 3D storyboard into a deterministic 3D world
node bin/hyperforge.mjs vox3d --input examples/cyberpunk-city.storyboard.json --theme sunset --out dist/vox3d

# 4. Compile any GitHub repo into an audited AI Agent Skill (SKILL.md)
node bin/hyperforge.mjs repo-to-skill --repo temporarywork365-droid/veylopic-studio --out dist/skills

# 5. Run the full end-to-end automated test suite
npm test
```

## Install as an AI Agent Skill
Copy `skills/hyperforge-3d/` into your agent's skill directory:
- **Antigravity:** `~/.gemini/config/skills/hyperforge-3d/`
- **Claude Code:** `.claude/skills/hyperforge-3d/`
- **Cursor:** `.cursor/skills/hyperforge-3d/`

## License
MIT
