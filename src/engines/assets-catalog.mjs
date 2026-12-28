import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const ASSETS_ROOT = path.resolve(import.meta.dirname, '..', '..', 'assets', 'models');

export function listBundledAssets() {
  const catalog = {};
  if (!fs.existsSync(ASSETS_ROOT)) return catalog;

  for (const cat of fs.readdirSync(ASSETS_ROOT, { withFileTypes: true })) {
    if (!cat.isDirectory()) continue;
    const dirPath = path.join(ASSETS_ROOT, cat.name);
    catalog[cat.name] = fs
      .readdirSync(dirPath)
      .filter((f) => f.toLowerCase().endsWith('.glb'))
      .map((f) => {
        const full = path.join(dirPath, f);
        return {
          name: f,
          category: cat.name,
          path: full,
          sizeBytes: fs.statSync(full).size
        };
      });
  }
  return catalog;
}

/**
 * Pulls any CC0 .glb asset on-demand from Touhid-HZ/shooter-asset-library via `gh api`.
 */
export function pullRemoteAsset({ category = 'vehicles', file }) {
  if (!file || !file.endsWith('.glb')) {
    throw new Error('assets pull requires --file <model-name.glb>');
  }
  const targetDir = path.join(ASSETS_ROOT, category.replace(/[^a-z0-9_-]/gi, ''));
  fs.mkdirSync(targetDir, { recursive: true });

  const remotePath = `assets/${category}/${file}`;
  const raw = execFileSync(
    'gh',
    ['api', `repos/Touhid-HZ/shooter-asset-library/contents/${remotePath}`, '--jq', '.content'],
    { encoding: 'utf8', maxBuffer: 25 * 1024 * 1024, shell: process.platform === 'win32' }
  );
  const b64 = raw.replace(/\s+/g, '');
  const buf = Buffer.from(b64, 'base64');
  const outPath = path.join(targetDir, file);
  fs.writeFileSync(outPath, buf);

  return {
    pulled: true,
    category,
    file,
    path: outPath,
    sizeBytes: buf.length
  };
}
