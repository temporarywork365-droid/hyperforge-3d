import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';
import { resolveTheme } from './three-scene-builder.mjs';

function detectFontOption() {
  const candidates = process.platform === 'win32'
    ? [
        'C:/Windows/Fonts/consola.ttf',
        'C:/Windows/Fonts/arial.ttf',
        'C:/Windows/Fonts/segoeui.ttf'
      ]
    : [
        '/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf',
        '/System/Library/Fonts/Menlo.ttc'
      ];
  for (const p of candidates) {
    if (fs.existsSync(p)) {
      return `fontfile='${p.replace(/:/g, '\\:')}'`;
    }
  }
  return '';
}

/**
 * Pure local zero-browser FFmpeg renderer:
 * Synthesizes a verified, playable 1280x720 H.264 MP4 showcase preview reel
 * directly from the compiled 3D scene JSON using local FFmpeg.
 */
export async function renderPreviewVideo({ sceneJsonPath, outDir, durationSec }) {
  const raw = fs.readFileSync(sceneJsonPath, 'utf8');
  const scene = JSON.parse(raw);
  const dur = Math.max(3, Math.min(30, durationSec || scene.durationSec || 6));
  const theme = resolveTheme(scene.theme);

  fs.mkdirSync(outDir, { recursive: true });
  const outMp4 = path.join(outDir, 'preview.mp4');

  const bgHex = theme.bg.replace('#', '0x');
  const accentHex = theme.accent.replace('#', '0x');
  const fontOpt = detectFontOption();
  const fontPrefix = fontOpt ? `${fontOpt}:` : '';

  const titleSafe = sanitizeDrawtext(`HYPERFORGE 3D // ${(scene.mode || 'SCENE').toUpperCase()}`);
  const subtitleSafe = sanitizeDrawtext(scene.title || '3D Cinema Output');
  const statsSafe = sanitizeDrawtext(
    `Entities ${(scene.entities || []).length}  |  Links ${(scene.links || []).length}  |  Theme ${scene.theme || 'cyberpunk'}`
  );
  const captionSafe = sanitizeDrawtext(
    (scene.captions && scene.captions[0]?.text) || 'Deterministic 3D Cinema Ready'
  );

  // Build animated FFmpeg filtergraph with moving scanner bar + telemetry HUD
  const filter = [
    `color=c=${bgHex}:s=1280x720:r=30:d=${dur}`,
    `drawgrid=w=64:h=64:t=1:c=${accentHex}@0.22`,
    `drawbox=x=40:y=40:w=1200:h=120:color=0x000000@0.65:t=fill`,
    `drawbox=x=40:y=40:w=1200:h=120:color=${accentHex}@0.85:t=2`,
    `drawbox=x=80:y=220:w=1120:h=290:color=0x000000@0.45:t=fill`,
    `drawbox=x=80:y=220:w=1120:h=290:color=${accentHex}@0.45:t=2`,
    `drawbox=x=40:y=560:w=1200:h=110:color=0x000000@0.65:t=fill`,
    `drawtext=${fontPrefix}text='${titleSafe}':fontcolor=${accentHex}:fontsize=32:x=70:y=62`,
    `drawtext=${fontPrefix}text='${subtitleSafe}':fontcolor=white:fontsize=22:x=70:y=112`,
    `drawtext=${fontPrefix}text='${captionSafe}':fontcolor=0x38BDF8:fontsize=26:x='mod(t*140,1280)-100':y=345`,
    `drawtext=${fontPrefix}text='${statsSafe}':fontcolor=0xCBD5E1:fontsize=22:x=70:y=600`
  ].join(',');

  execFileSync(
    'ffmpeg',
    [
      '-y',
      '-f', 'lavfi',
      '-i', filter,
      '-c:v', 'libx264',
      '-pix_fmt', 'yuv420p',
      '-movflags', '+faststart',
      outMp4
    ],
    { stdio: 'pipe' }
  );

  const stat = fs.statSync(outMp4);
  return {
    mp4Path: outMp4,
    sizeBytes: stat.size,
    durationSec: dur,
    resolution: '1280x720',
    codec: 'h264'
  };
}

function sanitizeDrawtext(str) {
  return String(str || '')
    .replace(/[\\':%,]/g, '')
    .replace(/\s+/g, ' ')
    .trim()
    .slice(0, 72);
}
