import { execFileSync } from 'node:child_process';
import fs from 'node:fs';
import path from 'node:path';

function resolveGhBin() {
  if (process.platform !== 'win32') return 'gh';
  const dirs = (process.env.PATH || '').split(path.delimiter).filter(Boolean);
  for (const dir of dirs) {
    for (const name of ['gh.cmd', 'gh.exe', 'gh.bat']) {
      const full = path.join(dir, name);
      if (fs.existsSync(full)) return full;
    }
  }
  return 'gh';
}

function runGh(args) {
  const bin = resolveGhBin();
  const useShell = process.platform === 'win32' && /\.(cmd|bat)$/i.test(bin);
  return execFileSync(bin, args, {
    encoding: 'utf8',
    maxBuffer: 20 * 1024 * 1024,
    shell: useShell
  });
}

/**
 * Load a pre-fetched GitHub snapshot JSON file (produced by `gh api` or CI).
 */
export function loadGitHubSnapshotFile(snapshotPath) {
  const data = JSON.parse(fs.readFileSync(path.resolve(snapshotPath), 'utf8'));
  return {
    fullName: data.fullName || data.full_name || 'unknown/repo',
    name: data.name || (data.full_name || 'repo').split('/').pop(),
    description: data.description || '',
    language: data.language || 'Unknown',
    stars: data.stars ?? data.stargazers_count ?? 0,
    topics: data.topics || [],
    defaultBranch: data.defaultBranch || data.default_branch || 'main',
    url: data.url || data.html_url || '',
    files: (data.files || []).map((f) => ({
      path: f.path,
      size: f.size || 256
    })),
    readme: data.readme || '',
    commits: data.commits || []
  };
}

/**
 * Fetch repository metadata and file tree via authenticated `gh` CLI.
 * Zero API tokens stored in code; relies on the user's `gh auth login`.
 */
export function fetchGitHubRepoSnapshot(repoSlug) {
  if (!/^[A-Za-z0-9_.-]+\/[A-Za-z0-9_.-]+$/.test(repoSlug)) {
    throw new Error(`Invalid GitHub repo slug: "${repoSlug}". Expected "owner/repo".`);
  }

  const metaRaw = runGh(['api', `repos/${repoSlug}`]);
  const meta = JSON.parse(metaRaw);
  const branch = meta.default_branch || 'main';

  const treeRaw = runGh(['api', `repos/${repoSlug}/git/trees/${branch}?recursive=1`]);
  const treeData = JSON.parse(treeRaw);

  let readme = '';
  try {
    readme = runGh(['api', `repos/${repoSlug}/readme`, '-H', 'Accept: application/vnd.github.raw+json']);
  } catch {
    readme = '';
  }

  let commits = [];
  try {
    const commitsRaw = runGh(['api', `repos/${repoSlug}/commits?per_page=15`]);
    commits = JSON.parse(commitsRaw).map((c) => ({
      sha: (c.sha || '').slice(0, 7),
      message: (c.commit?.message || '').split('\n')[0],
      date: c.commit?.author?.date || '',
      author: c.commit?.author?.name || 'unknown'
    }));
  } catch {
    commits = [];
  }

  return {
    fullName: meta.full_name,
    name: meta.name,
    description: meta.description || '',
    language: meta.language || 'Unknown',
    stars: meta.stargazers_count || 0,
    topics: meta.topics || [],
    defaultBranch: branch,
    url: meta.html_url,
    files: (treeData.tree || [])
      .filter((item) => item.type === 'blob')
      .map((item) => ({
        path: item.path,
        size: item.size || 256
      })),
    readme,
    commits
  };
}
