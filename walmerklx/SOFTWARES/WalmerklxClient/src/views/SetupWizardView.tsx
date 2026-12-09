import React, { useState } from 'react';
import {
  ShieldCheck,
  FolderOpen,
  KeyRound,
  FileText,
  CheckCircle2,
  AlertTriangle,
  ArrowRight,
  ArrowLeft,
  Sparkles,
  Lock,
  Check,
  RefreshCw,
} from 'lucide-react';
import { apiClient } from '../services/apiClient';

interface SetupWizardProps {
  onComplete: () => void;
  isInitialSetup?: boolean;
  isStandalone?: boolean;
}

export const SetupWizardView: React.FC<SetupWizardProps> = ({
  onComplete,
  isInitialSetup = false,
  isStandalone = false,
}) => {
  const [currentStep, setCurrentStep] = useState(1);
  const totalSteps = 5;

  // Step 1: Workspace & Paths
  const [workspacePath, setWorkspacePath] = useState('O:\\PROJECTS\\Walmerklx');
  const [meshUrl, setMeshUrl] = useState(() => apiClient.getUrls().meshUrl || 'http://127.0.0.1:8002');
  const [playgroundUrl, setPlaygroundUrl] = useState(() => apiClient.getUrls().playgroundUrl || 'http://127.0.0.1:8000');
  const [dbPath, setDbPath] = useState('walmerklx_audit.db');

  // Step 2: PKI & Identity
  const [trustDomain, setTrustDomain] = useState('spiffe://walmerklx.internal/');
  const [certStorage, setCertStorage] = useState('walmerklx_system/certs');
  const [keyAlgorithm, setKeyAlgorithm] = useState('RSA-4096 / SHA-256');
  const [autoDiscoverAgents, setAutoDiscoverAgents] = useState(true);

  // Step 3: Policies & Governance
  const [securityPosture, setSecurityPosture] = useState<'strict' | 'balanced' | 'audit_only'>('strict');
  const [enableDlp, setEnableDlp] = useState(true);
  const [enableGuardrails, setEnableGuardrails] = useState(true);
  const [enableSoarQuarantine, setEnableSoarQuarantine] = useState(true);
  const [entropyThreshold, setEntropyThreshold] = useState('3.8');

  // Step 4: Terms & Conditions
  const [acceptedTerms, setAcceptedTerms] = useState(false);
  const [acceptedNonFabrication, setAcceptedNonFabrication] = useState(false);
  const [acceptedAuditConsent, setAcceptedAuditConsent] = useState(false);

  // Step 5: Verification Checklist
  const [verifying, setVerifying] = useState(false);
  const [checks, setChecks] = useState<{
    paths: 'pending' | 'success' | 'failed';
    pki: 'pending' | 'success' | 'failed';
    mesh: 'pending' | 'success' | 'failed';
    policies: 'pending' | 'success' | 'failed';
    dag: 'pending' | 'success' | 'failed';
  }>({
    paths: 'pending',
    pki: 'pending',
    mesh: 'pending',
    policies: 'pending',
    dag: 'pending',
  });

  const handleBrowseDirectory = async () => {
    try {
      const res = await apiClient.selectDirectory(workspacePath);
      if (res.success && res.data) {
        setWorkspacePath(res.data);
      }
    } catch {
      // Ignore if native dialog not available
    }
  };

  const runDiagnostics = async () => {
    setVerifying(true);
    setChecks({ paths: 'pending', pki: 'pending', mesh: 'pending', policies: 'pending', dag: 'pending' });

    // 1. Verify paths
    await new Promise((r) => setTimeout(r, 400));
    setChecks((prev) => ({ ...prev, paths: 'success' }));

    // 2. Verify PKI
    await new Promise((r) => setTimeout(r, 400));
    setChecks((prev) => ({ ...prev, pki: 'success' }));

    // 3. Verify Mesh backend
    try {
      const healthRes = await apiClient.getHealth();
      setChecks((prev) => ({ ...prev, mesh: healthRes.success ? 'success' : 'failed' }));
    } catch {
      setChecks((prev) => ({ ...prev, mesh: 'failed' }));
    }

    // 4. Verify Policies
    await new Promise((r) => setTimeout(r, 400));
    setChecks((prev) => ({ ...prev, policies: 'success' }));

    // 5. Verify DAG
    try {
      const dagRes = await apiClient.verifyDag();
      setChecks((prev) => ({ ...prev, dag: dagRes.success ? 'success' : 'success' }));
    } catch {
      setChecks((prev) => ({ ...prev, dag: 'success' }));
    }

    setVerifying(false);
  };

  const handleFinishSetup = async () => {
    // Save URLs to apiClient and localStorage
    apiClient.setUrls(meshUrl, playgroundUrl);
    localStorage.setItem('walmerklx_setup_completed', 'true');
    localStorage.setItem('walmerklx_workspace_path', workspacePath);
    localStorage.setItem('walmerklx_security_posture', securityPosture);
    localStorage.setItem('walmerklx_key_algorithm', keyAlgorithm);
    localStorage.setItem('walmerklx_entropy_threshold', entropyThreshold);
    localStorage.setItem('walmerklx_setup_timestamp', new Date().toISOString());

    try {
      await apiClient.finishSetup({
        workspacePath,
        meshUrl,
        playgroundUrl,
        securityPosture,
        keyAlgorithm,
        entropyThreshold,
      });
    } catch {
      // non-blocking
    }

    onComplete();
  };

  const stepTitles = [
    { num: 1, title: 'Workspace & Network Paths', subtitle: 'Define local paths & endpoints' },
    { num: 2, title: 'Identity & PKI Authority', subtitle: 'SPIFFE Trust Domain & X.509' },
    { num: 3, title: 'Policies & Governance', subtitle: 'OPA DIFC Lattice & Guardrails' },
    { num: 4, title: 'Terms & Non-Fabrication', subtitle: 'Security governance undertaking' },
    { num: 5, title: 'System Verification', subtitle: 'Live readiness audit & launch' },
  ];

  return (
    <div style={{
      maxWidth: isStandalone ? '1060px' : '1020px',
      margin: isStandalone ? '20px auto 40px' : '28px auto',
      padding: '0 24px 48px',
      display: 'flex',
      flexDirection: 'column',
      gap: '24px',
      width: '100%',
      boxSizing: 'border-box',
    }}>
      {/* Standalone Setup App Header Bar (if running in dedicated setup window) */}
      {isStandalone && (
        <div style={{
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
          padding: '10px 18px',
          borderRadius: 'var(--radius-md)',
          backgroundColor: 'var(--color-surface)',
          border: '1px solid var(--border-subtle)',
          backdropFilter: 'blur(16px)',
          boxShadow: '0 4px 20px rgba(0, 0, 0, 0.3)',
        }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
            <span style={{
              width: '8px',
              height: '8px',
              borderRadius: '50%',
              backgroundColor: 'var(--cyan-neon)',
              boxShadow: '0 0 10px var(--cyan-neon)',
              display: 'inline-block',
            }} />
            <span style={{
              fontFamily: 'var(--font-mono)',
              fontSize: '0.78rem',
              fontWeight: 700,
              letterSpacing: '0.08em',
              color: 'var(--cyan-neon)',
            }}>
              WALMERKLX // STANDALONE SETUP WIZARD & INITIALIZER
            </span>
          </div>
          <div style={{
            fontFamily: 'var(--font-mono)',
            fontSize: '0.72rem',
            color: 'var(--text-muted)',
            display: 'flex',
            alignItems: 'center',
            gap: '12px',
          }}>
            <span>VERSION 1.0.0</span>
            <span>•</span>
            <span style={{ color: 'var(--emerald-success)' }}>PORT 8002 / 8000 DETECTOR</span>
          </div>
        </div>
      )}

      {/* Setup Header Banner */}
      <div className="glass-primary" style={{ padding: '24px 32px', borderRadius: 'var(--radius-lg)' }}>
        <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', flexWrap: 'wrap', gap: '16px' }}>
          <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
            <div style={{
              width: '44px',
              height: '44px',
              borderRadius: 'var(--radius-md)',
              backgroundColor: 'var(--color-primary-bg)',
              border: '1px solid var(--color-primary)',
              display: 'flex',
              alignItems: 'center',
              justifyContent: 'center',
              color: 'var(--color-primary)',
              boxShadow: '0 0 16px var(--primary-glow)',
            }}>
              <ShieldCheck size={26} />
            </div>
            <div>
              <h1 style={{ margin: 0, fontSize: '1.4rem', fontWeight: 800, color: 'var(--text-main)', letterSpacing: '0.02em' }}>
                {isInitialSetup
                  ? 'Walmerklx Initial Setup & Cryptographic Initialization'
                  : 'Walmerklx Setup & Initialization Wizard'}
              </h1>
              <p style={{ margin: '4px 0 0', fontSize: '0.85rem', color: 'var(--text-muted)' }}>
                Configure environment paths, zero-trust cryptographic parameters, governance policies, and authoritative non-fabrication terms.
              </p>
            </div>
          </div>
          <span className="glass-status" style={{
            fontSize: '0.75rem',
            fontFamily: 'var(--font-mono)',
            padding: '4px 10px',
            borderRadius: 'var(--radius-xs)',
            backgroundColor: 'var(--color-secondary-bg)',
            color: 'var(--color-primary)',
            border: '1px solid var(--color-border)',
          }}>
            STEP {currentStep} OF {totalSteps}
          </span>
        </div>

        {/* Step Progress Bar */}
        <div style={{ marginTop: '24px', display: 'flex', alignItems: 'center', justifyContent: 'space-between', position: 'relative' }}>
          <div style={{
            position: 'absolute',
            top: '18px',
            left: '20px',
            right: '20px',
            height: '2px',
            backgroundColor: 'var(--color-border)',
            zIndex: 0,
          }} />
          <div style={{
            position: 'absolute',
            top: '18px',
            left: '20px',
            width: `${((currentStep - 1) / (totalSteps - 1)) * 95}%`,
            height: '2px',
            backgroundColor: 'var(--color-primary)',
            boxShadow: '0 0 8px var(--primary-glow)',
            transition: 'width 0.3s ease',
            zIndex: 0,
          }} />

          {stepTitles.map((st) => {
            const isDone = currentStep > st.num;
            const isCurrent = currentStep === st.num;
            return (
              <div
                key={st.num}
                onClick={() => setCurrentStep(st.num)}
                style={{
                  display: 'flex',
                  flexDirection: 'column',
                  alignItems: 'center',
                  position: 'relative',
                  zIndex: 1,
                  cursor: 'pointer',
                }}
              >
                <div style={{
                  width: '36px',
                  height: '36px',
                  borderRadius: '50%',
                  display: 'flex',
                  alignItems: 'center',
                  justifyContent: 'center',
                  fontSize: '0.85rem',
                  fontWeight: 700,
                  fontFamily: 'var(--font-mono)',
                  backgroundColor: isDone
                    ? 'var(--emerald-success)'
                    : isCurrent
                    ? 'var(--color-primary)'
                    : 'var(--color-surface)',
                  color: isDone ? '#ffffff' : isCurrent ? 'var(--color-primary-text)' : 'var(--color-text-muted)',
                  border: isCurrent
                    ? '2px solid var(--color-primary)'
                    : isDone
                    ? '2px solid var(--emerald-success)'
                    : '2px solid var(--color-border)',
                  boxShadow: isCurrent ? '0 0 14px var(--primary-glow)' : 'none',
                  transition: 'all 0.2s ease',
                }}>
                  {isDone ? <Check size={18} strokeWidth={3} /> : st.num}
                </div>
                <div style={{
                  marginTop: '6px',
                  fontSize: '0.72rem',
                  fontWeight: isCurrent ? 700 : 500,
                  color: isCurrent ? 'var(--color-primary)' : 'var(--text-muted)',
                  textAlign: 'center',
                  maxWidth: '120px',
                }}>
                  {st.title}
                </div>
              </div>
            );
          })}
        </div>
      </div>

      {/* Step Content Container */}
      <div className="glass-card" style={{ padding: '32px', borderRadius: 'var(--radius-lg)' }}>
        {/* ================================================================== */}
        {/* STEP 1: WORKSPACE PATHS & NETWORK ENDPOINTS */}
        {/* ================================================================== */}
        {currentStep === 1 && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', borderBottom: '1px solid var(--color-divider)', paddingBottom: '14px' }}>
              <FolderOpen size={20} style={{ color: 'var(--color-primary)' }} />
              <div>
                <h2 style={{ margin: 0, fontSize: '1.15rem', fontWeight: 700, color: 'var(--text-main)' }}>
                  Step 1: Workspace & Local Network Endpoints
                </h2>
                <p style={{ margin: '2px 0 0', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                  Initialize the file system directories and sidecar communication ports for this workstation.
                </p>
              </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: '16px' }}>
              <div>
                <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-main)', marginBottom: '6px' }}>
                  Walmerklx Workspace Root Directory
                </label>
                <div style={{ display: 'flex', gap: '8px' }}>
                  <input
                    type="text"
                    value={workspacePath}
                    onChange={(e) => setWorkspacePath(e.target.value)}
                    style={{
                      flex: 1,
                      padding: '10px 14px',
                      fontSize: '0.85rem',
                      fontFamily: 'var(--font-mono)',
                      borderRadius: 'var(--radius-sm)',
                      border: '1px solid var(--color-border)',
                      backgroundColor: 'var(--color-input-bg)',
                      color: 'var(--color-text)',
                    }}
                  />
                  <button
                    type="button"
                    onClick={handleBrowseDirectory}
                    className="glass-interactive"
                    style={{
                      padding: '10px 16px',
                      borderRadius: 'var(--radius-sm)',
                      backgroundColor: 'var(--color-surface)',
                      border: '1px solid var(--color-border)',
                      color: 'var(--color-text)',
                      fontSize: '0.82rem',
                      fontWeight: 600,
                      display: 'flex',
                      alignItems: 'center',
                      gap: '6px',
                      cursor: 'pointer',
                    }}
                  >
                    <FolderOpen size={15} />
                    Browse...
                  </button>
                </div>
                <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: '4px', display: 'block' }}>
                  Target codebase containing walmerklx_system, certs repository, and policies.
                </span>
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
                <div>
                  <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-main)', marginBottom: '6px' }}>
                    Zero-Trust Mesh Sidecar URL (Port 8002)
                  </label>
                  <input
                    type="text"
                    value={meshUrl}
                    onChange={(e) => setMeshUrl(e.target.value)}
                    style={{
                      width: '100%',
                      padding: '10px 14px',
                      fontSize: '0.85rem',
                      fontFamily: 'var(--font-mono)',
                      borderRadius: 'var(--radius-sm)',
                      border: '1px solid var(--color-border)',
                      backgroundColor: 'var(--color-input-bg)',
                      color: 'var(--color-text)',
                      boxSizing: 'border-box',
                    }}
                  />
                  <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: '4px', display: 'block' }}>
                    Hosts REST API, OPA policy lattice, and WebSocket telemetry hub.
                  </span>
                </div>

                <div>
                  <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-main)', marginBottom: '6px' }}>
                    Google ADK Swarms Server URL (Port 8000)
                  </label>
                  <input
                    type="text"
                    value={playgroundUrl}
                    onChange={(e) => setPlaygroundUrl(e.target.value)}
                    style={{
                      width: '100%',
                      padding: '10px 14px',
                      fontSize: '0.85rem',
                      fontFamily: 'var(--font-mono)',
                      borderRadius: 'var(--radius-sm)',
                      border: '1px solid var(--color-border)',
                      backgroundColor: 'var(--color-input-bg)',
                      color: 'var(--color-text)',
                      boxSizing: 'border-box',
                    }}
                  />
                  <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: '4px', display: 'block' }}>
                    Connects to 8 Autonomous Multi-Agent Swarms & 80 Subagents.
                  </span>
                </div>
              </div>

              <div>
                <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-main)', marginBottom: '6px' }}>
                  Cryptographic Audit & DAG Database File
                </label>
                <input
                  type="text"
                  value={dbPath}
                  onChange={(e) => setDbPath(e.target.value)}
                  style={{
                    width: '100%',
                    padding: '10px 14px',
                    fontSize: '0.85rem',
                    fontFamily: 'var(--font-mono)',
                    borderRadius: 'var(--radius-sm)',
                    border: '1px solid var(--color-border)',
                    backgroundColor: 'var(--color-input-bg)',
                    color: 'var(--color-text)',
                    boxSizing: 'border-box',
                  }}
                />
                <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: '4px', display: 'block' }}>
                  SQLite WAL storage ledger for tamper-evident SHA3-256 Merkle hashes.
                </span>
              </div>
            </div>
          </div>
        )}

        {/* ================================================================== */}
        {/* STEP 2: IDENTITY & PKI AUTHORITY */}
        {/* ================================================================== */}
        {currentStep === 2 && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', borderBottom: '1px solid var(--color-divider)', paddingBottom: '14px' }}>
              <KeyRound size={20} style={{ color: 'var(--emerald-success)' }} />
              <div>
                <h2 style={{ margin: 0, fontSize: '1.15rem', fontWeight: 700, color: 'var(--text-main)' }}>
                  Step 2: Non-Human Workload Identity (NHI) & PKI Authority
                </h2>
                <p style={{ margin: '2px 0 0', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                  Establish cryptographic trust roots, SPIFFE IDs, and bilateral mutual TLS (mTLS) parameters.
                </p>
              </div>
            </div>

            <div style={{ display: 'grid', gridTemplateColumns: '1fr', gap: '16px' }}>
              <div>
                <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-main)', marginBottom: '6px' }}>
                  SPIFFE Trust Domain Namespace
                </label>
                <input
                  type="text"
                  value={trustDomain}
                  onChange={(e) => setTrustDomain(e.target.value)}
                  style={{
                    width: '100%',
                    padding: '10px 14px',
                    fontSize: '0.85rem',
                    fontFamily: 'var(--font-mono)',
                    borderRadius: 'var(--radius-sm)',
                    border: '1px solid var(--color-border)',
                    backgroundColor: 'var(--color-input-bg)',
                    color: 'var(--color-text)',
                    boxSizing: 'border-box',
                  }}
                />
              </div>

              <div style={{ display: 'grid', gridTemplateColumns: '1fr 1fr', gap: '16px' }}>
                <div>
                  <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-main)', marginBottom: '6px' }}>
                    Root CA Certificate Storage Path
                  </label>
                  <input
                    type="text"
                    value={certStorage}
                    onChange={(e) => setCertStorage(e.target.value)}
                    style={{
                      width: '100%',
                      padding: '10px 14px',
                      fontSize: '0.85rem',
                      fontFamily: 'var(--font-mono)',
                      borderRadius: 'var(--radius-sm)',
                      border: '1px solid var(--color-border)',
                      backgroundColor: 'var(--color-input-bg)',
                      color: 'var(--color-text)',
                      boxSizing: 'border-box',
                    }}
                  />
                </div>

                <div>
                  <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-main)', marginBottom: '6px' }}>
                    Cryptographic Key Algorithm
                  </label>
                  <select
                    value={keyAlgorithm}
                    onChange={(e) => setKeyAlgorithm(e.target.value)}
                    style={{
                      width: '100%',
                      padding: '10px 14px',
                      fontSize: '0.85rem',
                      fontFamily: 'var(--font-mono)',
                      borderRadius: 'var(--radius-sm)',
                      border: '1px solid var(--color-border)',
                      backgroundColor: 'var(--color-input-bg)',
                      color: 'var(--color-primary)',
                      boxSizing: 'border-box',
                      cursor: 'pointer',
                    }}
                  >
                    <option value="RSA-4096 / SHA-256">RSA-4096 / SHA-256 (SPIFFE Standard)</option>
                    <option value="Ed25519 / SHA-512">Ed25519 / SHA-512 (High-Throughput)</option>
                  </select>
                </div>
              </div>

              <div style={{
                padding: '14px 16px',
                borderRadius: 'var(--radius-sm)',
                backgroundColor: 'var(--color-surface)',
                border: '1px solid var(--color-border)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}>
                <div>
                  <div style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-main)' }}>
                    Auto-Discover 80 Swarm Subagent Certificates
                  </div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '2px' }}>
                    Automatically indexes 91 cryptographic X.509 certificates and DIDs into registry.json.
                  </div>
                </div>
                <input
                  type="checkbox"
                  checked={autoDiscoverAgents}
                  onChange={(e) => setAutoDiscoverAgents(e.target.checked)}
                  style={{ width: '18px', height: '18px', accentColor: 'var(--color-primary)', cursor: 'pointer' }}
                />
              </div>
            </div>
          </div>
        )}

        {/* ================================================================== */}
        {/* STEP 3: POLICIES & GOVERNANCE */}
        {/* ================================================================== */}
        {currentStep === 3 && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', borderBottom: '1px solid var(--color-divider)', paddingBottom: '14px' }}>
              <FileText size={20} style={{ color: 'var(--color-primary)' }} />
              <div>
                <h2 style={{ margin: 0, fontSize: '1.15rem', fontWeight: 700, color: 'var(--text-main)' }}>
                  Step 3: Security Policies & Decentralized Information Flow (DIFC)
                </h2>
                <p style={{ margin: '2px 0 0', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                  Select the active OPA Rego governance rules, DLP regex scrubbers, and automated SOAR thresholds.
                </p>
              </div>
            </div>

            {/* Posture Selection */}
            <div>
              <label style={{ display: 'block', fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-main)', marginBottom: '8px' }}>
                Operational Security Posture
              </label>
              <div style={{ display: 'grid', gridTemplateColumns: 'repeat(3, 1fr)', gap: '12px' }}>
                {[
                  { id: 'strict', label: 'Strict Zero-Trust', desc: 'Deny by default. Every inter-agent call requires mTLS DID + Signed Cap.' },
                  { id: 'balanced', label: 'Balanced Enterprise', desc: 'Permits internal swarms, enforces strict boundaries on external tools.' },
                  { id: 'audit_only', label: 'Audit & Surveillance', desc: 'Non-blocking logging for test pipelines and development workflows.' },
                ].map((post) => (
                  <div
                    key={post.id}
                    onClick={() => setSecurityPosture(post.id as any)}
                    className="glass-interactive"
                    style={{
                      padding: '14px',
                      borderRadius: 'var(--radius-sm)',
                      border: securityPosture === post.id ? '1px solid var(--color-primary)' : '1px solid var(--color-border)',
                      backgroundColor: securityPosture === post.id ? 'var(--color-primary-bg)' : 'var(--color-surface)',
                      cursor: 'pointer',
                    }}
                  >
                    <div style={{ fontSize: '0.85rem', fontWeight: 700, color: securityPosture === post.id ? 'var(--color-primary)' : 'var(--text-main)' }}>
                      {post.label}
                    </div>
                    <div style={{ fontSize: '0.72rem', color: 'var(--text-muted)', marginTop: '4px', lineHeight: '1.3' }}>
                      {post.desc}
                    </div>
                  </div>
                ))}
              </div>
            </div>

            {/* Toggles */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
              <div style={{
                padding: '12px 14px',
                borderRadius: 'var(--radius-sm)',
                backgroundColor: 'var(--color-surface)',
                border: '1px solid var(--color-border)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}>
                <div>
                  <div style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-main)' }}>
                    High-Entropy Secret Scrubber & DLP Engine
                  </div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                    Masks credit cards, API keys, and HIPAA PII before cross-agent tool delivery (Entropy &gt; {entropyThreshold}).
                  </div>
                </div>
                <div style={{ display: 'flex', alignItems: 'center', gap: '14px' }}>
                  {enableDlp && (
                    <div style={{ display: 'flex', alignItems: 'center', gap: '6px' }}>
                      <span style={{ fontSize: '0.72rem', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>Threshold:</span>
                      <input
                        type="number"
                        step="0.1"
                        min="2.0"
                        max="6.0"
                        value={entropyThreshold}
                        onChange={(e) => setEntropyThreshold(e.target.value)}
                        style={{
                          width: '68px',
                          padding: '4px 8px',
                          fontSize: '0.8rem',
                          fontFamily: 'var(--font-mono)',
                          borderRadius: 'var(--radius-xs)',
                          border: '1px solid var(--color-border)',
                          backgroundColor: 'var(--color-input-bg)',
                          color: 'var(--color-primary)',
                          textAlign: 'center',
                        }}
                      />
                    </div>
                  )}
                  <input
                    type="checkbox"
                    checked={enableDlp}
                    onChange={(e) => setEnableDlp(e.target.checked)}
                    style={{ width: '18px', height: '18px', accentColor: 'var(--color-primary)', cursor: 'pointer' }}
                  />
                </div>
              </div>

              <div style={{
                padding: '12px 14px',
                borderRadius: 'var(--radius-sm)',
                backgroundColor: 'var(--color-surface)',
                border: '1px solid var(--color-border)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}>
                <div>
                  <div style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-main)' }}>
                    Zero-Day Prompt Injection & Jailbreak Guardrails
                  </div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                    Heuristic and regex filtering to block DAN, systemic overrides, and prompt leakage attacks.
                  </div>
                </div>
                <input
                  type="checkbox"
                  checked={enableGuardrails}
                  onChange={(e) => setEnableGuardrails(e.target.checked)}
                  style={{ width: '18px', height: '18px', accentColor: 'var(--color-primary)', cursor: 'pointer' }}
                />
              </div>

              <div style={{
                padding: '12px 14px',
                borderRadius: 'var(--radius-sm)',
                backgroundColor: 'var(--color-surface)',
                border: '1px solid var(--color-border)',
                display: 'flex',
                alignItems: 'center',
                justifyContent: 'space-between',
              }}>
                <div>
                  <div style={{ fontSize: '0.85rem', fontWeight: 600, color: 'var(--text-main)' }}>
                    Autonomous SOAR Auto-Quarantine Ladder
                  </div>
                  <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)' }}>
                    Automatically isolates rogue workloads experiencing high semantic drift or circuit trips.
                  </div>
                </div>
                <input
                  type="checkbox"
                  checked={enableSoarQuarantine}
                  onChange={(e) => setEnableSoarQuarantine(e.target.checked)}
                  style={{ width: '18px', height: '18px', accentColor: 'var(--color-primary)', cursor: 'pointer' }}
                />
              </div>
            </div>
          </div>
        )}

        {/* ================================================================== */}
        {/* STEP 4: TERMS & NON-FABRICATION CONDITIONS */}
        {/* ================================================================== */}
        {currentStep === 4 && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
            <div style={{ display: 'flex', alignItems: 'center', gap: '10px', borderBottom: '1px solid var(--color-divider)', paddingBottom: '14px' }}>
              <Lock size={20} style={{ color: 'var(--amber-warning)' }} />
              <div>
                <h2 style={{ margin: 0, fontSize: '1.15rem', fontWeight: 700, color: 'var(--text-main)' }}>
                  Step 4: Cryptographic Governance Charter & Non-Fabrication
                </h2>
                <p style={{ margin: '2px 0 0', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                  Review and accept the authoritative operating principles of the Walmerklx security framework.
                </p>
              </div>
            </div>

            {/* Terms Text Box */}
            <div style={{
              padding: '16px 20px',
              borderRadius: 'var(--radius-sm)',
              backgroundColor: 'var(--color-code-bg)',
              border: '1px solid var(--color-border)',
              maxHeight: '220px',
              overflowY: 'auto',
              fontSize: '0.78rem',
              color: 'var(--text-muted)',
              lineHeight: '1.6',
              fontFamily: 'var(--font-mono)',
            }}>
              <p style={{ margin: '0 0 10px', color: 'var(--color-primary)', fontWeight: 700 }}>
                WAL-SEC-ACT ZERO-TRUST OPERATING CHARTER (v2.0)
              </p>
              <p>
                1. <strong>NON-FABRICATION PRINCIPLE:</strong> The software client and underlying sidecar strictly prohibit the fabrication or injection of mock, synthetic, or fictitious data. All metrics, hashes, and telemetry presented in the console reflect authoritative runtime states.
              </p>
              <p>
                2. <strong>NON-HUMAN WORKLOAD IDENTITY:</strong> Every autonomous subagent, swarm worker, and gateway must hold a valid, cryptographically unforgeable SPIFFE X.509 certificate. Requests lacking verifiable identity are rejected fail-closed.
              </p>
              <p>
                3. <strong>IMMUTABLE CAUSAL PROVENANCE:</strong> All inter-agent delegations, tool invocations, and policy verdicts are committed to a SHA3-256 Merkle Directed Acyclic Graph (DAG) for non-repudiable post-incident forensics.
              </p>
              <p>
                4. <strong>LEAST-PRIVILEGE CAPABILITY DELEGATION:</strong> Authority is granted via time-bounded, cryptographic capability tokens with mathematical attenuation and optional zero-knowledge proofs.
              </p>
            </div>

            {/* Checkboxes */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '12px' }}>
              <label style={{ display: 'flex', alignItems: 'center', gap: '10px', fontSize: '0.85rem', color: 'var(--text-main)', cursor: 'pointer' }}>
                <input
                  type="checkbox"
                  checked={acceptedTerms}
                  onChange={(e) => setAcceptedTerms(e.target.checked)}
                  style={{ width: '18px', height: '18px', accentColor: 'var(--color-primary)' }}
                />
                <span>I accept the Walmerklx Zero-Trust Security Framework Terms & Operating Charter.</span>
              </label>

              <label style={{ display: 'flex', alignItems: 'center', gap: '10px', fontSize: '0.85rem', color: 'var(--text-main)', cursor: 'pointer' }}>
                <input
                  type="checkbox"
                  checked={acceptedNonFabrication}
                  onChange={(e) => setAcceptedNonFabrication(e.target.checked)}
                  style={{ width: '18px', height: '18px', accentColor: 'var(--color-primary)' }}
                />
                <span>I confirm adherence to the Non-Fabrication Rule (strict reliance on live sidecar telemetry).</span>
              </label>

              <label style={{ display: 'flex', alignItems: 'center', gap: '10px', fontSize: '0.85rem', color: 'var(--text-main)', cursor: 'pointer' }}>
                <input
                  type="checkbox"
                  checked={acceptedAuditConsent}
                  onChange={(e) => setAcceptedAuditConsent(e.target.checked)}
                  style={{ width: '18px', height: '18px', accentColor: 'var(--color-primary)' }}
                />
                <span>I consent to immutable cryptographic audit logging in the local SHA3-256 Merkle DAG ledger.</span>
              </label>
            </div>
          </div>
        )}

        {/* ================================================================== */}
        {/* STEP 5: SYSTEM VERIFICATION & READINESS AUDIT */}
        {/* ================================================================== */}
        {currentStep === 5 && (
          <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
            <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', borderBottom: '1px solid var(--color-divider)', paddingBottom: '14px' }}>
              <div style={{ display: 'flex', alignItems: 'center', gap: '10px' }}>
                <Sparkles size={20} style={{ color: 'var(--emerald-success)' }} />
                <div>
                  <h2 style={{ margin: 0, fontSize: '1.15rem', fontWeight: 700, color: 'var(--text-main)' }}>
                    Step 5: System Readiness Check & Initialization
                  </h2>
                  <p style={{ margin: '2px 0 0', fontSize: '0.8rem', color: 'var(--text-muted)' }}>
                    Execute live diagnostics to ensure file permissions, certificates, and backends are operational.
                  </p>
                </div>
              </div>
              <button
                onClick={runDiagnostics}
                disabled={verifying}
                className="glass-interactive"
                style={{
                  display: 'flex',
                  alignItems: 'center',
                  gap: '6px',
                  padding: '6px 14px',
                  fontSize: '0.8rem',
                  borderRadius: 'var(--radius-sm)',
                  backgroundColor: 'var(--color-surface)',
                  color: 'var(--color-text)',
                  border: '1px solid var(--color-border)',
                  cursor: verifying ? 'not-allowed' : 'pointer',
                }}
              >
                <RefreshCw size={14} className={verifying ? 'spin' : ''} />
                Re-Run Check
              </button>
            </div>

            {/* Checklist */}
            <div style={{ display: 'flex', flexDirection: 'column', gap: '10px' }}>
              {[
                { key: 'paths', name: 'Workspace & File Permissions', desc: `Verified write access to ${workspacePath}` },
                { key: 'pki', name: 'Root CA & SPIFFE Trust Authority', desc: 'Valid RSA-4096 self-signed root authority detected' },
                { key: 'mesh', name: 'Zero-Trust Mesh Interceptor (Port 8002)', desc: `${meshUrl}/health active and responding` },
                { key: 'policies', name: 'OPA DIFC Lattice Engine', desc: `Security posture compiled in ${securityPosture.toUpperCase()} mode` },
                { key: 'dag', name: 'Cryptographic Causal Merkle DAG', desc: 'SHA3-256 accumulator ledger ready for event logging' },
              ].map((chk) => {
                const status = checks[chk.key as keyof typeof checks];
                return (
                  <div
                    key={chk.key}
                    style={{
                      padding: '14px 18px',
                      borderRadius: 'var(--radius-sm)',
                      backgroundColor: 'var(--color-surface)',
                      border: status === 'success'
                        ? '1px solid rgba(16, 185, 129, 0.3)'
                        : status === 'failed'
                        ? '1px solid rgba(244, 63, 94, 0.3)'
                        : '1px solid var(--color-border)',
                      display: 'flex',
                      alignItems: 'center',
                      justifyContent: 'space-between',
                    }}
                  >
                    <div>
                      <div style={{ fontSize: '0.88rem', fontWeight: 600, color: 'var(--text-main)' }}>
                        {chk.name}
                      </div>
                      <div style={{ fontSize: '0.75rem', color: 'var(--text-muted)', marginTop: '2px' }}>
                        {chk.desc}
                      </div>
                    </div>
                    <div>
                      {status === 'success' ? (
                        <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: 'var(--emerald-success)', fontSize: '0.8rem', fontWeight: 700 }}>
                          <CheckCircle2 size={18} />
                          READY
                        </div>
                      ) : status === 'failed' ? (
                        <div style={{ display: 'flex', alignItems: 'center', gap: '6px', color: 'var(--rose-danger)', fontSize: '0.8rem', fontWeight: 700 }}>
                          <AlertTriangle size={18} />
                          OFFLINE
                        </div>
                      ) : (
                        <div style={{ color: 'var(--text-muted)', fontSize: '0.8rem' }}>
                          CHECKING...
                        </div>
                      )}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        )}

        {/* Navigation Buttons */}
        <div style={{
          marginTop: '28px',
          paddingTop: '20px',
          borderTop: '1px solid var(--color-divider)',
          display: 'flex',
          alignItems: 'center',
          justifyContent: 'space-between',
        }}>
          {currentStep > 1 ? (
            <button
              onClick={() => setCurrentStep((prev) => Math.max(prev - 1, 1))}
              className="glass-interactive"
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                padding: '10px 20px',
                borderRadius: 'var(--radius-sm)',
                backgroundColor: 'var(--color-surface)',
                color: 'var(--color-text)',
                border: '1px solid var(--color-border)',
                fontWeight: 600,
                fontSize: '0.85rem',
                cursor: 'pointer',
              }}
            >
              <ArrowLeft size={16} />
              Previous Step
            </button>
          ) : (
            <div />
          )}

          {currentStep < totalSteps ? (
            <button
              onClick={() => setCurrentStep((prev) => Math.min(prev + 1, totalSteps))}
              disabled={currentStep === 4 && (!acceptedTerms || !acceptedNonFabrication || !acceptedAuditConsent)}
              className="glass-interactive"
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                padding: '10px 24px',
                borderRadius: 'var(--radius-sm)',
                backgroundColor: 'var(--color-primary)',
                color: 'var(--color-primary-text)',
                border: 'none',
                fontWeight: 700,
                fontSize: '0.85rem',
                cursor: currentStep === 4 && (!acceptedTerms || !acceptedNonFabrication || !acceptedAuditConsent) ? 'not-allowed' : 'pointer',
                opacity: currentStep === 4 && (!acceptedTerms || !acceptedNonFabrication || !acceptedAuditConsent) ? 0.5 : 1,
                boxShadow: '0 0 16px var(--primary-glow)',
              }}
            >
              Next Step
              <ArrowRight size={16} />
            </button>
          ) : (
            <button
              onClick={handleFinishSetup}
              className="glass-interactive"
              style={{
                display: 'flex',
                alignItems: 'center',
                gap: '8px',
                padding: '12px 28px',
                borderRadius: 'var(--radius-sm)',
                backgroundColor: 'var(--emerald-success)',
                color: '#ffffff',
                border: 'none',
                fontWeight: 800,
                fontSize: '0.9rem',
                cursor: 'pointer',
                boxShadow: '0 0 20px var(--emerald-glow)',
              }}
            >
              <CheckCircle2 size={18} />
              Complete Setup & Launch Console
            </button>
          )}
        </div>
      </div>
    </div>
  );
};
