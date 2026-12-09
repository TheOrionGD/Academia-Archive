import React, { useState } from 'react';
import {
  Sliders,
  CheckCircle,
  AlertTriangle,
  Send,
  RotateCcw,
  ShieldAlert,
  Info,
} from 'lucide-react';
import { SYSTEM_CONFIG_SCHEMAS } from '../services/schemaEngine';
import type { ConfigFormSection, ConfigFormField } from '../types';
import { apiClient } from '../services/apiClient';
import { ConfirmModal } from '../components/ConfirmModal';
import { Skeleton } from '../components/skeletons';
import { ScrollStoryHUD } from '../components/ScrollStoryHUD';
import type { StoryChapter } from '../components/ScrollStoryHUD';

const CONFIG_STORY_CHAPTERS: StoryChapter[] = [
  {
    id: 'config-schemas',
    label: '01 // SCHEMAS',
    title: 'Discovered Configuration Schemas',
    summary: 'Active configuration contracts derived from backend API schemas.',
  },
  {
    id: 'config-form',
    label: '02 // FORM ENGINE',
    title: 'Dynamic Configuration Form Engine',
    summary: 'Interactive parameter input engine bound to backend validation contracts.',
  },
  {
    id: 'config-feedback',
    label: '03 // AUDIT RECEIPT',
    title: 'Authoritative Enforcement Receipt',
    summary: 'Execution feedback verified and cryptographically recorded by the Sidecar.',
  },
];

export const ConfigurationCenterView: React.FC = () => {
  const [selectedSchemaId, setSelectedSchemaId] = useState<string>(SYSTEM_CONFIG_SCHEMAS[0].id);
  const [formValues, setFormValues] = useState<Record<string, unknown>>(() => {
    const initial: Record<string, unknown> = {};
    SYSTEM_CONFIG_SCHEMAS[0].fields.forEach((f) => {
      initial[f.name] = f.defaultValue;
    });
    return initial;
  });

  const [loading, setLoading] = useState(false);
  const [responseOutput, setResponseOutput] = useState<{ success: boolean; message: string; data?: unknown } | null>(null);
  const [isConfirmOpen, setIsConfirmOpen] = useState(false);

  const currentSchema: ConfigFormSection =
    SYSTEM_CONFIG_SCHEMAS.find((s) => s.id === selectedSchemaId) || SYSTEM_CONFIG_SCHEMAS[0];

  const handleSelectSchema = (schema: ConfigFormSection) => {
    setSelectedSchemaId(schema.id);
    const initial: Record<string, unknown> = {};
    schema.fields.forEach((f) => {
      initial[f.name] = f.defaultValue;
    });
    setFormValues(initial);
    setResponseOutput(null);
  };

  const handleFieldChange = (name: string, value: unknown) => {
    setFormValues((prev) => ({
      ...prev,
      [name]: value,
    }));
  };

  const handleSubmitAttempt = (e: React.FormEvent) => {
    e.preventDefault();
    if (currentSchema.confirmationRequired) {
      setIsConfirmOpen(true);
    } else {
      executeBackendSubmission();
    }
  };

  const executeBackendSubmission = async () => {
    setIsConfirmOpen(false);
    setLoading(true);
    setResponseOutput(null);

    let res: { success: boolean; data?: unknown; error?: string } = { success: false };

    try {
      if (currentSchema.id === 'token_budget') {
        const agentId = String(formValues.agent_id || 'did:walmerklx:trifecta_agent');
        res = await apiClient.updateTokenBudget(agentId, {
          max_rpm: Number(formValues.max_rpm),
          max_tpm: Number(formValues.max_tpm),
          hourly_budget_usd: Number(formValues.hourly_budget_usd),
        });
      } else if (currentSchema.id === 'soar_containment') {
        const agentId = String(formValues.agent_id);
        const reason = String(formValues.reason);
        res = await apiClient.quarantineAgent(agentId, reason);
      } else if (currentSchema.id === 'capability_issuance') {
        res = await apiClient.issueCapability(formValues);
      } else if (currentSchema.id === 'dlp_redaction') {
        const text = String(formValues.text);
        const secrecy = String(formValues.secrecy_level);
        res = await apiClient.redactDlp(text, secrecy);
      } else if (currentSchema.id === 'provenance_register') {
        res = await apiClient.taintProvenanceNode(String(formValues.agent_id));
      }

      if (res.success) {
        setResponseOutput({
          success: true,
          message: 'Authoritative configuration transaction accepted and verified by backend.',
          data: res.data,
        });
      } else {
        setResponseOutput({
          success: false,
          message: res.error || 'Configuration rejected by Walmerklx Zero-Trust Mesh.',
          data: res.data,
        });
      }
    } catch (err) {
      setResponseOutput({
        success: false,
        message: err instanceof Error ? err.message : 'Submission failed',
      });
    } finally {
      setLoading(false);
    }
  };

  return (
    <div style={{ padding: '24px', display: 'flex', flexDirection: 'column', gap: '20px', height: 'calc(100vh - 68px)', boxSizing: 'border-box', overflowY: 'auto' }}>
      {/* Scrolltelling Narrative HUD */}
      <ScrollStoryHUD chapters={CONFIG_STORY_CHAPTERS} />

      <div style={{ display: 'grid', gridTemplateColumns: '320px 1fr', gap: '20px' }}>
        {/* Chapter 1: Left List of Schemas */}
        <section id="config-schemas" className="scrollstory-section">
          <div className="story-step-badge">
            CHAPTER 01 // DISCOVERED CONFIG SCHEMAS
          </div>
          <div className="cyber-card story-card-narrative" style={{ padding: '20px', display: 'flex', flexDirection: 'column', gap: '10px' }}>
            <h3 style={{ fontSize: '0.85rem', fontWeight: 700, color: 'var(--text-main)', fontFamily: 'var(--font-mono)', display: 'flex', alignItems: 'center', gap: '8px' }}>
              <Sliders size={16} color="var(--cyan-primary)" />
              <span>DISCOVERED CONFIG SCHEMAS</span>
            </h3>
            <p style={{ fontSize: '0.75rem', color: 'var(--text-secondary)', marginBottom: '8px' }}>
              Real configuration contracts derived from backend API schemas
            </p>

            <div style={{ display: 'flex', flexDirection: 'column', gap: '8px', maxHeight: '520px', overflowY: 'auto' }}>
              {SYSTEM_CONFIG_SCHEMAS.map((schema) => {
                const isSelected = selectedSchemaId === schema.id;
                return (
                  <div
                    key={schema.id}
                    onClick={() => handleSelectSchema(schema)}
                    className={`glass-interactive ${isSelected ? 'glass-interactive-active' : ''}`}
                    style={{
                      padding: '14px',
                      borderRadius: 'var(--radius-md)',
                      cursor: 'pointer',
                      border: isSelected ? '1px solid var(--cyan-primary)' : '1px solid var(--border-subtle)',
                      boxShadow: isSelected ? 'inset 0 1px 0 var(--glass-highlight), var(--glow-cyan)' : 'none',
                    }}
                  >
                    <div
                      style={{ fontSize: '0.85rem', fontWeight: 700, color: isSelected ? 'var(--cyan-primary)' : 'var(--text-main)', marginBottom: '4px' }}
                      className="truncate"
                      title={schema.title}
                    >
                      {schema.title}
                    </div>
                    <div
                      style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}
                      className="truncate-token"
                      title={`${schema.method || 'POST'} ${schema.submitEndpoint}`}
                    >
                      {schema.method || 'POST'} {schema.submitEndpoint}
                    </div>
                  </div>
                );
              })}
            </div>
          </div>
        </section>

        {/* Right Column: Dynamic Form Generator & Feedback */}
        <div style={{ display: 'flex', flexDirection: 'column', gap: '20px' }}>
          {/* Chapter 2: Dynamic Form Generator */}
          <section id="config-form" className="scrollstory-section">
            <div className="story-step-badge">
              CHAPTER 02 // DYNAMIC CONFIGURATION FORM GENERATOR
            </div>
            <form onSubmit={handleSubmitAttempt} className="cyber-card story-card-narrative" style={{ padding: '24px' }}>
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '8px', flexWrap: 'wrap', gap: '8px' }}>
                <h2 style={{ fontSize: '1.1rem', fontWeight: 800, color: 'var(--text-main)' }} className="truncate" title={currentSchema.title}>
                  {currentSchema.title}
                </h2>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', flexShrink: 0 }}>
                  {currentSchema.id === 'soar_containment' && (
                    <span className="badge-status badge-danger" style={{ display: 'inline-flex', alignItems: 'center', gap: '4px' }}>
                      <ShieldAlert size={12} color="var(--rose-danger)" />
                      HIGH IMPACT
                    </span>
                  )}
                  <span className="badge-status badge-info">
                    SCHEMA-DRIVEN
                  </span>
                </div>
              </div>

              <p style={{ fontSize: '0.8rem', color: 'var(--text-secondary)', marginBottom: '20px', lineHeight: 1.5 }}>
                {currentSchema.description}
              </p>

              {/* Form Fields */}
              <div style={{ display: 'flex', flexDirection: 'column', gap: '16px', marginBottom: '24px' }}>
                {currentSchema.fields.map((field: ConfigFormField) => {
                  const val = formValues[field.name];

                  return (
                    <div key={field.name}>
                      <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', marginBottom: '4px' }}>
                        <label style={{ fontSize: '0.8rem', fontWeight: 600, color: 'var(--text-main)' }}>
                          {field.label} {field.required && <span style={{ color: 'var(--rose-danger)' }}>*</span>}
                        </label>
                        <span style={{ fontSize: '0.7rem', color: 'var(--text-muted)', fontFamily: 'var(--font-mono)' }}>
                          field: {field.name} ({field.type})
                        </span>
                      </div>

                      {field.type === 'select' ? (
                        <select
                          className="cyber-select"
                          value={String(val ?? '')}
                          onChange={(e) => handleFieldChange(field.name, e.target.value)}
                        >
                          {(field.options || []).map((opt) => (
                            <option key={opt.value} value={opt.value}>
                              {opt.label}
                            </option>
                          ))}
                        </select>
                      ) : field.type === 'textarea' ? (
                        <textarea
                          className="cyber-input"
                          rows={3}
                          value={String(val ?? '')}
                          onChange={(e) => handleFieldChange(field.name, e.target.value)}
                        />
                      ) : (
                        <input
                          type={field.type === 'number' ? 'number' : 'text'}
                          className="cyber-input"
                          value={val !== undefined ? String(val) : ''}
                          min={field.min}
                          max={field.max}
                          step={field.step}
                          required={field.required}
                          onChange={(e) =>
                            handleFieldChange(
                              field.name,
                              field.type === 'number' ? Number(e.target.value) : e.target.value
                            )
                          }
                        />
                      )}

                      {field.description && (
                        <div style={{ fontSize: '0.7rem', color: 'var(--text-muted)', marginTop: '4px' }}>
                          {field.description}
                        </div>
                      )}
                    </div>
                  );
                })}
              </div>

              {/* Transaction Action Bar */}
              <div style={{ display: 'flex', alignItems: 'center', justifyContent: 'space-between', paddingTop: '16px', borderTop: '1px solid var(--border-subtle)', flexWrap: 'wrap', gap: '12px' }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '8px', color: 'var(--text-muted)', fontSize: '0.75rem', fontFamily: 'var(--font-mono)' }}>
                  <Info size={14} />
                  <span>Controlled Transaction: Local validation → Confirmation → Authoritative backend enforcement</span>
                </div>

                <div style={{ display: 'flex', gap: '10px' }}>
                  <button
                    type="button"
                    className="btn-cyber-secondary"
                    onClick={() => {
                      const initial: Record<string, unknown> = {};
                      currentSchema.fields.forEach((f) => {
                        initial[f.name] = f.defaultValue;
                      });
                      setFormValues(initial);
                      setResponseOutput(null);
                    }}
                  >
                    <RotateCcw size={14} />
                    <span>Reset</span>
                  </button>

                  <button
                    type="submit"
                    className="btn-cyber-primary"
                    disabled={loading}
                  >
                    <Send size={14} />
                    <span>{loading ? 'Submitting...' : 'Apply Configuration Transaction'}</span>
                  </button>
                </div>
              </div>
            </form>
          </section>

          {/* Chapter 3: Transactional Response Feedback */}
          <section id="config-feedback" className="scrollstory-section">
            <div className="story-step-badge">
              CHAPTER 03 // AUTHORITATIVE ENFORCEMENT AUDIT RECEIPT
            </div>
            {loading ? (
              <div className="cyber-card story-card-narrative" style={{ padding: '18px' }} aria-busy="true">
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '12px' }}>
                  <Skeleton variant="circular" width={20} height={20} />
                  <Skeleton variant="text" width={260} height={18} />
                </div>
                <Skeleton variant="text" width="85%" height={14} style={{ marginBottom: '12px' }} />
                <Skeleton variant="rectangular" width="100%" height={90} borderRadius="6px" />
              </div>
            ) : responseOutput ? (
              <div className="cyber-card story-card-narrative" style={{
                padding: '18px',
                borderColor: responseOutput.success ? 'var(--emerald-border)' : 'var(--rose-border)',
                backgroundColor: responseOutput.success ? 'var(--glass-status-op-bg)' : 'var(--glass-status-err-bg)',
              }}>
                <div style={{ display: 'flex', alignItems: 'center', gap: '10px', marginBottom: '8px' }}>
                  {responseOutput.success ? (
                    <CheckCircle size={20} color="var(--emerald-success)" />
                  ) : (
                    <AlertTriangle size={20} color="var(--rose-danger)" />
                  )}
                  <span style={{
                    fontSize: '0.9rem',
                    fontWeight: 700,
                    color: responseOutput.success ? 'var(--emerald-success)' : 'var(--rose-danger)',
                    fontFamily: 'var(--font-mono)',
                  }}>
                    {responseOutput.success ? 'TRANSACTION CONFIRMED (HTTP 200)' : 'TRANSACTION REJECTED (BACKEND POLICY)'}
                  </span>
                </div>
                <p style={{ fontSize: '0.8rem', color: 'var(--text-main)', marginBottom: responseOutput.data ? '10px' : '0' }}>
                  {responseOutput.message}
                </p>
                {Boolean(responseOutput.data) && (
                  <div className="code-box">
                    {JSON.stringify(responseOutput.data, null, 2)}
                  </div>
                )}
              </div>
            ) : (
              <div className="cyber-card" style={{ padding: '20px', textAlign: 'center', color: 'var(--text-muted)', fontSize: '0.8rem', fontFamily: 'var(--font-mono)' }}>
                EXECUTE ANY CONFIGURATION MUTATION IN CHAPTER 02 TO AUDIT THE CRYPTOGRAPHIC RECEIPT HERE
              </div>
            )}
          </section>
        </div>
      </div>

      {/* Confirmation Modal */}
      <ConfirmModal
        isOpen={isConfirmOpen}
        title="Confirm Authoritative Configuration Mutation"
        description={`You are proposing a live security configuration change to ${currentSchema.submitEndpoint}. This will be authoritatively validated and enforced by the Walmerklx Mesh Sidecar. Confirm change?`}
        confirmLabel="Execute Mutation"
        isDanger={currentSchema.id === 'soar_containment'}
        onConfirm={executeBackendSubmission}
        onCancel={() => setIsConfirmOpen(false)}
      />
    </div>
  );
};
