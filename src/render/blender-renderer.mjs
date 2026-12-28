import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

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
 * Invokes real Blender 5.x in headless studio mode to generate:
 *  - Editable `scene.blend` (AgX color management, Fog Glow Bloom, Wet Reflections, DOF)
 *  - `hero_frame.png`
 *  - Real 3D rendered `cinema.mp4` with synthesized cyberpunk ambient soundscape
 */
export async function renderWithBlender({
  sceneJsonPath,
  outDir,
  resolution = '1280x720',
  fps = 24,
  frames = 72,
  samples = 16,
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
    '--samples', String(samples)
  ];
  if (stillOnly) args.push('--still-only');

  execFileSync(blenderExe, args, {
    stdio: 'pipe',
    maxBuffer: 50 * 1024 * 1024
  });

  const manifestPath = path.join(outDir, 'blender_manifest.json');
  const manifest = JSON.parse(fs.readFileSync(manifestPath, 'utf8'));

  if (!stillOnly && manifest.framesDir && fs.existsSync(manifest.framesDir)) {
    const outMp4 = path.join(outDir, 'cinema.mp4');
    const durSec = (manifest.totalFrames / manifest.fps).toFixed(2);
    const framePattern = path.join(manifest.framesDir, 'frame_%04d.png');

    // Encode Blender 3D frames + subtle deep cyberpunk synth ambience via FFmpeg
    execFileSync(
      'ffmpeg',
      [
        '-y',
        '-framerate', String(manifest.fps),
        '-i', framePattern,
        '-f', 'lavfi',
        '-i', `aevalsrc=0.14*sin(2*PI*55*t)+0.08*sin(2*PI*110*t+0.5*sin(2*PI*0.4*t))+0.04*sin(2*PI*220*t):d=${durSec}`,
        '-c:v', 'libx264',
        '-crf', '18',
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
  }

  return manifest;
}
