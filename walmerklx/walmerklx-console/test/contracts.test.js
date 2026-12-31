import { test, describe } from 'node:test';
import assert from 'node:assert';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath } from 'node:url';

const __filename = fileURLToPath(import.meta.url);
const __dirname = path.dirname(__filename);

describe('Walmerklx Desktop Architecture & Security Rules Verification', () => {
  const rootDir = path.resolve(__dirname, '..');
  const rulesPath = path.resolve(rootDir, '..', 'rules.json');

  test('rules.json governance constraints exist and specify non-fabrication', () => {
    assert.ok(fs.existsSync(rulesPath), 'rules.json must exist');
    const rules = JSON.parse(fs.readFileSync(rulesPath, 'utf8'));

    assert.strictEqual(rules.dataIntegrityRules.absoluteProhibitionOnFakeData, true);
    const states = rules.dataIntegrityRules.mandatoryDegradationStates.allowedStates;
    assert.ok(states.some((s) => s.startsWith('EMPTY')));
    assert.ok(states.some((s) => s.startsWith('UNAVAILABLE')));
    assert.ok(states.some((s) => s.startsWith('STALE')));
    assert.ok(states.some((s) => s.startsWith('DISCONNECTED')));
    assert.ok(states.some((s) => s.startsWith('UNVERIFIED')));
  });

  test('Electron security configuration enforces context isolation and disables node integration', () => {
    const mainTsPath = path.resolve(rootDir, 'electron', 'main.ts');
    assert.ok(fs.existsSync(mainTsPath), 'electron/main.ts must exist');
    const mainContent = fs.readFileSync(mainTsPath, 'utf8');

    assert.ok(mainContent.includes('contextIsolation: true'), 'contextIsolation must be true');
    assert.ok(mainContent.includes('nodeIntegration: false'), 'nodeIntegration must be false');
    assert.ok(mainContent.includes('sandbox: true'), 'sandbox must be true');
    assert.ok(mainContent.includes('webSecurity: true'), 'webSecurity must be true');
    assert.ok(mainContent.includes('Content-Security-Policy'), 'Content-Security-Policy must be enforced');
  });

  test('Electron preload exposes safe restricted contextBridge API without leaking ipcRenderer', () => {
    const preloadTsPath = path.resolve(rootDir, 'electron', 'preload.ts');
    assert.ok(fs.existsSync(preloadTsPath), 'electron/preload.ts must exist');
    const preloadContent = fs.readFileSync(preloadTsPath, 'utf8');

    assert.ok(preloadContent.includes("contextBridge.exposeInMainWorld('walmerklxAPI'"), 'walmerklxAPI must be exposed in main world');
    assert.ok(!preloadContent.includes('window.ipcRenderer'), 'Raw ipcRenderer must never be leaked directly to window');
  });

  test('Compiled production bundle exists and is valid', () => {
    const distHtml = path.resolve(rootDir, 'dist', 'index.html');
    assert.ok(fs.existsSync(distHtml), 'dist/index.html must exist from build');
    const htmlContent = fs.readFileSync(distHtml, 'utf8');
    assert.ok(htmlContent.includes('Walmerklx'), 'HTML must contain Walmerklx title/meta');
  });

  test('All 10 required screens are implemented in source code', () => {
    const viewsDir = path.resolve(rootDir, 'src', 'views');
    const expectedViews = [
      'SystemOverviewView.tsx',
      'AgentRegistryView.tsx',
      'AgentTopologyView.tsx',
      'ConnectionManagerView.tsx',
      'SecurityPoliciesView.tsx',
      'IdentityTrustView.tsx',
      'ConfigurationCenterView.tsx',
      'AuditActivityView.tsx',
      'SystemDiagnosticsView.tsx',
      'SettingsView.tsx',
    ];

    expectedViews.forEach((viewFile) => {
      const fullPath = path.join(viewsDir, viewFile);
      assert.ok(fs.existsSync(fullPath), `${viewFile} must exist in src/views`);
    });
  });

  test('Schema-driven form engine defines authoritative Walmerklx schemas', () => {
    const schemaFile = path.resolve(rootDir, 'src', 'services', 'schemaEngine.ts');
    assert.ok(fs.existsSync(schemaFile), 'schemaEngine.ts must exist');
    const content = fs.readFileSync(schemaFile, 'utf8');

    assert.ok(content.includes('token_budget'), 'Must include token_budget schema');
    assert.ok(content.includes('soar_containment'), 'Must include soar_containment schema');
    assert.ok(content.includes('capability_issuance'), 'Must include capability_issuance schema');
    assert.ok(content.includes('dlp_redaction'), 'Must include dlp_redaction schema');
    assert.ok(content.includes('provenance_register'), 'Must include provenance_register schema');
  });

  test('Component-level skeleton loading primitives and styles are defined', () => {
    const primitivesPath = path.resolve(rootDir, 'src', 'components', 'skeletons', 'SkeletonPrimitives.tsx');
    assert.ok(fs.existsSync(primitivesPath), 'SkeletonPrimitives.tsx must exist');
    const primContent = fs.readFileSync(primitivesPath, 'utf8');

    assert.ok(primContent.includes('export const Skeleton'), 'Skeleton base primitive must be exported');
    assert.ok(primContent.includes('export const SkeletonCard'), 'SkeletonCard primitive must be exported');
    assert.ok(primContent.includes('export const SkeletonTable'), 'SkeletonTable primitive must be exported');
    assert.ok(primContent.includes('export const SkeletonList'), 'SkeletonList primitive must be exported');
    assert.ok(primContent.includes('export const SkeletonCanvas'), 'SkeletonCanvas primitive must be exported');
    assert.ok(primContent.includes('export const SkeletonDetailPanel'), 'SkeletonDetailPanel primitive must be exported');

    const cssPath = path.resolve(rootDir, 'src', 'index.css');
    const cssContent = fs.readFileSync(cssPath, 'utf8');
    assert.ok(cssContent.includes('--skeleton-base'), 'CSS must define --skeleton-base token');
    assert.ok(cssContent.includes('--skeleton-highlight'), 'CSS must define --skeleton-highlight token');
    assert.ok(cssContent.includes('skeletonShimmer'), 'CSS must define skeletonShimmer animation');
    assert.ok(cssContent.includes('prefers-reduced-motion'), 'CSS must support prefers-reduced-motion');
  });

  test('All primary views use component-level skeleton loading instead of raw text loaders', () => {
    const viewsDir = path.resolve(rootDir, 'src', 'views');
    const views = [
      'SystemOverviewView.tsx',
      'AgentRegistryView.tsx',
      'AgentTopologyView.tsx',
      'ConnectionManagerView.tsx',
      'SecurityPoliciesView.tsx',
      'IdentityTrustView.tsx',
      'ConfigurationCenterView.tsx',
      'AuditActivityView.tsx',
      'SystemDiagnosticsView.tsx',
      'SettingsView.tsx',
    ];

    views.forEach((viewFile) => {
      const content = fs.readFileSync(path.join(viewsDir, viewFile), 'utf8');
      assert.ok(
        content.includes('Skeleton') || content.includes('skeletons'),
        `${viewFile} must import or utilize Skeleton primitives`
      );
    });

    // Ensure anti-pattern raw text loaders have been replaced
    const overviewContent = fs.readFileSync(path.join(viewsDir, 'SystemOverviewView.tsx'), 'utf8');
    assert.strictEqual(overviewContent.includes('Loading cluster telemetry...'), false);

    const registryContent = fs.readFileSync(path.join(viewsDir, 'AgentRegistryView.tsx'), 'utf8');
    assert.strictEqual(registryContent.includes('Loading registered agent swarms...'), false);

    const policiesContent = fs.readFileSync(path.join(viewsDir, 'SecurityPoliciesView.tsx'), 'utf8');
    assert.strictEqual(policiesContent.includes('Querying registered tools and integrity hash manifest...'), false);
  });

  test('Liquid Glass Morphism Design System tokens and 6 surface variants are defined', () => {
    const cssPath = path.resolve(rootDir, 'src', 'index.css');
    const cssContent = fs.readFileSync(cssPath, 'utf8');

    // Surface Variants
    assert.ok(cssContent.includes('.glass-primary'), 'Must define .glass-primary (Variant 1)');
    assert.ok(cssContent.includes('.glass-secondary'), 'Must define .glass-secondary (Variant 2)');
    assert.ok(cssContent.includes('.glass-floating'), 'Must define .glass-floating (Variant 3)');
    assert.ok(cssContent.includes('.glass-interactive'), 'Must define .glass-interactive (Variant 4)');
    assert.ok(cssContent.includes('.glass-status'), 'Must define .glass-status (Variant 5)');
    assert.ok(cssContent.includes('.glass-overlay'), 'Must define .glass-overlay (Variant 6)');

    // Optical Refraction & Edge Highlight Tokens
    assert.ok(cssContent.includes('--glass-highlight'), 'Must define --glass-highlight reflective edge token');
    assert.ok(cssContent.includes('--glass-blur-sm'), 'Must define blur hierarchy tokens');
    assert.ok(cssContent.includes('--glow-ambient'), 'Must define ambient glow token');

    // Theme Palettes
    assert.ok(cssContent.includes('[data-theme="light"]'), 'Must support data-theme="light"');
    assert.ok(cssContent.includes('#EEF0F7'), 'Light theme must use #EEF0F7 background');
    assert.ok(cssContent.includes('#363851'), 'Theme must define #363851 palette');
    assert.ok(cssContent.includes('#FB2B4A'), 'Accent token must match #FB2B4A');

    // Graceful Fallback
    assert.ok(cssContent.includes('@supports not (backdrop-filter: blur(10px))'), 'Must include browser fallback for backdrop-filter');
  });

  test('Shared layout and overlay components utilize Liquid Glass surface variants', () => {
    const componentsDir = path.resolve(rootDir, 'src', 'components');

    const headerContent = fs.readFileSync(path.join(componentsDir, 'Header.tsx'), 'utf8');
    assert.ok(headerContent.includes('glass-primary'), 'Header must use glass-primary variant');
    assert.ok(headerContent.includes('glass-status'), 'Header must use glass-status variant');

    const sidebarContent = fs.readFileSync(path.join(componentsDir, 'Sidebar.tsx'), 'utf8');
    assert.ok(sidebarContent.includes('glass-primary'), 'Sidebar must use glass-primary variant');
    assert.ok(sidebarContent.includes('glass-interactive'), 'Sidebar menu must use glass-interactive variant');

    const hudContent = fs.readFileSync(path.join(componentsDir, 'ScrollStoryHUD.tsx'), 'utf8');
    assert.ok(hudContent.includes('glass-floating'), 'ScrollStoryHUD must use glass-floating variant');

    const modalContent = fs.readFileSync(path.join(componentsDir, 'ConfirmModal.tsx'), 'utf8');
    assert.ok(modalContent.includes('glass-overlay'), 'ConfirmModal must use glass-overlay variant');

    const degContent = fs.readFileSync(path.join(componentsDir, 'DegradationState.tsx'), 'utf8');
    assert.ok(degContent.includes('glass-secondary'), 'DegradationState must use glass-secondary variant');
  });

  test('Complete System Color Palette exact values match specifications for Light and Dark themes', () => {
    const cssPath = path.resolve(rootDir, 'src', 'index.css');
    const cssContent = fs.readFileSync(cssPath, 'utf8');

    // Light Theme Palette
    const lightTokens = [
      '--color-bg: #EEF0F7',
      '--color-text: #363851',
      '--color-border: #DFE2E9',
      '--color-surface: #FFFFFF',
      '--color-primary: #657691',
      '--color-primary-hover: #52647D',
      '--color-secondary: #A0ACC0',
      '--color-secondary-bg: #DFE2E9',
      '--color-accent: #FB2B4A',
      '--color-accent-hover: #E51F3D',
      '--color-text-muted: #657691',
      '--color-input-bg: #FFFFFF',
      '--color-input-border: #A0ACC0',
      '--color-sidebar-bg: #FFFFFF',
      '--color-sidebar-active: #EEF0F7',
      '--color-divider: #DFE2E9',
    ];

    lightTokens.forEach((token) => {
      assert.ok(cssContent.includes(token), `Light theme must define exact token: ${token}`);
    });

    // Dark Theme Palette
    const darkTokens = [
      '--color-bg: #363851',
      '--color-text: #EEF0F7',
      '--color-border: #657691',
      '--color-surface: #41445F',
      '--color-primary: #A0ACC0',
      '--color-primary-hover: #B8C2D2',
      '--color-secondary: #657691',
      '--color-secondary-bg: #41445F',
      '--color-accent: #FB2B4A',
      '--color-accent-hover: #FF4560',
      '--color-text-muted: #A0ACC0',
      '--color-input-bg: #41445F',
      '--color-input-border: #657691',
      '--color-sidebar-bg: #2D3048',
      '--color-sidebar-active: #41445F',
      '--color-divider: #4F526C',
    ];

    darkTokens.forEach((token) => {
      assert.ok(cssContent.includes(token), `Dark theme must define exact token: ${token}`);
    });
  });

  test('Electron client acts strictly as operator console (never a security boundary)', () => {
    const mainTsPath = path.resolve(rootDir, 'electron', 'main.ts');
    const mainContent = fs.readFileSync(mainTsPath, 'utf8');

    assert.ok(mainContent.includes('WALMERKLX_GATEWAY_URL'), 'Electron must support gateway-routed production mode');
    assert.ok(mainContent.includes('UNTRUSTED_HEADER_KEYS'), 'Electron must strip untrusted client identity headers');
    assert.ok(mainContent.includes("import * as https from 'https'"), 'Electron must support HTTPS transport for production gateway');
    assert.ok(!/GEMINI_API_KEY|GROQ_API_KEY|WALMERKLX_AUTH_SECRET/.test(mainContent), 'Electron must not embed server secrets or LLM API keys');
  });
});

