import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { buildSoundtrackExpr, runVideoQa } from './cinema-audio-qa.mjs';

export function detectBlenderExecutable() {
  if (process.env.BLENDER_PATH && fs.existsSync(process.env.BLENDER_PATH)) {
    return process.env.BLENDER_PATH;
  }
  const winRoots = ['C:\\Program Files\\Blender Foundation'];
  for (const root of winRoots) {
    if (!fs.existsSync(root)) continue;
    const dirs = fs.readdirSync(root).sort().reverse();
    for (const d of dirs) {
      const exe = path.join(root, d, 'blender.exe');
      if (fs.existsSync(exe)) return exe;
    }
  }
  return 'blender';
}

/**
 * Invokes Blender 5.x in v4.0 Apex Multi-Shot Director Mode:
 *  - Physical Multi-Scattering Sky + Fast GI + Motion Blur + Real .glb 3D Assets
 *  - 4 Multi-Camera Hollywood Cuts bound to Timeline Markers
 *  - Beat-synced multi-layer sci-fi soundtrack normalized to -14 LUFS
 *  - Automated 4x3 Contact Sheet + FFmpeg `blackdetect` Video QA!
 */
export async function renderWithBlender({
  sceneJsonPath,
  outDir,
  resolution = '1280x720',
  fps = 24,
  frames = 144,
  samples = 24,
  engine = 'auto',
  stillOnly = false
}) {
  const blenderExe = detectBlenderExecutable();
  const scriptPath = path.resolve(import.meta.dirname, 'blender_studio.py');
  fs.mkdirSync(outDir, { recursive: true });

  const args = [
    '-b',
    '-P', scriptPath,
    '--',
    '--scene', path.resolve(sceneJsonPath),
    '--out', path.resolve(outDir),
    '--res', resolution,
    '--fps', String(fps),
    '--frames', String(frames),
    '--samples', String(samples),
    '--engine', String(engine)
  ];
  if (stillOnly) args.push('--still-only');

  execFileSync(blenderExe, args, {
    stdio: 'pipe',
    maxBuffer: 80 * 1024 * 1024
  });

  const manifestPath = path.join(outDir, 'blender_manifest.json');
  const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));

  if (!stillOnly && manifest.framesDir && fs.existsSync(manifest.framesDir)) {
    const outMp4 = path.join(outDir, 'cinema.mp4');
    const durSec = Number((manifest.totalFrames / manifest.fps).toFixed(2));
    const framePattern = path.join(manifest.framesDir, 'frame_%04d.png');
    const synthExpr = buildSoundtrackExpr(durSec, manifest.cutTimesSec || [0, 1.5, 3.0, 4.5]);

    execFileSync(
      'ffmpeg',
      [
        '-y',
        '-framerate', String(manifest.fps),
        '-i', framePattern,
        '-f', 'lavfi',
        '-i', `aevalsrc='${synthExpr}':s=44100:d=${durSec}`,
        '-af', 'loudnorm=I=-14:TP=-1.5:LRA=11',
        '-c:v', 'libx264',
        '-crf', '17',
        '-preset', 'medium',
        '-pix_fmt', 'yuv420p',
        '-c:a', 'aac',
        '-b:a', '192k',
        '-shortest',
        '-movflags', '+faststart',
        outMp4
      ],
      { stdio: 'pipe' }
    );

    const stat = fs.statSync(outMp4);
    manifest.mp4Path = outMp4;
    manifest.mp4SizeBytes = stat.size;
    manifest.qa = runVideoQa({ mp4Path: outMp4, outDir, durationSec: durSec });
  }

  return manifest;
}
