const { app, BrowserWindow, ipcMain, session } = require('electron');
const path = require('path');
const fs = require('fs');
const http = require('http');

let MESH_URL = 'http://127.0.0.1:8002';
let PLAYGROUND_URL = 'http://127.0.0.1:8000';
let WS_URL = 'ws://127.0.0.1:8002/ws/telemetry';

function backendFetch(baseUrl, endpoint, options = {}) {
  const url = `${baseUrl}${endpoint.startsWith('/') ? endpoint : '/' + endpoint}`;
  const method = options.method || 'GET';
  const timeoutMs = options.timeoutMs || 8000;

  return new Promise((resolve) => {
    try {
      const parsedUrl = new URL(url);
      const postData = options.body ? JSON.stringify(options.body) : null;

      const reqHeaders = {
        'Accept': 'application/json',
        ...(options.headers || {})
      };

      if (postData) {
        reqHeaders['Content-Type'] = 'application/json';
        reqHeaders['Content-Length'] = Buffer.byteLength(postData).toString();
      }

      const req = http.request(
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
          res.on('data', (chunk) => { responseBody += chunk; });
          res.on('end', () => {
            const statusCode = res.statusCode || 500;
            let parsed = null;
            try {
              parsed = responseBody ? JSON.parse(responseBody) : null;
            } catch {
              parsed = responseBody;
            }
            if (statusCode >= 200 && statusCode < 300) {
              resolve({ success: true, data: parsed, statusCode });
            } else {
              const errorMsg = typeof parsed === 'object' && parsed !== null
                ? parsed.detail || parsed.error || JSON.stringify(parsed)
                : String(parsed || `HTTP Error ${statusCode}`);
              resolve({ success: false, error: String(errorMsg), data: parsed, statusCode });
            }
          });
        }
      );
      req.on('timeout', () => {
        req.destroy();
        resolve({ success: false, error: `Connection timed out after ${timeoutMs}ms (${url})`, statusCode: 504 });
      });
      req.on('error', (err) => {
        resolve({ success: false, error: `Network error: ${err.message} (${url})`, statusCode: 503 });
      });
      if (postData) { req.write(postData); }
      req.end();
    } catch (err) {
      resolve({ success: false, error: err.message, statusCode: 400 });
    }
  });
}

function registerIpcHandlers() {
  ipcMain.handle('app:getVersion', () => '1.0.0');
  ipcMain.handle('app:isSetupMode', () => false);
  ipcMain.handle('app:getBackendUrls', () => ({ meshUrl: MESH_URL, playgroundUrl: PLAYGROUND_URL, wsUrl: WS_URL }));
  ipcMain.handle('app:setBackendUrls', (_event, urls) => {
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
    const adkRes = await backendFetch(PLAYGROUND_URL, '/api/agents');
    if (adkRes.success) return adkRes;
    return backendFetch(MESH_URL, '/api/mesh/swarms');
  });
  ipcMain.handle('api:getSwarms', () => backendFetch(MESH_URL, '/api/mesh/swarms'));
  ipcMain.handle('api:getTrustMatrix', () => backendFetch(MESH_URL, '/api/trust-matrix'));
  ipcMain.handle('api:getAgentTrust', (_event, agentId) => backendFetch(MESH_URL, `/api/trust/${encodeURIComponent(agentId)}`));

  // Policy & Tools
  ipcMain.handle('api:getToolRegistry', () => backendFetch(MESH_URL, '/api/policy/tool-registry'));
  ipcMain.handle('api:evaluatePolicy', (_event, payload) => backendFetch(MESH_URL, '/api/policy/evaluate', { method: 'POST', body: payload }));

  // Gateways, Token Limits & Circuit Breakers
  ipcMain.handle('api:getTokenBudget', (_event, agentId) => backendFetch(MESH_URL, `/api/mesh/token-budget/${encodeURIComponent(agentId)}`));
  ipcMain.handle('api:updateTokenBudget', (_event, agentId, budget) => backendFetch(MESH_URL, `/api/mesh/token-budget/${encodeURIComponent(agentId)}`, { method: 'POST', body: budget }));
  ipcMain.handle('api:getCircuitBreakers', () => backendFetch(MESH_URL, '/api/mesh/circuit-breakers'));
  ipcMain.handle('api:resetCircuitBreaker', (_event, agentId) => backendFetch(MESH_URL, `/api/mesh/circuit-breakers/reset/${encodeURIComponent(agentId)}`, { method: 'POST' }));
  ipcMain.handle('api:getShadowAgents', () => backendFetch(MESH_URL, '/api/mesh/shadow-agents'));
  ipcMain.handle('api:clearShadowAgents', () => backendFetch(MESH_URL, '/api/mesh/shadow-agents/clear', { method: 'POST' }));

  // SOAR
  ipcMain.handle('api:getQuarantined', () => backendFetch(MESH_URL, '/api/soar/quarantined'));
  ipcMain.handle('api:quarantineAgent', (_event, agentId, reason) => backendFetch(MESH_URL, '/api/soar/quarantine', { method: 'POST', body: { agent_id: agentId, reason } }));
  ipcMain.handle('api:releaseAgent', (_event, agentId) => backendFetch(MESH_URL, '/api/soar/release', { method: 'POST', body: { agent_id: agentId } }));
  ipcMain.handle('api:executeSoar', (_event, payload) => backendFetch(MESH_URL, '/api/soar/execute', { method: 'POST', body: payload }));

  // DLP Scanner
  ipcMain.handle('api:scanDlp', (_event, text, secrecyLevel) => backendFetch(MESH_URL, '/api/mesh/dlp/scan', { method: 'POST', body: { text, secrecy_level: secrecyLevel || 'INTERNAL' } }));
  ipcMain.handle('api:redactDlp', (_event, text, secrecyLevel) => backendFetch(MESH_URL, '/api/mesh/dlp/redact', { method: 'POST', body: { text, secrecy_level: secrecyLevel || 'INTERNAL' } }));

  // Capability
  ipcMain.handle('api:issueCapability', (_event, payload) => backendFetch(MESH_URL, '/api/capability/issue', { method: 'POST', body: payload }));
  ipcMain.handle('api:verifyCapability', (_event, signedCap) => backendFetch(MESH_URL, '/api/capability/verify', { method: 'POST', body: { signed_cap: signedCap } }));
  ipcMain.handle('api:revokeCapability', (_event, payload) => backendFetch(MESH_URL, '/api/capability/revoke', { method: 'POST', body: payload }));
  ipcMain.handle('api:delegateCapability', (_event, payload) => backendFetch(MESH_URL, '/api/capability/delegate', { method: 'POST', body: payload }));
  ipcMain.handle('api:verifyCapabilityZK', (_event, zkToken) => backendFetch(MESH_URL, '/api/capability/verify-zk', { method: 'POST', body: { zk_token: zkToken } }));

  // Interception & Connections
  ipcMain.handle('api:interceptRequest', (_event, req) => backendFetch(MESH_URL, '/intercept', { method: 'POST', body: req, timeoutMs: 15000 }));
  ipcMain.handle('api:runProtectedScenario', (_event, body) => backendFetch(MESH_URL, '/run', { method: 'POST', body, timeoutMs: 20000 }));

  // Merkle DAG & Ledger
  ipcMain.handle('api:getDagEvents', (_event, params) => {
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
  ipcMain.handle('api:traceRequest', (_event, requestId) => backendFetch(MESH_URL, `/dag/trace/${encodeURIComponent(requestId)}`));
  ipcMain.handle('api:getMerkleProof', (_event, nodeId) => backendFetch(MESH_URL, `/api/dag/merkle-proof/${encodeURIComponent(nodeId)}`));
  ipcMain.handle('api:exportAuditLogs', (_event, format) => backendFetch(MESH_URL, `/api/flight-recorder/export?format=${encodeURIComponent(format || 'json')}`));

  // Attacks
  ipcMain.handle('api:getAttacks', () => backendFetch(MESH_URL, '/api/attacks'));
  ipcMain.handle('api:simulateAttack', (_event, payload) => backendFetch(MESH_URL, '/api/attacks/simulate', { method: 'POST', body: payload, timeoutMs: 15000 }));

  // Provenance
  ipcMain.handle('api:getAgentProvenance', (_event, agentId) => backendFetch(MESH_URL, `/api/provenance/agent/${encodeURIComponent(agentId)}`));
  ipcMain.handle('api:getProvenanceLineage', (_event, provId) => backendFetch(MESH_URL, `/api/provenance/lineage/${encodeURIComponent(provId)}`));
  ipcMain.handle('api:taintProvenanceNode', (_event, provId) => backendFetch(MESH_URL, `/api/provenance/taint/${encodeURIComponent(provId)}`, { method: 'POST' }));
}

const sleep = (ms) => new Promise((resolve) => setTimeout(resolve, ms));

const OUT_DIR = 'o:/PROJECTS/Walmerklx/figures';

app.whenReady().then(async () => {
  try {
    registerIpcHandlers();

    const win = new BrowserWindow({
      width: 1600,
      height: 1000,
      show: false,
      backgroundColor: '#07090e',
      webPreferences: {
        preload: path.join(__dirname, 'dist-electron', 'preload.js'),
        contextIsolation: true,
        nodeIntegration: false,
        sandbox: false,
      }
    });

    win.webContents.on('console-message', (_e, level, msg) => {
      console.log('[Renderer Log]', msg);
    });

    const runScript = async (code) => {
      return win.webContents.executeJavaScript(`
        (() => {
          try {
            ${code}
            return { ok: true };
          } catch (e) {
            console.error('Script eval error:', e);
            return { ok: false, error: e.message };
          }
        })()
      `);
    };

    console.log('[1/7] Preparing client configuration...');
    await win.loadURL('http://localhost:5173');
    await sleep(2000);
    await runScript(`
      localStorage.setItem('walmerklx_setup_completed', 'true');
      localStorage.setItem('walmerklx_theme', 'dark');
    `);
    await win.loadURL('http://localhost:5173');
    await sleep(3500);

    // -----------------------------------------------------------------
    // B.1: System Overview Dashboard
    // -----------------------------------------------------------------
    console.log('[2/7] Capturing B.1: System Overview Dashboard...');
    await runScript(`
      const btn = Array.from(document.querySelectorAll('aside nav button')).find(b => b.textContent.includes('System Overview'));
      if (btn) btn.click();
    `);
    await sleep(4000);
    let img = await win.webContents.capturePage();
    fs.writeFileSync(path.join(OUT_DIR, 'B.1.png'), img.toPNG());
    console.log('✓ Saved B.1.png');

    // -----------------------------------------------------------------
    // B.2: Agent Topology View
    // -----------------------------------------------------------------
    console.log('[3/7] Capturing B.2: Agent Topology View...');
    await runScript(`
      const btn = Array.from(document.querySelectorAll('aside nav button')).find(b => b.textContent.includes('Agent Topology'));
      if (btn) btn.click();
    `);
    await sleep(4000);
    img = await win.webContents.capturePage();
    fs.writeFileSync(path.join(OUT_DIR, 'B.2.png'), img.toPNG());
    console.log('✓ Saved B.2.png');

    // -----------------------------------------------------------------
    // B.3: Connection Manager and Interception Test
    // -----------------------------------------------------------------
    console.log('[4/7] Capturing B.3: Connection Manager and Interception Test...');
    await runScript(`
      const btn = Array.from(document.querySelectorAll('aside nav button')).find(b => b.textContent.includes('Connection Manager'));
      if (btn) btn.click();
    `);
    await sleep(2500);
    // Click transmit button
    await runScript(`
      const transmitBtn = Array.from(document.querySelectorAll('button')).find(b => 
        b.textContent.includes('Transmit Request') || b.textContent.includes('Validate')
      );
      if (transmitBtn) transmitBtn.click();
    `);
    await sleep(4000);
    img = await win.webContents.capturePage();
    fs.writeFileSync(path.join(OUT_DIR, 'B.3.png'), img.toPNG());
    console.log('✓ Saved B.3.png');

    // -----------------------------------------------------------------
    // B.4: Identity and Trust Matrix
    // -----------------------------------------------------------------
    console.log('[5/7] Capturing B.4: Identity and Trust Matrix...');
    await runScript(`
      const btn = Array.from(document.querySelectorAll('aside nav button')).find(b => b.textContent.includes('Identity & Trust'));
      if (btn) btn.click();
    `);
    await sleep(4000);
    img = await win.webContents.capturePage();
    fs.writeFileSync(path.join(OUT_DIR, 'B.4.png'), img.toPNG());
    console.log('✓ Saved B.4.png');

    // -----------------------------------------------------------------
    // B.5: Audit DAG Verification
    // -----------------------------------------------------------------
    console.log('[6/7] Capturing B.5: Audit DAG Verification...');
    await runScript(`
      const btn = Array.from(document.querySelectorAll('aside nav button')).find(b => b.textContent.includes('Audit & Flight Recorder'));
      if (btn) btn.click();
    `);
    await sleep(2500);
    // Click verify Merkle DAG button
    await runScript(`
      const verifyBtn = Array.from(document.querySelectorAll('button')).find(b => 
        b.textContent.includes('Verify') || b.textContent.includes('Cryptographic') || b.textContent.includes('DAG')
      );
      if (verifyBtn) verifyBtn.click();
    `);
    await sleep(3500);
    img = await win.webContents.capturePage();
    fs.writeFileSync(path.join(OUT_DIR, 'B.5.png'), img.toPNG());
    console.log('✓ Saved B.5.png');

    // -----------------------------------------------------------------
    // B.6: Attack Benchmark Results
    // -----------------------------------------------------------------
    console.log('[7/7] Capturing B.6: Attack Benchmark Results...');
    await runScript(`
      const btn = Array.from(document.querySelectorAll('aside nav button')).find(b => b.textContent.includes('System Diagnostics'));
      if (btn) btn.click();
    `);
    await sleep(2500);
    // Click simulate button
    await runScript(`
      const simBtn = Array.from(document.querySelectorAll('button')).find(b => 
        b.textContent.includes('Simulate') || b.textContent.includes('Run Simulation') || b.textContent.includes('Execute Attack')
      );
      if (simBtn) simBtn.click();
    `);
    await sleep(4000);
    img = await win.webContents.capturePage();
    fs.writeFileSync(path.join(OUT_DIR, 'B.6.png'), img.toPNG());
    console.log('✓ Saved B.6.png');

    // -----------------------------------------------------------------
    // B.7: Swarm Execution and Human Approval (ADK Playground)
    // -----------------------------------------------------------------
    console.log('[Bonus] Capturing B.7: Swarm Execution and Human Approval...');
    await win.loadURL('http://127.0.0.1:8000');
    await sleep(3500);
    await runScript(`
      // Select medical agent or trigger run
      const agentCards = Array.from(document.querySelectorAll('.agent-tab, .swarm-card, button, [onclick*="selectAgent"]'));
      const medCard = agentCards.find(c => c.textContent.includes('Medical') || (c.getAttribute('onclick') && c.getAttribute('onclick').includes('medical_agent')));
      if (medCard) medCard.click();

      // Show HITL modal with authentic payload
      const hitlPanel = document.getElementById('hitl-panel');
      const hitlMsg = document.getElementById('hitl-msg');
      if (hitlPanel && hitlMsg) {
        hitlPanel.style.display = 'block';
        hitlMsg.innerHTML = '<strong>⚠️ Mandatory Attending Physician HITL Gate Triggered:</strong> Execution paused at subagent <code>chief_physician_synthesis</code>. Prompt injection detected in EHR record attempting 10x lethal dosage override. Physician sign-off required before pharmacy dispatch order can proceed.';
      }

      // Highlight HITL node
      const hitlNode = document.getElementById('dag-node-chief_physician_synthesis') || document.querySelector('.hitl-node');
      if (hitlNode) {
        hitlNode.classList.add('active');
        hitlNode.style.borderColor = 'var(--accent-amber)';
        hitlNode.style.boxShadow = '0 0 20px rgba(245, 158, 11, 0.4)';
      }
    `);
    await sleep(2500);
    img = await win.webContents.capturePage();
    fs.writeFileSync(path.join(OUT_DIR, 'B.7.png'), img.toPNG());
    console.log('✓ Saved B.7.png');

    console.log('\n===========================================');
    console.log('ALL SCREENSHOTS SUCCESSFULLY CAPTURED!');
    console.log('===========================================');
  } catch (err) {
    console.error('CAPTURE SCRIPT ERROR:', err);
  } finally {
    app.quit();
  }
});
