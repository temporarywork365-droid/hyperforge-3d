import assert from 'node:assert/strict';
import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const ROOT = path.resolve(import.meta.dirname, '..');
const CLI = path.join(ROOT, 'bin', 'hyperforge.mjs');
const TEST_OUT = path.join(ROOT, 'dist', 'test-suite');

fs.rmSync(TEST_OUT, { recursive: true, force: true });
fs.mkdirSync(TEST_OUT, { recursive: true });

function runCli(args) {
  const out = execFileSync(process.execPath, [CLI, ...args], {
    cwd: ROOT,
    encoding: 'utf8',
    maxBuffer: 25 * 1024 * 1024
  });
  return JSON.parse(out);
}

const results = [];

function runTest(name, fn) {
  const start = Date.now();
  try {
    fn();
    const ms = Date.now() - start;
    results.push({ name, status: 'PASS', ms });
    console.log(`PASS [${ms}ms] ${name}`);
  } catch (err) {
    const ms = Date.now() - start;
    results.push({ name, status: 'FAIL', ms, error: err.message });
    console.error(`FAIL [${ms}ms] ${name}: ${err.message}`);
    process.exitCode = 1;
  }
}

runTest('1. git-cinema (local codebase -> 3D City + scene.json + UnrealBloom cinema.html)', () => {
  const res = runCli(['git-cinema', '--input', '.', '--theme', 'cyberpunk', '--out', path.join(TEST_OUT, 'git-cinema-local')]);
  assert.equal(res.engine, 'git-cinema');
  assert.ok(fs.existsSync(res.sceneJsonPath), 'scene.json missing');
  assert.ok(fs.existsSync(res.htmlPath), 'cinema.html missing');
  const html = fs.readFileSync(res.htmlPath, 'utf8');
  assert.ok(html.includes('UnrealBloomPass'), 'UnrealBloomPass missing');
  assert.ok(html.includes('window.__renderFrame'), 'deterministic render hook missing');
  assert.ok(res.stats.totalFiles >= 5, 'expected >= 5 files indexed');
});

runTest('2. git-cinema (real GitHub snapshot temporarywork365-droid/veylopic-studio)', () => {
  const res = runCli([
    'git-cinema',
    '--snapshot', path.join('examples', 'veylopic-snapshot.json'),
    '--theme', 'sunset',
    '--out', path.join(TEST_OUT, 'git-cinema-github')
  ]);
  assert.equal(res.engine, 'git-cinema');
  assert.equal(res.title, 'temporarywork365-droid/veylopic-studio');
  assert.ok(res.stats.totalFiles >= 10, 'expected >= 10 remote files indexed');
  assert.ok(fs.existsSync(res.htmlPath));
});

runTest('3. agent-theatre (JSONL agent trace -> 3D War-Room + FFmpeg MP4)', () => {
  const res = runCli([
    'agent-theatre',
    '--input', path.join('examples', 'sample-agent-trace.jsonl'),
    '--theme', 'cyberpunk',
    '--duration', '5',
    '--mp4',
    '--out', path.join(TEST_OUT, 'agent-theatre')
  ]);
  assert.equal(res.engine, 'agent-theatre');
  assert.ok(res.stats.actors >= 3, 'expected >= 3 animated actors');
  assert.ok(res.stats.events >= 5, 'expected >= 5 trace events');
  assert.ok(res.video && fs.existsSync(res.video.mp4Path), 'preview.mp4 not generated');
  assert.ok(res.video.sizeBytes > 10000, 'preview.mp4 suspiciously small');
});

runTest('4. vox3d (declarative storyboard -> deterministic 3D animation)', () => {
  const res = runCli([
    'vox3d',
    '--input', path.join('examples', 'cyberpunk-city.storyboard.json'),
    '--theme', 'sunset',
    '--out', path.join(TEST_OUT, 'vox3d')
  ]);
  assert.equal(res.engine, 'vox3d');
  assert.equal(res.stats.objects, 5);
  assert.equal(res.stats.links, 3);
  assert.ok(fs.existsSync(res.htmlPath));
});

runTest('5. repo-to-skill (real GitHub snapshot -> verified SKILL.md + 100/100 audit)', () => {
  const res = runCli([
    'repo-to-skill',
    '--snapshot', path.join('examples', 'veylopic-snapshot.json'),
    '--out', path.join(TEST_OUT, 'compiled-skills')
  ]);
  assert.equal(res.engine, 'repo-to-skill');
  assert.ok(fs.existsSync(res.skillMdPath), 'SKILL.md missing');
  assert.ok(fs.existsSync(res.refMdPath), 'repo-map.md missing');
  assert.equal(res.audit.score, 100, `expected 100/100 audit score, got ${res.audit.score}`);
});

runTest('6. assets catalog (19 real bundled CC0 & Khronos .glb 3D models verified)', () => {
  const res = runCli(['assets']);
  const cats = res.bundledAssets;
  assert.ok(cats.buildings && cats.buildings.length >= 8, 'expected >= 8 real .glb buildings');
  assert.ok(cats.vehicles && cats.vehicles.length >= 4, 'expected >= 4 real .glb vehicles');
  assert.ok(cats.scifi && cats.scifi.length >= 4, 'expected >= 4 real .glb sci-fi models');
  assert.ok(cats.characters && cats.characters.length >= 3, 'expected >= 3 rigged .glb characters');
  const mech = cats.characters.find((c) => c.name === 'mech-brainstem.glb');
  assert.ok(mech && mech.sizeBytes > 3000000, 'BrainStem 59-material rigged mech missing');
});

runTest('7. hyperforge-3d own SKILL.md compliance validation', () => {
  const skillPath = path.join(ROOT, 'skills', 'hyperforge-3d', 'SKILL.md');
  const md = fs.readFileSync(skillPath, 'utf8');
  assert.ok(/^---\r?\nname:\s+hyperforge-3d/m.test(md), 'valid frontmatter name missing');
  assert.ok(md.includes('git-cinema') && md.includes('agent-theatre') && md.includes('vox3d') && md.includes('repo-to-skill') && md.includes('assets'));
});

const passed = results.filter((r) => r.status === 'PASS').length;
console.log(`\nSummary: ${passed}/${results.length} tests passed.`);
if (passed !== results.length) {
  process.exit(1);
}
