import React, { useEffect, useState } from 'react';
import { NavLink, Outlet, useNavigate } from 'react-router-dom';
import {
  Activity,
  AlertTriangle,
  BarChart3,
  Bell,
  Brain,
  Bug,
  Cpu,
  FileText,
  FolderSearch,
  Globe,
  HardDrive,
  History,
  KeyRound,
  LayoutDashboard,
  LogOut,
  MailWarning,
  Menu,
  Moon,
  Settings,
  Shield,
  ShieldAlert,
  Sun,
  UserCheck,
  Users,
  X,
} from 'lucide-react';
import { useAuth, useTheme, useToast } from '../../hooks/useContexts';
import { getWebSocketUrl } from '../../services/api';

interface NavItem {
  to: string;
  label: string;
  icon: React.ComponentType<{ className?: string }>;
  adminOnly?: boolean;
}

const NAV_GROUPS: Array<{ title: string; items: NavItem[] }> = [
  {
    title: 'Operations',
    items: [
      { to: '/', label: 'SOC Dashboard', icon: LayoutDashboard },
      { to: '/traffic', label: 'Network Traffic', icon: Activity },
      { to: '/alerts', label: 'Security Alerts', icon: Bell },
      { to: '/incidents', label: 'Incidents', icon: ShieldAlert },
    ],
  },
  {
    title: 'AI Threat Engines',
    items: [
      { to: '/intrusion', label: 'Intrusion Detection', icon: Shield },
      { to: '/anomalies', label: 'Anomaly Detection', icon: BarChart3 },
      { to: '/explainable-ai', label: 'Explainable AI', icon: Brain },
      { to: '/phishing', label: 'Phishing Analyzer', icon: MailWarning },
      { to: '/malware', label: 'Malware Metadata', icon: FolderSearch },
      { to: '/uba', label: 'User Behavior (UBA)', icon: UserCheck },
    ],
  },
  {
    title: 'Posture & Intelligence',
    items: [
      { to: '/assets', label: 'Asset Inventory', icon: HardDrive },
      { to: '/vulnerabilities', label: 'Vulnerabilities', icon: Bug },
      { to: '/threat-intel', label: 'Threat Intelligence', icon: Globe },
      { to: '/models', label: 'Model Management', icon: Cpu },
    ],
  },
  {
    title: 'Governance',
    items: [
      { to: '/reports', label: 'Reports & Export', icon: FileText },
      { to: '/audit-logs', label: 'Audit Logs', icon: History },
      { to: '/sessions', label: 'My Sessions', icon: KeyRound },
      { to: '/settings', label: 'Settings', icon: Settings },
      { to: '/admin', label: 'Administration', icon: Users, adminOnly: true },
    ],
  },
];

export function SidebarLayout({ children }: { children?: React.ReactNode }) {
  const { user, logout, isAdmin } = useAuth();
  const { theme, toggleTheme } = useTheme();
  const { showToast } = useToast();
  const navigate = useNavigate();
  const [mobileOpen, setMobileOpen] = useState(false);
  const [wsConnected, setWsConnected] = useState(false);

  useEffect(() => {
    let ws: WebSocket | null = null;
    try {
      ws = new WebSocket(getWebSocketUrl('/ws/alerts/'));
      ws.onopen = () => setWsConnected(true);
      ws.onclose = () => setWsConnected(false);
      ws.onerror = () => setWsConnected(false);
      ws.onmessage = (ev) => {
        try {
          const payload = JSON.parse(ev.data);
          if (payload.type === 'security_alert' && payload.alert) {
            showToast(
              `[${payload.alert.severity}] ${payload.alert.title}`,
              payload.alert.severity === 'CRITICAL' ? 'error' : 'warning',
            );
          }
        } catch {
          // ignore malformed messages
        }
      };
    } catch {
      setWsConnected(false);
    }
    return () => {
      if (ws && ws.readyState === WebSocket.OPEN) {
        ws.close();
      }
    };
  }, [showToast]);

  const handleLogout = async () => {
    await logout();
    navigate('/login');
  };

  const renderNav = () => (
    <nav className="flex-1 overflow-y-auto px-3 py-4 space-y-5" aria-label="Main navigation">
      {NAV_GROUPS.map((group) => {
        const visibleItems = group.items.filter((i) => !i.adminOnly || isAdmin);
        if (visibleItems.length === 0) return null;
        return (
          <div key={group.title}>
            <p className="px-3 mb-2 text-[11px] font-semibold uppercase tracking-wider text-slate-400 dark:text-slate-500">
              {group.title}
            </p>
            <div className="space-y-1">
              {visibleItems.map((item) => {
                const Icon = item.icon;
                return (
                  <NavLink
                    key={item.to}
                    to={item.to}
                    end={item.to === '/'}
                    onClick={() => setMobileOpen(false)}
                    className={({ isActive }) =>
                      `flex items-center gap-3 px-3 py-2 rounded-xl text-sm font-medium transition-all ${
                        isActive
                          ? 'bg-gradient-to-r from-cyan-500/20 to-purple-500/20 text-cyan-600 dark:text-cyan-300 border border-cyan-500/30 shadow-sm'
                          : 'text-slate-600 dark:text-slate-300 hover:bg-slate-100 dark:hover:bg-slate-800/60'
                      }`
                    }
                  >
                    <Icon className="w-4 h-4 shrink-0" />
                    <span>{item.label}</span>
                  </NavLink>
                );
              })}
            </div>
          </div>
        );
      })}
    </nav>
  );

  return (
    <div className="min-h-screen flex bg-slate-50 dark:bg-cyber-black text-slate-900 dark:text-slate-100">
      {/* Desktop Sidebar */}
      <aside className="hidden lg:flex lg:flex-col w-64 shrink-0 border-r border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/95">
        <div className="flex items-center gap-3 px-5 py-4 border-b border-slate-200 dark:border-cyber-border">
          <div className="p-2 rounded-xl bg-gradient-to-br from-cyan-500/20 to-purple-600/20 border border-cyan-500/30 text-cyan-400">
            <Shield className="w-6 h-6" />
          </div>
          <div>
            <h1 className="font-bold text-base tracking-tight">CyberShield</h1>
            <p className="text-[11px] text-purple-500 dark:text-purple-400 font-medium">
              AI Threat Defense
            </p>
          </div>
        </div>
        {renderNav()}
      </aside>

      {/* Mobile Drawer */}
      {mobileOpen && (
        <div className="fixed inset-0 z-50 lg:hidden flex">
          <div
            className="fixed inset-0 bg-black/60 backdrop-blur-sm"
            onClick={() => setMobileOpen(false)}
          />
          <aside className="relative z-10 w-72 max-w-full flex flex-col bg-white dark:bg-cyber-navy border-r border-cyber-border">
            <div className="flex items-center justify-between px-5 py-4 border-b border-slate-200 dark:border-cyber-border">
              <div className="flex items-center gap-2.5">
                <Shield className="w-6 h-6 text-cyan-400" />
                <span className="font-bold">CyberShield</span>
              </div>
              <button
                type="button"
                onClick={() => setMobileOpen(false)}
                aria-label="Close navigation menu"
                className="p-1.5 rounded-lg hover:bg-slate-800/40"
              >
                <X className="w-5 h-5" />
              </button>
            </div>
            {renderNav()}
          </aside>
        </div>
      )}

      {/* Main Content */}
      <div className="flex-1 flex flex-col min-w-0">
        <header className="sticky top-0 z-30 flex items-center justify-between gap-4 px-4 sm:px-6 py-3 border-b border-slate-200 dark:border-cyber-border bg-white/80 dark:bg-cyber-navy/80 backdrop-blur">
          <div className="flex items-center gap-3">
            <button
              type="button"
              onClick={() => setMobileOpen(true)}
              className="lg:hidden p-2 rounded-xl border border-slate-200 dark:border-cyber-border"
              aria-label="Open navigation menu"
            >
              <Menu className="w-5 h-5" />
            </button>
            <div className="flex items-center gap-2 text-xs font-medium px-3 py-1 rounded-full border border-slate-200 dark:border-cyber-border bg-slate-100 dark:bg-cyber-black/60">
              <span
                className={`w-2 h-2 rounded-full ${wsConnected ? 'bg-emerald-400 animate-pulse' : 'bg-amber-400'}`}
              />
              <span>{wsConnected ? 'Live Alert Stream Active' : 'Polling / Standby'}</span>
            </div>
          </div>

          <div className="flex items-center gap-2 sm:gap-3">
            <button
              type="button"
              onClick={toggleTheme}
              aria-label="Toggle light or dark theme"
              className="p-2 rounded-xl border border-slate-200 dark:border-cyber-border hover:border-cyan-500/40 transition-colors"
            >
              {theme === 'dark' ? (
                <Sun className="w-4 h-4 text-amber-400" />
              ) : (
                <Moon className="w-4 h-4 text-purple-600" />
              )}
            </button>

            <button
              type="button"
              onClick={() => navigate('/alerts')}
              aria-label="View alerts"
              className="p-2 rounded-xl border border-slate-200 dark:border-cyber-border hover:border-cyan-500/40 transition-colors"
            >
              <AlertTriangle className="w-4 h-4 text-cyan-400" />
            </button>

            {user && (
              <div className="hidden sm:flex flex-col text-right mr-1">
                <span className="text-xs font-semibold">{user.username}</span>
                <span className="text-[11px] text-purple-500 dark:text-purple-400">
                  {user.role_display}
                </span>
              </div>
            )}

            <button
              type="button"
              onClick={handleLogout}
              className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold border border-rose-500/30 bg-rose-500/10 text-rose-500 dark:text-rose-400 hover:bg-rose-500/20 transition-colors"
            >
              <LogOut className="w-3.5 h-3.5" />
              <span className="hidden sm:inline">Logout</span>
            </button>
          </div>
        </header>

        <main className="flex-1 p-4 sm:p-6 max-w-7xl w-full mx-auto">
          {children ?? <Outlet />}
        </main>
      </div>
    </div>
  );
}
