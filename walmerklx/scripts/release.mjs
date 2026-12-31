#!/usr/bin/env node
/**
 * Automated SemVer versioning and CHANGELOG.md generator for Walmerklx.
 * Zero external dependencies.
 *
 * Usage:
 *   node scripts/release.mjs patch      # Bump patch version and update changelog
 *   node scripts/release.mjs minor      # Bump minor version and update changelog
 *   node scripts/release.mjs major      # Bump major version and update changelog
 *   node scripts/release.mjs changelog  # Regenerate unreleased/current section from git log
 */

import fs from 'node:fs';
import path from 'node:path';
import { execSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);
const ROOT = path.resolve(__dirname, '..');

const VERSION_FILE = path.join(ROOT, 'VERSION');
const ROOT_PKG = path.join(ROOT, 'package.json');
const APP_PKG = path.join(ROOT, 'walmerklx-console', 'package.json');
const ADK_PYPROJECT = path.join(ROOT, 'walmerklx-agent-orchestrator', 'pyproject.toml');
const CHANGELOG_FILE = path.join(ROOT, 'CHANGELOG.md');

function parseSemver(ver) {
  const m = ver.trim().match(/^(\d+)\.(\d+)\.(\d+)$/);
  if (!m) {
    throw new Error(`Invalid SemVer version: "${ver}"`);
  }
  return [Number(m[1]), Number(m[2]), Number(m[3])];
}

function bumpSemver(ver, kind) {
  let [major, minor, patch] = parseSemver(ver);
  if (kind === 'major') return `${major + 1}.0.0`;
  if (kind === 'minor') return `${major}.${minor + 1}.0`;
  if (kind === 'patch') return `${major}.${minor}.${patch + 1}`;
  throw new Error(`Unknown bump kind: "${kind}". Use patch, minor, major, or changelog.`);
}

function updateJsonVersion(filePath, newVersion) {
  const pkg = JSON.parse(fs.readFileSync(filePath, 'utf8'));
  pkg.version = newVersion;
  fs.writeFileSync(filePath, `${JSON.stringify(pkg, null, 2)}\n`, 'utf8');
}

function updatePyprojectVersion(filePath, newVersion) {
  const content = fs.readFileSync(filePath, 'utf8');
  const updated = content.replace(/^version\s*=\s*"[^"]+"/m, `version = "${newVersion}"`);
  fs.writeFileSync(filePath, updated, 'utf8');
}

function getGitCommits() {
  try {
    const lastTag = execSync('git describe --tags --abbrev=0', {
      cwd: ROOT,
      stdio: ['ignore', 'pipe', 'ignore'],
    })
      .toString()
      .trim();
    const log = execSync(`git log ${lastTag}..HEAD --pretty=format:"- %s (%h)"`, {
      cwd: ROOT,
      stdio: ['ignore', 'pipe', 'ignore'],
    })
      .toString()
      .trim();
    return log || '- Maintenance and release updates';
  } catch {
    try {
      const log = execSync('git log -n 20 --pretty=format:"- %s (%h)"', {
        cwd: ROOT,
        stdio: ['ignore', 'pipe', 'ignore'],
      })
        .toString()
        .trim();
      return log || '- Initial baseline entry (git history not initialized)';
    } catch {
      return '- Maintenance and release updates (git history not available)';
    }
  }
}

function prependChangelog(newVersion) {
  const today = new Date().toISOString().slice(0, 10);
  const commits = getGitCommits();
  const entry = `## [${newVersion}] - ${today}\n\n### Changes\n${commits}\n\n`;

  if (!fs.existsSync(CHANGELOG_FILE)) {
    fs.writeFileSync(CHANGELOG_FILE, `# Changelog\n\n${entry}`, 'utf8');
    return;
  }

  const existing = fs.readFileSync(CHANGELOG_FILE, 'utf8');
  const marker = existing.indexOf('\n## [');
  if (marker === -1) {
    fs.writeFileSync(CHANGELOG_FILE, `${existing.trimEnd()}\n\n${entry}`, 'utf8');
    return;
  }

  const header = existing.slice(0, marker + 1);
  const rest = existing.slice(marker + 1);
  fs.writeFileSync(CHANGELOG_FILE, `${header}${entry}${rest}`, 'utf8');
}

const cmd = process.argv[2];
if (!cmd) {
  console.error('Usage: node scripts/release.mjs <patch|minor|major|changelog>');
  process.exit(1);
}

const currentVersion = fs.readFileSync(VERSION_FILE, 'utf8').trim();

if (cmd === 'changelog') {
  prependChangelog(currentVersion);
  console.log(`Updated CHANGELOG.md for version ${currentVersion}`);
  process.exit(0);
}

const nextVersion = bumpSemver(currentVersion, cmd);
fs.writeFileSync(VERSION_FILE, `${nextVersion}\n`, 'utf8');
updateJsonVersion(ROOT_PKG, nextVersion);
updateJsonVersion(APP_PKG, nextVersion);
updatePyprojectVersion(ADK_PYPROJECT, nextVersion);
prependChangelog(nextVersion);

console.log(`Released Walmerklx ${currentVersion} -> ${nextVersion}`);
console.log('Updated: VERSION, package.json, walmerklx-console/package.json, walmerklx-agent-orchestrator/pyproject.toml, CHANGELOG.md');
