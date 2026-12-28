import fs from 'node:fs';
import path from 'node:path';
import { fetchGitHubRepoSnapshot, loadGitHubSnapshotFile } from '../utils/github.mjs';
import { buildCinemaHtml } from '../render/three-scene-builder.mjs';

const EXT_COLORS = {
  '.ts': '#3178c6',
  '.tsx': '#38bdf8',
  '.js': '#f7df1e',
  '.mjs': '#facc15',
  '.py': '#3776ab',
  '.rs': '#dea584',
  '.go': '#00add8',
  '.html': '#f97316',
  '.css': '#a855f7',
  '.json': '#22c55e',
  '.md': '#94a3b8',
  '.glb': '#ec4899'
};

const IGNORE_DIRS = new Set(['.git', 'node_modules', 'dist', 'build', '.next', '__pycache__', '.venv']);

function scanLocalFiles(rootDir, maxFiles = 120) {
  const results = [];
  function walk(dir) {
    if (results.length >= maxFiles) return;
    let entries;
    try {
      entries = fs.readdirSync(dir, { withFileTypes: true });
    } catch {
      return;
    }
    for (const entry of entries) {
      if (results.length >= maxFiles) break;
      if (IGNORE_DIRS.has(entry.name)) continue;
      const full = path.join(dir, entry.name);
      if (entry.isDirectory()) {
        walk(full);
      } else if (entry.isFile()) {
        const stat = fs.statSync(full);
        results.push({
          path: path.relative(rootDir, full).replace(/\\/g, '/'),
          size: Math.max(120, stat.size)
        });
      }
    }
  }
  walk(rootDir);
  return results;
}

export async function runGitCinema({ input, repo, snapshot, outDir, theme = 'cyberpunk', durationSec = 14 }) {
  let title;
  let subtitle;
  let files;
  let commits = [];

  if (snapshot || repo) {
    const snap = snapshot ? loadGitHubSnapshotFile(snapshot) : fetchGitHubRepoSnapshot(repo);
    title = snap.fullName;
    subtitle = snap.description || `${snap.language} repository (${snap.files.length} files)`;
    files = snap.files.slice(0, 120);
    commits = snap.commits;
  } else {
    const targetDir = path.resolve(input || '.');
    title = path.basename(targetDir);
    files = scanLocalFiles(targetDir, 120);
    subtitle = `Local codebase (${files.length} files)`;
  }

  if (files.length === 0) {
    throw new Error('No source files found to compile into 3D Git Cinema.');
  }

  // Group files by top-level directory into city districts
  const districts = new Map();
  for (const f of files) {
    const top = f.path.includes('/') ? f.path.split('/')[0] : '_root';
    if (!districts.has(top)) districts.set(top, []);
    districts.get(top).push(f);
  }

  const entities = [];
  const links = [];
  const districtNames = Array.from(districts.keys());
  const districtCols = Math.max(1, Math.ceil(Math.sqrt(districtNames.length)));

  districtNames.forEach((district, dIdx) => {
    const dx = (dIdx % districtCols - (districtCols - 1) / 2) * 14;
    const dz = (Math.floor(dIdx / districtCols) - (districtCols - 1) / 2) * 14;
    const list = districts.get(district);
    const cols = Math.max(1, Math.ceil(Math.sqrt(list.length)));

    let prevId = null;
    list.forEach((f, idx) => {
      const ext = path.extname(f.path).toLowerCase();
      const color = EXT_COLORS[ext] || '#00f0ff';
      const height = Math.max(1.2, Math.min(16, Math.log2(f.size + 64) * 1.15));
      const bx = dx + ((idx % cols) - (cols - 1) / 2) * 2.1;
      const bz = dz + (Math.floor(idx / cols) - (cols - 1) / 2) * 2.1;
      const id = `file_${dIdx}_${idx}`;

      entities.push({
        id,
        label: f.path,
        district,
        shape: ext === '.json' || ext === '.md' ? 'cylinder' : 'box',
        size: [1.35, Number(height.toFixed(2)), 1.35],
        position: [Number(bx.toFixed(2)), 0, Number(bz.toFixed(2))],
        color,
        appearAt: Number(((idx / Math.max(1, list.length)) * 2.2).toFixed(2))
      });

      if (prevId && idx % 3 === 0) {
        links.push({
          from: prevId,
          to: id,
          color,
          startTime: Number(((idx * 0.25) % durationSec).toFixed(2)),
          speed: 0.4
        });
      }
      prevId = id;
    });
  });

  // Cross-district backbone links
  for (let i = 0; i < districtNames.length - 1; i++) {
    const fromId = `file_${i}_0`;
    const toId = `file_${i + 1}_0`;
    links.push({ from: fromId, to: toId, color: '#ff2a85', startTime: i * 0.4, speed: 0.35 });
  }

  const captions = [
    { t: 0, text: `Launching 3D Git Cinema for ${title}` },
    { t: durationSec * 0.28, text: `Mapped ${files.length} files across ${districtNames.length} architecture districts` },
    {
      t: durationSec * 0.62,
      text: commits[0]
        ? `Latest commit [${commits[0].sha}]: ${commits[0].message.slice(0, 56)}`
        : `Tracing ${links.length} live module dependency arcs`
    },
    { t: durationSec * 0.85, text: `HyperForge 3D — Deterministic Zero-API Codebase Cinema` }
  ];

  const scene = {
    version: '1.0.0',
    mode: 'git-cinema',
    title,
    subtitle,
    theme,
    durationSec,
    lookAt: [0, 3.5, 0],
    cameraPath: [
      [26, 18, 26],
      [0, 12, 30],
      [-26, 20, 14],
      [-16, 14, -26],
      [20, 22, -20]
    ],
    entities,
    links,
    captions,
    stats: {
      totalFiles: files.length,
      districts: districtNames.length,
      links: links.length,
      commitsSampled: commits.length
    }
  };

  fs.mkdirSync(outDir, { recursive: true });
  const sceneJsonPath = path.join(outDir, 'scene.json');
  const htmlPath = path.join(outDir, 'cinema.html');
  fs.writeFileSync(sceneJsonPath, JSON.stringify(scene, null, 2), 'utf8');
  fs.writeFileSync(htmlPath, buildCinemaHtml(scene), 'utf8');

  return {
    engine: 'git-cinema',
    title,
    sceneJsonPath,
    htmlPath,
    stats: scene.stats
  };
}
