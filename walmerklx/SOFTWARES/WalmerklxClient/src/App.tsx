import { useState, useEffect, useCallback } from 'react';
import { Sidebar } from './components/Sidebar';
import type { ScreenId } from './components/Sidebar';
import { Header } from './components/Header';
import { SystemOverviewView } from './views/SystemOverviewView';
import { AgentRegistryView } from './views/AgentRegistryView';
import { AgentTopologyView } from './views/AgentTopologyView';
import { ConnectionManagerView } from './views/ConnectionManagerView';
import { SecurityPoliciesView } from './views/SecurityPoliciesView';
import { IdentityTrustView } from './views/IdentityTrustView';
import { AttackSimulationView } from './views/AttackSimulationView';
import { ProvenanceLedgerView } from './views/ProvenanceLedgerView';
import { SoarIncidentsView } from './views/SoarIncidentsView';
import { ConfigurationCenterView } from './views/ConfigurationCenterView';
import { AuditActivityView } from './views/AuditActivityView';
import { SystemDiagnosticsView } from './views/SystemDiagnosticsView';
import { SettingsView } from './views/SettingsView';
import { SetupWizardView } from './views/SetupWizardView';
import { apiClient } from './services/apiClient';
import { wsService } from './services/websocketService';
import './index.css';

export function App() {
  const [isStandaloneSetup, setIsStandaloneSetup] = useState<boolean>(() => {
    const params = new URLSearchParams(window.location.search);
    return params.get('mode') === 'setup' || window.location.hash === '#setup';
  });

  const [currentScreen, setCurrentScreen] = useState<ScreenId>(() => {
    return localStorage.getItem('walmerklx_setup_completed') === 'true' ? 'overview' : 'setup';
  });

  useEffect(() => {
    apiClient.isSetupMode().then((standalone) => {
      if (standalone) setIsStandaloneSetup(true);
    });
  }, []);
  const [isMeshOnline, setIsMeshOnline] = useState(false);
  const [isPlaygroundOnline, setIsPlaygroundOnline] = useState(false);
  const [isWsConnected, setIsWsConnected] = useState(false);
  const [dagIntegrity, setDagIntegrity] = useState('VALID');
  const [quarantinedCount, setQuarantinedCount] = useState(0);
  const [isRefreshing, setIsRefreshing] = useState(false);
  const [lastSyncTime, setLastSyncTime] = useState(() => Date.now());
  const [theme, setTheme] = useState<'dark' | 'light'>(() => {
    const saved = localStorage.getItem('walmerklx_theme');
    return (saved === 'light' || saved === 'dark') ? saved : 'dark';
  });

  useEffect(() => {
    document.documentElement.setAttribute('data-theme', theme);
    localStorage.setItem('walmerklx_theme', theme);
  }, [theme]);

  const toggleTheme = useCallback(() => {
    setTheme((prev) => (prev === 'light' ? 'dark' : 'light'));
  }, []);

  const syncBackend = useCallback(async () => {
    setIsRefreshing(true);
    try {
      const [healthRes, statusRes, agentsRes] = await Promise.all([
        apiClient.getHealth(),
        apiClient.getSystemStatus(),
        apiClient.getAgents(),
      ]);

      setIsMeshOnline(healthRes.success);
      setIsPlaygroundOnline(agentsRes.success);

      if (statusRes.success && statusRes.data) {
        setDagIntegrity(statusRes.data.dag_integrity || 'VALID');
        setQuarantinedCount(statusRes.data.quarantined_agents_count || 0);
      }
      setLastSyncTime(Date.now());
    } catch {
      setIsMeshOnline(false);
      setIsPlaygroundOnline(false);
    } finally {
      setIsRefreshing(false);
    }
  }, []);

  useEffect(() => {
    syncBackend();

    // Monitor WebSocket connection state
    const unsubscribeWs = wsService.onStatusChange((connected) => {
      setIsWsConnected(connected);
    });

    // Background sync polling every 12 seconds
    const interval = setInterval(syncBackend, 12000);

    return () => {
      unsubscribeWs();
      clearInterval(interval);
    };
  }, [syncBackend]);

  const renderActiveView = () => {
    switch (currentScreen) {
      case 'setup':
        return <SetupWizardView onComplete={() => setCurrentScreen('overview')} />;
      case 'overview':
        return <SystemOverviewView />;
      case 'agents':
        return <AgentRegistryView />;
      case 'topology':
        return <AgentTopologyView />;
      case 'connect':
        return <ConnectionManagerView />;
      case 'policies':
        return <SecurityPoliciesView />;
      case 'identity':
        return <IdentityTrustView />;
      case 'attacks':
        return <AttackSimulationView />;
      case 'provenance':
        return <ProvenanceLedgerView />;
      case 'soar':
        return <SoarIncidentsView />;
      case 'config':
        return <ConfigurationCenterView />;
      case 'audit':
        return <AuditActivityView />;
      case 'diagnostics':
        return <SystemDiagnosticsView />;
      case 'settings':
        return <SettingsView />;
      default:
        return <SystemOverviewView />;
    }
  };

  if (isStandaloneSetup) {
    return (
      <div style={{
        display: 'flex',
        flexDirection: 'column',
        height: '100vh',
        width: '100vw',
        backgroundColor: 'var(--color-bg)',
        overflowY: 'auto',
        position: 'relative',
      }}>
        {/* Ambient Liquid Glass Wallpaper Backdrop */}
        <div className="app-liquid-bg" aria-hidden="true" />
        <div style={{ position: 'relative', zIndex: 1, flex: 1, padding: '16px' }}>
          <SetupWizardView
            isStandalone={true}
            isInitialSetup={true}
            onComplete={() => {
              setIsStandaloneSetup(false);
              setCurrentScreen('overview');
            }}
          />
        </div>
      </div>
    );
  }

  return (
    <div style={{ display: 'flex', height: '100vh', width: '100vw', backgroundColor: 'var(--color-bg)', overflow: 'hidden', position: 'relative' }}>
      {/* Ambient Liquid Glass Wallpaper Backdrop */}
      <div className="app-liquid-bg" aria-hidden="true" />

      {/* Sidebar Navigation */}
      <Sidebar
        currentScreen={currentScreen}
        onSelectScreen={setCurrentScreen}
        isMeshOnline={isMeshOnline}
        quarantinedCount={quarantinedCount}
      />

      {/* Main Content Area */}
      <div style={{ flex: 1, minWidth: 0, display: 'flex', flexDirection: 'column', height: '100vh', overflow: 'hidden', position: 'relative', zIndex: 1 }}>
        <Header
          currentScreen={currentScreen}
          isMeshOnline={isMeshOnline}
          isPlaygroundOnline={isPlaygroundOnline}
          isWsConnected={isWsConnected}
          dagIntegrity={dagIntegrity}
          isRefreshing={isRefreshing}
          lastSyncTime={lastSyncTime}
          onRefresh={syncBackend}
          theme={theme}
          onToggleTheme={toggleTheme}
        />

        <main style={{ flex: 1, minWidth: 0, overflowY: 'auto' }}>
          {renderActiveView()}
        </main>
      </div>
    </div>
  );
}

export default App;
