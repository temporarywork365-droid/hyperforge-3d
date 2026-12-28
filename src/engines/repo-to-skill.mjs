import fs from 'node:fs';
import path from 'node:path';
import { fetchGitHubRepoSnapshot, loadGitHubSnapshotFile } from '../utils/github.mjs';

const IGNORE = new Set(['.git', 'node_modules', 'dist', 'build', '.next', '__pycache__']);

function readLocalRepo(rootDir) {
  const name = path.basename(rootDir);
  const files = [];
  function walk(dir, depth = 0) {
    if (depth > 4 || files.length >= 200) return;
    let entries;
    try {
      entries = fs.readdirSync(dir, { withFileTypes: true });
    } catch {
      return;
    }
    for (const e of entries) {
      if (IGNORE.has(e.name)) continue;
      const full = path.join(dir, e.name);
      if (e.isDirectory()) walk(full, depth + 1);
      else files.push({ path: path.relative(rootDir, full).replace(/\\/g, '/'), size: fs.statSync(full).size });
    }
  }
  walk(rootDir);

  let readme = '';
  for (const candidate of ['README.md', 'readme.md']) {
    const p = path.join(rootDir, candidate);
    if (fs.existsSync(p)) {
      readme = fs.readFileSync(p, 'utf8');
      break;
    }
  }

  let pkg = null;
  const pkgPath = path.join(rootDir, 'package.json');
  if (fs.existsSync(pkgPath)) {
    try {
      pkg = JSON.parse(fs.readFileSync(pkgPath, 'utf8'));
    } catch {
      pkg = null;
    }
  }

  return {
    fullName: name,
    name,
    description: pkg?.description || `Local repository ${name}`,
    language: pkg ? 'JavaScript/TypeScript' : 'Mixed',
    topics: pkg?.keywords || [],
    url: rootDir,
    files,
    readme,
    scripts: pkg?.scripts || {},
    bin: pkg?.bin || {}
  };
}

function slugify(str) {
  return String(str || 'generated-skill')
    .toLowerCase()
    .replace(/[^a-z0-9]+/g, '-')
    .replace(/^-+|-+$/g, '')
    .slice(0, 48);
}

function auditSkill(skillMd, referencePathExists) {
  const checks = [];
  const hasFrontmatter = /^---\r?\n[\s\S]*?\r?\n---/.test(skillMd);
  checks.push({ id: 'frontmatter', pass: hasFrontmatter, weight: 20 });

  const hasName = /^name:\s+[a-z0-9-]+/m.test(skillMd);
  checks.push({ id: 'valid_name', pass: hasName, weight: 15 });

  const descMatch = skillMd.match(/^description:\s*([\s\S]*?)\r?\n---/m);
  const hasRichDesc = Boolean(descMatch && descMatch[1].trim().length >= 40);
  checks.push({ id: 'trigger_description', pass: hasRichDesc, weight: 20 });

  const lineCount = skillMd.split(/\r?\n/).length;
  const concise = lineCount >= 25 && lineCount <= 220;
  checks.push({ id: 'progressive_disclosure_size', pass: concise, weight: 15 });

  const hasVerification = /##\s+Verification/i.test(skillMd);
  checks.push({ id: 'verification_section', pass: hasVerification, weight: 15 });

  checks.push({ id: 'reference_file_present', pass: referencePathExists, weight: 15 });

  const score = checks.reduce((acc, c) => acc + (c.pass ? c.weight : 0), 0);
  return { score, maxScore: 100, lineCount, checks };
}

export async function runRepoToSkill({ input, repo, snapshot, outDir }) {
  const snap = snapshot
    ? loadGitHubSnapshotFile(snapshot)
    : repo
      ? fetchGitHubRepoSnapshot(repo)
      : readLocalRepo(path.resolve(input || '.'));
  const skillName = slugify(snap.name);

  const keyFiles = snap.files
    .filter((f) => /^(README|package\.json|pyproject\.toml|Cargo\.toml|bin\/|src\/|scripts\/)/i.test(f.path))
    .slice(0, 30);

  const scriptEntries = Object.entries(snap.scripts || {});
  const quickCommands = scriptEntries.length
    ? scriptEntries.map(([k, v]) => `- \`npm run ${k}\` — \`${v}\``).join('\n')
    : '- Inspect repository root for primary CLI or entrypoint scripts.';

  const readmeExcerpt = (snap.readme || '')
    .split(/\r?\n/)
    .filter((l) => l.trim().length > 0)
    .slice(0, 18)
    .join('\n');

  const skillMd = `---
name: ${skillName}
description: >-
  Use this skill when working with, automating, extending, or debugging ${snap.fullName}.
  ${snap.description || 'Provides verified architecture map, CLI commands, and validation workflow.'}
---

# ${snap.fullName} — Agent Skill

Auto-compiled by **HyperForge 3D (\`repo-to-skill\`)** from \`${snap.url}\`.

## When to Activate
- Working with \`${snap.name}\` source code, CLI workflows, or integrations.
- Generating outputs, running tests, or extending modules inside \`${snap.fullName}\`.

## Quick-Start Commands
${quickCommands}

## Architecture & File Map
See [references/repo-map.md](./references/repo-map.md) for the indexed file tree (${snap.files.length} files scanned) and README overview.

## Workflow
1. Read [references/repo-map.md](./references/repo-map.md) before modifying files.
2. Run the project's local validation or test command before and after edits.
3. Keep outputs deterministic and verify exit codes.

## Verification
- Confirm all modified files parse cleanly with zero syntax errors.
- Run the test suite or smoke-test the primary entrypoint and verify output artifacts exist.
`;

  const refMd = `# Repository Map: ${snap.fullName}

- **Source:** ${snap.url}
- **Primary Language:** ${snap.language}
- **Total Files Indexed:** ${snap.files.length}
- **Topics:** ${(snap.topics || []).join(', ') || 'none'}

## Key Entrypoints & Source Files
${keyFiles.map((f) => `- \`${f.path}\` (${f.size} bytes)`).join('\n') || '- (no key files matched)'}

## README Summary
\`\`\`markdown
${readmeExcerpt || 'No README found.'}
\`\`\`
`;

  const skillDir = path.join(outDir, skillName);
  const refsDir = path.join(skillDir, 'references');
  fs.mkdirSync(refsDir, { recursive: true });

  const skillMdPath = path.join(skillDir, 'SKILL.md');
  const refMdPath = path.join(refsDir, 'repo-map.md');
  fs.writeFileSync(skillMdPath, skillMd, 'utf8');
  fs.writeFileSync(refMdPath, refMd, 'utf8');

  const audit = auditSkill(skillMd, fs.existsSync(refMdPath));
  const auditPath = path.join(skillDir, 'audit-report.json');
  fs.writeFileSync(auditPath, JSON.stringify(audit, null, 2), 'utf8');

  return {
    engine: 'repo-to-skill',
    skillName,
    skillMdPath,
    refMdPath,
    auditPath,
    audit
  };
}
