import fs from 'node:fs';
import path from 'node:path';
import { buildCinemaHtml } from '../render/three-scene-builder.mjs';

const CAMERA_PRESETS = {
  orbit: [
    [22, 12, 22],
    [0, 10, 28],
    [-22, 14, 18],
    [-24, 12, -14],
    [0, 16, -26],
    [22, 12, -12]
  ],
  drone: [
    [0, 26, 32],
    [16, 14, 18],
    [8, 6, 8],
    [-12, 9, -8],
    [-22, 22, -24]
  ],
  dolly: [
    [0, 5, 28],
    [0, 5, 16],
    [0, 6, 8],
    [4, 7, 4]
  ]
};

/**
 * Compiles a declarative 3D storyboard JSON (supports procedural meshes AND
 * external CC0 .glb URLs such as Touhid-HZ/shooter-asset-library) into a
 * deterministic Three.js Cinema bundle.
 */
export async function runVox3D({ input, outDir, theme, durationSec }) {
  if (!input) {
    throw new Error('vox3d requires --input <path-to-storyboard.json>');
  }
  const sbPath = path.resolve(input);
  const storyboard = JSON.parse(fs.readFileSync(sbPath, 'utf8'));

  const finalTheme = storyboard.theme || theme || 'cyberpunk';
  const finalDuration = Number(storyboard.durationSec || durationSec || 12);
  const camPreset = CAMERA_PRESETS[storyboard.cameraPreset] || CAMERA_PRESETS.drone;

  const entities = (storyboard.objects || []).map((obj, idx) => ({
    id: obj.id || `obj_${idx}`,
    label: obj.label || obj.id || `Object ${idx + 1}`,
    shape: obj.shape || 'box',
    size: obj.size || [2, 2, 2],
    position: obj.position || [0, 0, 0],
    color: obj.color || '#00f0ff',
    emissiveIntensity: obj.emissiveIntensity ?? 0.35,
    spinSpeed: obj.spinSpeed || 0,
    glbUrl: obj.glbUrl || null,
    scale: obj.scale || 1,
    appearAt: obj.appearAt ?? 0,
    keyframes: obj.keyframes || null
  }));

  if (entities.length === 0) {
    throw new Error('Storyboard must contain at least one item in "objects".');
  }

  const scene = {
    version: '1.0.0',
    mode: 'vox3d',
    title: storyboard.title || 'Vox3D Compiled Scene',
    subtitle: storyboard.subtitle || `Deterministic 3D Storyboard (${entities.length} objects)`,
    theme: finalTheme,
    durationSec: finalDuration,
    lookAt: storyboard.lookAt || [0, 2, 0],
    cameraPath: storyboard.cameraPath || camPreset,
    entities,
    links: storyboard.links || [],
    captions: storyboard.captions || [{ t: 0, text: storyboard.title || 'Vox3D Scene' }],
    stats: {
      objects: entities.length,
      glbModels: entities.filter((e) => Boolean(e.glbUrl)).length,
      links: (storyboard.links || []).length,
      captions: (storyboard.captions || []).length
    }
  };

  fs.mkdirSync(outDir, { recursive: true });
  const sceneJsonPath = path.join(outDir, 'scene.json');
  const htmlPath = path.join(outDir, 'cinema.html');
  fs.writeFileSync(sceneJsonPath, JSON.stringify(scene, null, 2), 'utf8');
  fs.writeFileSync(htmlPath, buildCinemaHtml(scene), 'utf8');

  return {
    engine: 'vox3d',
    title: scene.title,
    sceneJsonPath,
    htmlPath,
    stats: scene.stats
  };
}
