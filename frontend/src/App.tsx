import React from 'react';
import { BrowserRouter, Navigate, Route, Routes } from 'react-router-dom';
import { SidebarLayout } from './components/layout/SidebarLayout';
import { ErrorBoundary } from './components/ui/ErrorBoundary';
import { LoadingSkeleton } from './components/ui/Skeleton';
import { AuthProvider } from './contexts/AuthContext';
import { ThemeProvider } from './contexts/ThemeContext';
import { ToastProvider } from './contexts/ToastContext';
import { SecurityDashboard } from './dashboards/SecurityDashboard';
import { useAuth } from './hooks/useContexts';
import { AdminPage } from './pages/AdminPage';
import { AlertsPage } from './pages/AlertsPage';
import { AnomalyDetectionPage } from './pages/AnomalyDetectionPage';
import { AssetsPage } from './pages/AssetsPage';
import { AuditLogsPage } from './pages/AuditLogsPage';
import { ExplainableAIPage } from './pages/ExplainableAIPage';
import { IncidentsPage } from './pages/IncidentsPage';
import { IntrusionDetectionPage } from './pages/IntrusionDetectionPage';
import { LoginPage } from './pages/LoginPage';
import { MalwareClassifierPage } from './pages/MalwareClassifierPage';
import { ModelsPage } from './pages/ModelsPage';
import { NetworkMonitoringPage } from './pages/NetworkMonitoringPage';
import { PhishingAnalyzerPage } from './pages/PhishingAnalyzerPage';
import { RegisterPage } from './pages/RegisterPage';
import { ReportsPage } from './pages/ReportsPage';
import { ResetPasswordPage } from './pages/ResetPasswordPage';
import { SessionsPage } from './pages/SessionsPage';
import { SettingsPage } from './pages/SettingsPage';
import { ThreatIntelPage } from './pages/ThreatIntelPage';
import { UserBehaviorPage } from './pages/UserBehaviorPage';
import { VulnerabilitiesPage } from './pages/VulnerabilitiesPage';

function ProtectedRoute({ children }: { children: React.ReactNode }) {
  const { user, loading } = useAuth();
  if (loading) {
    return (
      <div className="p-8">
        <LoadingSkeleton />
      </div>
    );
  }
  if (!user) {
    return <Navigate to="/login" replace />;
  }
  return <>{children}</>;
}

function AdminRoute({ children }: { children: React.ReactNode }) {
  const { isAdmin } = useAuth();
  if (!isAdmin) {
    return <Navigate to="/" replace />;
  }
  return <>{children}</>;
}

export function App() {
  return (
    <ErrorBoundary>
    <ThemeProvider>
      <ToastProvider>
        <AuthProvider>
          <BrowserRouter>
            <Routes>
              <Route path="/login" element={<LoginPage />} />
              <Route path="/register" element={<RegisterPage />} />
              <Route path="/reset-password" element={<ResetPasswordPage />} />
              <Route
                element={
                  <ProtectedRoute>
                    <SidebarLayout />
                  </ProtectedRoute>
                }
              >
                <Route path="/" element={<SecurityDashboard />} />
                <Route path="/traffic" element={<NetworkMonitoringPage />} />
                <Route path="/monitoring" element={<NetworkMonitoringPage />} />
                <Route path="/intrusion" element={<IntrusionDetectionPage />} />
                <Route path="/anomalies" element={<AnomalyDetectionPage />} />
                <Route path="/explainable-ai" element={<ExplainableAIPage />} />
                <Route path="/explainability" element={<ExplainableAIPage />} />
                <Route path="/phishing" element={<PhishingAnalyzerPage />} />
                <Route path="/malware" element={<MalwareClassifierPage />} />
                <Route path="/uba" element={<UserBehaviorPage />} />
                <Route path="/alerts" element={<AlertsPage />} />
                <Route path="/incidents" element={<IncidentsPage />} />
                <Route path="/assets" element={<AssetsPage />} />
                <Route path="/vulnerabilities" element={<VulnerabilitiesPage />} />
                <Route path="/threat-intel" element={<ThreatIntelPage />} />
                <Route path="/intelligence" element={<ThreatIntelPage />} />
                <Route path="/models" element={<ModelsPage />} />
                <Route path="/reports" element={<ReportsPage />} />
                <Route path="/audit-logs" element={<AuditLogsPage />} />
                <Route path="/audit" element={<AuditLogsPage />} />
                <Route path="/sessions" element={<SessionsPage />} />
                <Route path="/settings" element={<SettingsPage />} />
                <Route
                  path="/admin"
                  element={
                    <AdminRoute>
                      <AdminPage />
                    </AdminRoute>
                  }
                />
              </Route>
              <Route path="*" element={<Navigate to="/" replace />} />
            </Routes>
          </BrowserRouter>
        </AuthProvider>
      </ToastProvider>
    </ThemeProvider>
    </ErrorBoundary>
  );
}

export default App;
