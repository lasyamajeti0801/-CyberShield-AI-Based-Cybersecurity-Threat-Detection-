import React, { useCallback, useEffect, useState } from 'react';
import { AlertTriangle, Check, CheckCircle2, Plus } from 'lucide-react';
import { ColumnDef, DataTable } from '../components/ui/DataTable';
import { SeverityBadge } from '../components/ui/SeverityBadge';
import { LoadingSkeleton } from '../components/ui/Skeleton';
import { useAuth, useToast } from '../hooks/useContexts';
import api from '../services/api';
import { PaginatedResponse, SecurityAlert } from '../types';

export function AlertsPage() {
  const { canWrite } = useAuth();
  const { showToast } = useToast();
  const [alerts, setAlerts] = useState<SecurityAlert[]>([]);
  const [loading, setLoading] = useState(true);
  const [title, setTitle] = useState('');
  const [severity, setSeverity] = useState<'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW' | 'INFO'>('HIGH');
  const [sourceIp, setSourceIp] = useState('10.0.12.44');
  const [targetAsset, setTargetAsset] = useState('edge-fw-01');

  const loadAlerts = useCallback(async () => {
    try {
      const res = await api.get<PaginatedResponse<SecurityAlert>>('/alerts/');
      setAlerts(res.data.results);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadAlerts();
  }, [loadAlerts]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post('/alerts/', {
        title,
        severity,
        source_ip: sourceIp,
        target_asset: targetAsset,
        category: 'INTRUSION',
        confidence_score: 0.91,
      });
      setTitle('');
      showToast('Security alert created & broadcast.', 'success');
      await loadAlerts();
    } catch {
      showToast('Failed to create alert.', 'error');
    }
  };

  const handleAck = async (id: string) => {
    await api.post(`/alerts/${id}/acknowledge/`);
    showToast('Alert acknowledged.', 'info');
    await loadAlerts();
  };

  const handleResolve = async (id: string) => {
    await api.post(`/alerts/${id}/resolve/`, {
      resolution_note: 'Verified and mitigated by SOC analyst.',
    });
    showToast('Alert resolved.', 'success');
    await loadAlerts();
  };

  const columns: ColumnDef<SecurityAlert>[] = [
    { key: 'sev', header: 'Severity', render: (r) => <SeverityBadge value={r.severity} /> },
    { key: 'title', header: 'Alert Title', render: (r) => <span className="font-medium">{r.title}</span> },
    { key: 'src', header: 'Source IP', render: (r) => <span className="font-mono text-xs">{r.source_ip || '-'}</span> },
    { key: 'asset', header: 'Target Asset', render: (r) => r.target_asset || '-' },
    { key: 'status', header: 'Status', render: (r) => <SeverityBadge value={r.status} /> },
    {
      key: 'actions',
      header: 'Actions',
      render: (r) =>
        canWrite ? (
          <div className="flex items-center gap-2">
            {r.status === 'OPEN' && (
              <button
                type="button"
                onClick={() => void handleAck(r.id)}
                className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs bg-purple-500/15 text-purple-400 border border-purple-500/30 hover:bg-purple-500/25"
              >
                <Check className="w-3.5 h-3.5" />
                Acknowledge
              </button>
            )}
            {r.status !== 'RESOLVED' && (
              <button
                type="button"
                onClick={() => void handleResolve(r.id)}
                className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs bg-emerald-500/15 text-emerald-400 border border-emerald-500/30 hover:bg-emerald-500/25"
              >
                <CheckCircle2 className="w-3.5 h-3.5" />
                Resolve
              </button>
            )}
          </div>
        ) : (
          <span className="text-xs text-slate-400">Read-only</span>
        ),
    },
  ];

  if (loading) return <LoadingSkeleton />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Real-Time Security Alerts</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Monitor, acknowledge, and resolve Critical, High, Medium, Low, and Informational alerts.
        </p>
      </div>

      {canWrite && (
        <form
          onSubmit={(e) => void handleCreate(e)}
          className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5 grid grid-cols-1 sm:grid-cols-5 gap-3 items-end"
        >
          <div className="sm:col-span-2">
            <label className="block text-xs text-slate-400 mb-1">Alert Title</label>
            <input
              required
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              placeholder="Suspicious outbound C2 beacon"
              className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
          </div>
          <div>
            <label className="block text-xs text-slate-400 mb-1">Severity</label>
            <select
              value={severity}
              onChange={(e) =>
                setSeverity(e.target.value as 'CRITICAL' | 'HIGH' | 'MEDIUM' | 'LOW' | 'INFO')
              }
              className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            >
              <option value="CRITICAL">CRITICAL</option>
              <option value="HIGH">HIGH</option>
              <option value="MEDIUM">MEDIUM</option>
              <option value="LOW">LOW</option>
              <option value="INFO">INFO</option>
            </select>
          </div>
          <div>
            <label className="block text-xs text-slate-400 mb-1">Source IP / Asset</label>
            <div className="flex gap-1.5">
              <input
                value={sourceIp}
                onChange={(e) => setSourceIp(e.target.value)}
                className="w-1/2 px-2 py-2 text-xs rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
              />
              <input
                value={targetAsset}
                onChange={(e) => setTargetAsset(e.target.value)}
                className="w-1/2 px-2 py-2 text-xs rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
              />
            </div>
          </div>
          <button
            type="submit"
            className="inline-flex items-center justify-center gap-1.5 px-4 py-2 rounded-xl text-sm font-semibold bg-gradient-to-r from-cyan-500 to-purple-600 text-white"
          >
            <Plus className="w-4 h-4" />
            Create Alert
          </button>
        </form>
      )}

      <div className="flex items-center gap-2 text-xs text-slate-400">
        <AlertTriangle className="w-4 h-4 text-amber-400" />
        <span>Total alerts loaded: {alerts.length}</span>
      </div>

      <DataTable
        data={alerts}
        columns={columns}
        filterKey="severity"
        filterOptions={['CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'INFO']}
        searchPlaceholder="Search alerts by title, IP, asset, or status..."
      />
    </div>
  );
}
