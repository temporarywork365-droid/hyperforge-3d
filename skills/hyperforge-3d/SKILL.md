---
name: hyperforge-3d
description: >-
  Unified zero-API-cost 3D Cinema, AI Agent Theatre, Deterministic 3D Storyboard Compiler (Vox3D),
  and Verified GitHub Repo-to-Skill Compiler. Use this skill when the user wants to turn any
  GitHub repo or codebase into a 3D fly-through movie, visualize AI agent execution logs in 3D,
  compile a text/JSON storyboard (with procedural shapes or CC0 .glb models) into a deterministic
  3D animation + MP4 preview, or auto-compile any GitHub repository into an audited SKILL.md package.
---

# HyperForge 3D — Legendary 4-in-1 3D Cinema & Skill Compiler

**HyperForge 3D** combines four deterministic, zero-API-cost CLI engines into a single unified agent skill:

1. **`git-cinema`** — Turns any local directory or GitHub repo (`--repo owner/name`) into a 3D Sci-Fi City fly-through (`scene.json` + self-contained Three.js `cinema.html` + optional FFmpeg `preview.mp4`).
2. **`agent-theatre`** — Turns AI agent JSONL execution logs (Veylopic Studio, Antigravity, Claude Code, custom traces) into a 3D War-Room animation with moving actors and pulsing data arcs.
3. **`vox3d`** — Compiles a declarative 3D storyboard JSON (supporting procedural geometry AND external CC0 `.glb` models such as `Touhid-HZ/shooter-asset-library`) into a deterministic 3D animation bundle.
4. **`repo-to-skill`** — Reads any local or GitHub repository and compiles a standards-compliant `SKILL.md` + `references/repo-map.md` + automated 100-point `audit-report.json`.

## Prerequisites
- Node.js `>= 20` (zero `npm install` needed for core engines).
- `gh` CLI authenticated (only required when passing `--repo owner/name`).
- `ffmpeg` on `PATH` (only required when passing `--mp4` or running `render-mp4`).

## Engine Commands

Locate the CLI at `bin/hyperforge.mjs` inside the HyperForge 3D installation (default: `C:\Users\Asus\.gemini\antigravity\scratch\hyperforge-3d\bin\hyperforge.mjs`).

### 1. Codebase → Real Blender 5.3 3D Cinema (`git-cinema --blender`)
```bash
node bin/hyperforge.mjs git-cinema --repo owner/repo --theme cyberpunk --blender --res 1280x720 --frames 72 --out dist/cinema
# For 9:16 Reels: --res 1080x1920 | For fast hero still: --still-only
```
Outputs: editable `scene.blend` (AgX + Fog Glow Bloom + Wet Reflections + Beveled Procedural Skyscrapers + 3D Bezier Energy Tubes + DOF), `hero_frame.png`, `cinema.mp4` (with synthesized ambient audio), and UnrealBloom WebGL `cinema.html`.

### 2. AI Agent Logs → 3D War-Room (`agent-theatre`)
```bash
node bin/hyperforge.mjs agent-theatre --input examples/sample-agent-trace.jsonl --theme cyberpunk --mp4 --out dist/theatre
```

### 3. Prompt / Storyboard → Deterministic 3D World (`vox3d`)
Translate the user's natural-language (English or Hinglish) 3D scene idea into a JSON storyboard following [references/storyboard-schema.md](./references/storyboard-schema.md), save it, and compile:
```bash
node bin/hyperforge.mjs vox3d --input path/to/storyboard.json --theme sunset --mp4 --out dist/vox3d
```

### 4. Any GitHub Repo → Verified Agent Skill (`repo-to-skill`)
```bash
node bin/hyperforge.mjs repo-to-skill --repo owner/repo --out dist/skills
```
Check `audit-report.json` in the output folder and confirm `score >= 85` before installing the generated skill.

## Headless Frame-Accurate Rendering Hook
Every generated `cinema.html` exposes `window.__renderFrame(timeSec)` so Playwright or Chromium can step through exact timestamps deterministically without frame drops. For instant zero-browser telemetry video output, pass `--mp4` to render `preview.mp4` via local FFmpeg.

## Verification Checklist
1. Confirm the CLI exits with code `0` and prints valid JSON with output paths.
2. Verify `scene.json` and `cinema.html` (or `SKILL.md` and `audit-report.json`) exist and are non-empty.
3. When `--mp4` is used, verify `preview.mp4` exists and has `sizeBytes > 10000`.
4. Run `npm test` inside the HyperForge 3D repo after any code modification to verify all 4 engines pass end-to-end.
