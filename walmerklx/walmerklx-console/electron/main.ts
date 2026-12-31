import { app, BrowserWindow, ipcMain, session, dialog } from 'electron';
import * as path from 'path';
import * as crypto from 'crypto';
import * as http from 'http';
import * as https from 'https';

let mainWindow: BrowserWindow | null = null;

const isSetupMode = process.argv.includes('--setup') || process.env.WALMERKLX_SETUP_MODE === '1';

// OPERATOR CONSOLE ONLY: Electron is NEVER a security boundary.
// In production, route all requests through walmerklx-gateway (WALMERKLX_GATEWAY_URL).
// All authentication, tenant isolation, and authorization happen strictly server-side.
const GATEWAY_URL = process.env.WALMERKLX_GATEWAY_URL || '';
let MESH_URL = GATEWAY_URL || process.env.WALMERKLX_MESH_URL || 'http://127.0.0.1:8002';
let PLAYGROUND_URL = GATEWAY_URL || process.env.WALMERKLX_PLAYGROUND_URL || 'http://127.0.0.1:8000';
let WS_URL = process.env.WALMERKLX_WS_URL || 'ws://127.0.0.1:8002/ws/telemetry';

const UNTRUSTED_HEADER_KEYS = new Set([
  'x-tenant-id',
  'x-user-id',
  'x-user-role',
  'x-user-roles',
  'x-user-scopes',
  'x-admin',
  'x-is-admin',
  'x-walmerklx-verified',
]);

function createTraceContext(): { traceId: string; spanId: string; traceparent: string } {
  const traceId = crypto.randomBytes(16).toString('hex');
  const spanId = crypto.randomBytes(8).toString('hex');
  return {
    traceId,
    spanId,
    traceparent: `00-${traceId}-${spanId}-01`,
  };
}

// Helper for making backend HTTP requests from main process
async function backendFetch<T = unknown>(
  baseUrl: string,
  endpoint: string,
  options: { method?: string; body?: unknown; timeoutMs?: number; headers?: Record<string, string> } = {}
): Promise<{ success: boolean; data?: T; error?: string; statusCode?: number; traceId?: string }> {
  const url = `${baseUrl}${endpoint.startsWith('/') ? endpoint : '/' + endpoint}`;
  const method = options.method || 'GET';
  const timeoutMs = options.timeoutMs || 8000;
  const trace = createTraceContext();

  return new Promise((resolve) => {
    try {
      const parsedUrl = new URL(url);
      const postData = options.body ? JSON.stringify(options.body) : null;

      const reqHeaders: Record<string, string> = {
        'Accept': 'application/json',
        'traceparent': trace.traceparent,
        'X-Trace-Id': trace.traceId,
      };
      if (options.headers) {
        for (const [key, value] of Object.entries(options.headers)) {
          if (!UNTRUSTED_HEADER_KEYS.has(key.toLowerCase())) {
            reqHeaders[key] = value;
          }
        }
      }

      if (postData) {
        reqHeaders['Content-Type'] = 'application/json';
        reqHeaders['Content-Length'] = Buffer.byteLength(postData).toString();
      }

      const transport = parsedUrl.protocol === 'https:' ? https : http;
      const req = transport.request(
        {
          hostname: parsedUrl.hostname,
          port: parsedUrl.port || (parsedUrl.protocol === 'https:' ? 443 : 80),
          path: parsedUrl.pathname + parsedUrl.search,
          method,
          headers: reqHeaders,
          timeout: timeoutMs,
        },
        (res) => {
          let responseBody = '';
          res.setEncoding('utf8');

          res.on('data', (chunk) => {
            responseBody += chunk;
          });

          res.on('end', () => {
            const statusCode = res.statusCode || 500;
            let parsed: unknown = null;
            try {
              parsed = responseBody ? JSON.parse(responseBody) : null;
            } catch {
              parsed = responseBody;
            }

            if (statusCode >= 200 && statusCode < 300) {
              resolve({ success: true, data: parsed as T, statusCode, traceId: trace.traceId });
            } else {
              const errorMsg =
                typeof parsed === 'object' && parsed !== null
                  ? (parsed as Record<string, unknown>).detail ||
                    (parsed as Record<string, unknown>).error ||
                    JSON.stringify(parsed)
                  : String(parsed || `HTTP Error ${statusCode}`);
              resolve({
                success: false,
                error: String(errorMsg),
                data: parsed as T,
                statusCode,
                traceId: trace.traceId,
              });
            }
          });
        }
      );

      req.on('timeout', () => {
        req.destroy();
        resolve({
          success: false,
          error: `Connection timed out after ${timeoutMs}ms (${url})`,
          statusCode: 504,
        });
      });

      req.on('error', (err) => {
        resolve({
          success: false,
          error: `Network error: ${err.message} (${url})`,
          statusCode: 503,
        });
      });

      if (postData) {
        req.write(postData);
      }
      req.end();
    } catch (e: unknown) {
      resolve({
        success: false,
        error: `Invalid request: ${(e as Error).message}`,
        statusCode: 400,
      });
    }
  });
}

function createWindow() {
  mainWindow = new BrowserWindow({
    width: isSetupMode ? 1080 : 1440,
    height: isSetupMode ? 820 : 960,
    minWidth: isSetupMode ? 900 : 1100,
    minHeight: isSetupMode ? 660 : 720,
    backgroundColor: '#07090e',
    title: isSetupMode
      ? 'Walmerklx Setup & Initialization Wizard'
      : 'Walmerklx — Cryptographic Security Framework for AI Agents',
    webPreferences: {
      preload: path.join(__dirname, 'preload.js'),
      contextIsolation: true,
      nodeIntegration: false,
      sandbox: true,
      webSecurity: true,
    },
    autoHideMenuBar: true,
    show: false,
  });

  mainWindow.once('ready-to-show', () => {
    mainWindow?.show();
  });

  // Block arbitrary window opening and external navigations
  mainWindow.webContents.setWindowOpenHandler(() => ({ action: 'deny' }));
  mainWindow.webContents.on('will-navigate', (event, navigationUrl) => {
    const parsed = new URL(navigationUrl);
    if (parsed.origin !== 'http://localhost:5173' && parsed.origin !== 'http://127.0.0.1:5173') {
      event.preventDefault();
    }
  });

  // Strict Content Security Policy
  session.defaultSession.webRequest.onHeadersReceived((details, callback) => {
    callback({
      responseHeaders: {
        ...details.responseHeaders,
        'Content-Security-Policy': [
          "default-src 'self'; " +
          "script-src 'self' 'unsafe-inline'; " +
          "style-src 'self' 'unsafe-inline' https://fonts.googleapis.com; " +
          "font-src 'self' https://fonts.gstatic.com data:; " +
          "img-src 'self' data: https:; " +
          "connect-src 'self' http://127.0.0.1:8100 http://localhost:8100 http://127.0.0.1:8002 http://127.0.0.1:8000 http://localhost:8002 http://localhost:8000 ws://127.0.0.1:8002 ws://localhost:8002 https: wss:;"
        ],
      },
    });
  });

  // Load Vite dev server if running, or load local build
  const setupParam = isSetupMode ? '?mode=setup' : '';
  const devUrl = `http://localhost:5173${setupParam}`;
  http.get('http://localhost:5173', () => {
    mainWindow?.loadURL(devUrl);
  }).on('error', () => {
    const prodPath = path.join(__dirname, '../dist/index.html');
    mainWindow?.loadFile(prodPath, isSetupMode ? { query: { mode: 'setup' } } : undefined);
  });

  mainWindow.on('closed', () => {
    mainWindow = null;
  });
}

// ---------------------------------------------------------------------------
// IPC Registration
// ---------------------------------------------------------------------------
function registerIpcHandlers() {
  // App metadata & Setup state
  ipcMain.handle('app:getVersion', () => app.getVersion());
  ipcMain.handle('app:isSetupMode', () => isSetupMode);
  ipcMain.handle('app:selectDirectory', async (_event, defaultPath?: string) => {
    if (!mainWindow) return { success: false, error: 'No active window' };
    const result = await dialog.showOpenDialog(mainWindow, {
      properties: ['openDirectory', 'createDirectory'],
      defaultPath: defaultPath || 'O:\\PROJECTS\\Walmerklx',
      title: 'Select Walmerklx Workspace Directory',
    });
    if (result.canceled || result.filePaths.length === 0) {
      return { success: false, error: 'Selection canceled' };
    }
    return { success: true, data: result.filePaths[0] };
  });
  ipcMain.handle('app:finishSetup', (_event, _config?: unknown) => {
    if (mainWindow) {
      mainWindow.setTitle('Walmerklx — Cryptographic Security Framework for AI Agents');
      mainWindow.setSize(1440, 960);
      mainWindow.center();
    }
    return { success: true };
  });

  ipcMain.handle('app:getBackendUrls', () => ({
    meshUrl: MESH_URL,
    playgroundUrl: PLAYGROUND_URL,
    wsUrl: WS_URL,
  }));
  ipcMain.handle('app:setBackendUrls', (_event, urls: { meshUrl?: string; playgroundUrl?: string; wsUrl?: string }) => {
    if (urls.meshUrl) MESH_URL = urls.meshUrl;
    if (urls.playgroundUrl) PLAYGROUND_URL = urls.playgroundUrl;
    if (urls.wsUrl) WS_URL = urls.wsUrl;
    return { success: true, data: { meshUrl: MESH_URL, playgroundUrl: PLAYGROUND_URL, wsUrl: WS_URL } };
  });

  // System Health & Diagnostics
  ipcMain.handle('api:getHealth', () => backendFetch(MESH_URL, '/health'));
  ipcMain.handle('api:getSystemStatus', () => backendFetch(MESH_URL, '/api/system/status'));

  // Agents & Swarms
  ipcMain.handle('api:getAgents', async () => {
    // Primary source: ADK Playground registry (returns all 8 swarms & 80 subagents)
    const adkRes = await backendFetch(PLAYGROUND_URL, '/api/agents');
    if (adkRes.success) return adkRes;
    // Fallback source: Mesh swarms API
    return backendFetch(MESH_URL, '/api/mesh/swarms');
  });

  ipcMain.handle('api:getSwarms', () => backendFetch(MESH_URL, '/api/mesh/swarms'));
  ipcMain.handle('api:getTrustMatrix', () => backendFetch(MESH_URL, '/api/trust-matrix'));
  ipcMain.handle('api:getAgentTrust', (_event, agentId: string) => backendFetch(MESH_URL, `/api/trust/${encodeURIComponent(agentId)}`));

  // Policy & Tools
  ipcMain.handle('api:getToolRegistry', () => backendFetch(MESH_URL, '/api/policy/tool-registry'));
  ipcMain.handle('api:evaluatePolicy', (_event, payload: unknown) =>
    backendFetch(MESH_URL, '/api/policy/evaluate', { method: 'POST', body: payload })
  );

  // Gateways, Token Limits & Circuit Breakers
  ipcMain.handle('api:getTokenBudget', (_event, agentId: string) =>
    backendFetch(MESH_URL, `/api/mesh/token-budget/${encodeURIComponent(agentId)}`)
  );
  ipcMain.handle('api:updateTokenBudget', (_event, agentId: string, budget: unknown) =>
    backendFetch(MESH_URL, `/api/mesh/token-budget/${encodeURIComponent(agentId)}`, { method: 'POST', body: budget })
  );
  ipcMain.handle('api:getCircuitBreakers', () => backendFetch(MESH_URL, '/api/mesh/circuit-breakers'));
  ipcMain.handle('api:resetCircuitBreaker', (_event, agentId: string) =>
    backendFetch(MESH_URL, `/api/mesh/circuit-breakers/reset/${encodeURIComponent(agentId)}`, { method: 'POST' })
  );
  ipcMain.handle('api:getShadowAgents', () => backendFetch(MESH_URL, '/api/mesh/shadow-agents'));
  ipcMain.handle('api:clearShadowAgents', () => backendFetch(MESH_URL, '/api/mesh/shadow-agents/clear', { method: 'POST' }));

  // SOAR
  ipcMain.handle('api:getQuarantined', () => backendFetch(MESH_URL, '/api/soar/quarantined'));
  ipcMain.handle('api:quarantineAgent', (_event, agentId: string, reason?: string) =>
    backendFetch(MESH_URL, '/api/soar/quarantine', { method: 'POST', body: { agent_id: agentId, reason: reason || 'Administrative containment from Desktop Console' } })
  );
  ipcMain.handle('api:releaseAgent', (_event, agentId: string) =>
    backendFetch(MESH_URL, '/api/soar/release', { method: 'POST', body: { agent_id: agentId } })
  );
  ipcMain.handle('api:executeSoar', (_event, payload: unknown) =>
    backendFetch(MESH_URL, '/api/soar/execute', { method: 'POST', body: payload })
  );

  // DLP Scanner
  ipcMain.handle('api:scanDlp', (_event, text: string, secrecyLevel?: string) =>
    backendFetch(MESH_URL, '/api/mesh/dlp/scan', { method: 'POST', body: { text, secrecy_level: secrecyLevel || 'INTERNAL' } })
  );
  ipcMain.handle('api:redactDlp', (_event, text: string, secrecyLevel?: string) =>
    backendFetch(MESH_URL, '/api/mesh/dlp/redact', { method: 'POST', body: { text, secrecy_level: secrecyLevel || 'INTERNAL' } })
  );

  // Capability
  ipcMain.handle('api:issueCapability', (_event, payload: unknown) =>
    backendFetch(MESH_URL, '/api/capability/issue', { method: 'POST', body: payload })
  );
  ipcMain.handle('api:verifyCapability', (_event, signedCap: unknown) =>
    backendFetch(MESH_URL, '/api/capability/verify', { method: 'POST', body: { signed_cap: signedCap } })
  );
  ipcMain.handle('api:revokeCapability', (_event, payload: unknown) =>
    backendFetch(MESH_URL, '/api/capability/revoke', { method: 'POST', body: payload })
  );
  ipcMain.handle('api:delegateCapability', (_event, payload: unknown) =>
    backendFetch(MESH_URL, '/api/capability/delegate', { method: 'POST', body: payload })
  );
  ipcMain.handle('api:verifyCapabilityZK', (_event, zkToken: string) =>
    backendFetch(MESH_URL, '/api/capability/verify-zk', { method: 'POST', body: { zk_token: zkToken } })
  );

  // Interception & Connections
  ipcMain.handle('api:interceptRequest', (_event, req: unknown) =>
    backendFetch(MESH_URL, '/intercept', { method: 'POST', body: req, timeoutMs: 15000 })
  );
  ipcMain.handle('api:runProtectedScenario', (_event, body: unknown) =>
    backendFetch(MESH_URL, '/run', { method: 'POST', body, timeoutMs: 20000 })
  );

  // Merkle DAG & Ledger
  ipcMain.handle('api:getDagEvents', (_event, params?: { limit?: number; offset?: number; agent_id?: string; event_type?: string }) => {
    let query = '';
    if (params) {
      const q = new URLSearchParams();
      if (params.limit) q.set('limit', String(params.limit));
      if (params.offset) q.set('offset', String(params.offset));
      if (params.agent_id) q.set('agent_id', params.agent_id);
      if (params.event_type) q.set('event_type', params.event_type);
      query = `?${q.toString()}`;
    }
    return backendFetch(MESH_URL, `/api/dag/events${query}`);
  });
  ipcMain.handle('api:verifyDag', () => backendFetch(MESH_URL, '/dag/verify'));
  ipcMain.handle('api:traceRequest', (_event, requestId: string) =>
    backendFetch(MESH_URL, `/dag/trace/${encodeURIComponent(requestId)}`)
  );
  ipcMain.handle('api:getMerkleProof', (_event, nodeId: string) =>
    backendFetch(MESH_URL, `/api/dag/merkle-proof/${encodeURIComponent(nodeId)}`)
  );
  ipcMain.handle('api:exportAuditLogs', (_event, format?: string) =>
    backendFetch(MESH_URL, `/api/flight-recorder/export?format=${encodeURIComponent(format || 'json')}`)
  );

  // Attacks
  ipcMain.handle('api:getAttacks', () => backendFetch(MESH_URL, '/api/attacks'));
  ipcMain.handle('api:simulateAttack', (_event, payload: unknown) =>
    backendFetch(MESH_URL, '/api/attacks/simulate', { method: 'POST', body: payload, timeoutMs: 15000 })
  );

  // Provenance
  ipcMain.handle('api:getAgentProvenance', (_event, agentId: string) =>
    backendFetch(MESH_URL, `/api/provenance/agent/${encodeURIComponent(agentId)}`)
  );
  ipcMain.handle('api:getProvenanceLineage', (_event, provId: string) =>
    backendFetch(MESH_URL, `/api/provenance/lineage/${encodeURIComponent(provId)}`)
  );
  ipcMain.handle('api:taintProvenanceNode', (_event, provId: string) =>
    backendFetch(MESH_URL, `/api/provenance/taint/${encodeURIComponent(provId)}`, { method: 'POST' })
  );
}

app.whenReady().then(() => {
  registerIpcHandlers();
  createWindow();

  app.on('activate', () => {
    if (BrowserWindow.getAllWindows().length === 0) createWindow();
  });
});

app.on('window-all-closed', () => {
  if (process.platform !== 'darwin') app.quit();
});
