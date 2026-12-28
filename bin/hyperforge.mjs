#!/usr/bin/env node
import { parseArgs } from 'node:util';
import path from 'node:path';
import { runGitCinema } from '../src/engines/git-cinema.mjs';
import { runAgentTheatre } from '../src/engines/agent-theatre.mjs';
import { runVox3D } from '../src/engines/vox3d.mjs';
import { runRepoToSkill } from '../src/engines/repo-to-skill.mjs';
import { renderPreviewVideo } from '../src/render/ffmpeg-preview.mjs';
import { renderWithBlender } from '../src/render/blender-renderer.mjs';
import { listBundledAssets, pullRemoteAsset } from '../src/engines/assets-catalog.mjs';

const HELP = `
HyperForge 3D v1.0.0 — Zero-API-Cost 3D Cinema, Agent Theatre & Skill Compiler

Usage:
  hyperforge <command> [options]

Commands:
  git-cinema     Compile a local repo or GitHub repo into a 3D Sci-Fi City fly-through
  agent-theatre  Turn AI agent JSONL execution logs into a 3D War-Room animation
  vox3d          Compile a declarative 3D storyboard JSON into a deterministic 3D scene
  repo-to-skill  Compile any local or GitHub repo into a verified SKILL.md + audit score
  assets         List bundled CC0/Khronos 3D .glb assets or pull new models from catalog
  render-blender Render REAL 4-Shot Studio 3D Trailer (.blend + cinema.mp4 + QA sheet) via Blender 5.x
  render-mp4     Render a quick telemetry MP4 preview via FFmpeg from a compiled scene

Common Options:
  --input <path>     Local path, file, or directory
  --repo <owner/re>  GitHub repository (uses authenticated gh CLI)
  --snapshot <json>  Pre-fetched GitHub snapshot JSON file
  --out <dir>        Output directory (default: ./dist/<command>)
  --theme <name>     Visual theme: cyberpunk | studio | noir | matrix | sunset
  --duration <sec>   Animation duration in seconds (default: 12)
  --blender          Render real 3D cinema (.blend + hero_frame.png + cinema.mp4) using Blender 5.x
  --still-only       With --blender, render scene.blend + hero_frame.png only (fast preview)
  --res <WxH>        Render resolution (e.g. 1920x1080, 1280x720, 1080x1920 for 9:16 Reels)
  --fps <n>          Blender render frame rate (default: 24)
  --frames <n>       Total frames to render in Blender (default: 72)
  --samples <n>      Blender Cycles/EEVEE samples (default: 24)
  --engine <mode>    Render engine: auto (Cycles OptiX RTX if available) | cycles | eevee
  --mp4              Also render an FFmpeg telemetry preview video
  --help             Show this help message
`;

async function main() {
  const [, , command, ...rest] = process.argv;

  if (!command || command === '--help' || command === '-h') {
    console.log(HELP.trim());
    process.exit(0);
  }

  const { values } = parseArgs({
    args: rest,
    options: {
      input: { type: 'string' },
      repo: { type: 'string' },
      snapshot: { type: 'string' },
      out: { type: 'string' },
      theme: { type: 'string', default: 'cyberpunk' },
      duration: { type: 'string', default: '12' },
      blender: { type: 'boolean', default: false },
      'still-only': { type: 'boolean', default: false },
      res: { type: 'string', default: '1280x720' },
      fps: { type: 'string', default: '24' },
      frames: { type: 'string', default: '144' },
      samples: { type: 'string', default: '24' },
      engine: { type: 'string', default: 'auto' },
      category: { type: 'string', default: 'vehicles' },
      file: { type: 'string' },
      mp4: { type: 'boolean', default: false },
      help: { type: 'boolean', short: 'h', default: false }
    },
    allowPositionals: true
  });

  if (values.help) {
    console.log(HELP.trim());
    process.exit(0);
  }

  const outDir = path.resolve(values.out || path.join('dist', command));
  const durationSec = Math.max(4, Math.min(120, Number(values.duration) || 12));

  let result;
  switch (command) {
    case 'git-cinema':
      result = await runGitCinema({
        input: values.input,
        repo: values.repo,
        snapshot: values.snapshot,
        outDir,
        theme: values.theme,
        durationSec
      });
      break;
    case 'agent-theatre':
      result = await runAgentTheatre({
        input: values.input,
        outDir,
        theme: values.theme,
        durationSec
      });
      break;
    case 'vox3d':
      result = await runVox3D({
        input: values.input,
        outDir,
        theme: values.theme,
        durationSec
      });
      break;
    case 'repo-to-skill':
      result = await runRepoToSkill({
        input: values.input,
        repo: values.repo,
        snapshot: values.snapshot,
        outDir
      });
      break;
    case 'assets':
      result = values.file
        ? pullRemoteAsset({ category: values.category, file: values.file })
        : { bundledAssets: listBundledAssets() };
      break;
    case 'render-blender':
      if (!values.input) {
        throw new Error('render-blender requires --input <path-to-scene.json>');
      }
      result = await renderWithBlender({
        sceneJsonPath: path.resolve(values.input),
        outDir,
        resolution: values.res,
        fps: Number(values.fps) || 24,
        frames: Number(values.frames) || 144,
        samples: Number(values.samples) || 24,
        engine: values.engine || 'auto',
        stillOnly: Boolean(values['still-only'])
      });
      break;
    case 'render-mp4':
      if (!values.input) {
        throw new Error('render-mp4 requires --input <path-to-scene.json>');
      }
      result = await renderPreviewVideo({
        sceneJsonPath: path.resolve(values.input),
        outDir,
        durationSec
      });
      break;
    default:
      console.error(`Unknown command: ${command}\n`);
      console.log(HELP.trim());
      process.exit(1);
  }

  if (values.blender && result?.sceneJsonPath) {
    result.blender = await renderWithBlender({
      sceneJsonPath: result.sceneJsonPath,
      outDir,
      resolution: values.res,
      fps: Number(values.fps) || 24,
      frames: Number(values.frames) || 144,
      samples: Number(values.samples) || 24,
      engine: values.engine || 'auto',
      stillOnly: Boolean(values['still-only'])
    });
  }

  if (values.mp4 && result?.sceneJsonPath) {
    const videoRes = await renderPreviewVideo({
      sceneJsonPath: result.sceneJsonPath,
      outDir,
      durationSec
    });
    result.video = videoRes;
  }

  console.log(JSON.stringify(result, null, 2));
}

main().catch((err) => {
  console.error(`[hyperforge] Error: ${err.message}`);
  process.exit(1);
});
