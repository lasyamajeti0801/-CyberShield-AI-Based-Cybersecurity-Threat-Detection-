import React, { useCallback, useEffect, useState } from 'react';
import { Fingerprint } from 'lucide-react';
import { ColumnDef, DataTable } from '../components/ui/DataTable';
import { SeverityBadge } from '../components/ui/SeverityBadge';
import { useAuth, useToast } from '../hooks/useContexts';
import api from '../services/api';
import { PaginatedResponse, UserBehaviorEvent } from '../types';

export function UserBehaviorPage() {
  const { canWrite } = useAuth();
  const { showToast } = useToast();
  const [events, setEvents] = useState<UserBehaviorEvent[]>([]);
  const [form, setForm] = useState({
    username: 'jdoe',
    source_ip: '198.51.100.42',
    device_fingerprint: 'Unknown-Linux-CLI',
    location: 'Remote-External',
    login_hour: 2,
    failed_attempts: 6,
  });

  const loadData = useCallback(async () => {
    try {
      const res = await api.get<PaginatedResponse<UserBehaviorEvent>>('/analytics/uba/events/');
      setEvents(res.data.results);
    } catch {
      // ignore
    }
  }, []);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await api.post('/analytics/uba/analyze/', { records: [form] });
      const r = res.data.results?.[0];
      showToast(
        `UBA Risk: ${(r.uba_risk_score * 100).toFixed(0)}% (${r.is_anomalous ? 'ANOMALOUS' : 'NORMAL'})`,
        r.is_anomalous ? 'warning' : 'success',
      );
      await loadData();
    } catch {
      showToast('Failed to analyze authentication record.', 'error');
    }
  };

  const columns: ColumnDef<UserBehaviorEvent>[] = [
    { key: 'user', header: 'Username', render: (r) => <span className="font-semibold">{r.username}</span> },
    { key: 'ip', header: 'Source IP', render: (r) => <span className="font-mono text-xs">{r.source_ip}</span> },
    { key: 'dev', header: 'Device', render: (r) => r.device_fingerprint },
    { key: 'hr', header: 'Hour (UTC)', render: (r) => `${r.login_hour}:00` },
    { key: 'fail', header: 'Failed Logins', render: (r) => r.failed_attempts },
    { key: 'status', header: 'Assessment', render: (r) => <SeverityBadge value={r.is_anomalous ? 'THREAT' : 'NORMAL'} /> },
    { key: 'flags', header: 'Indicators', render: (r) => <span className="text-xs text-slate-400">{r.anomaly_flags.join(', ')}</span> },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">User Behavior Analytics (UBA)</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Monitor failed login spikes, unusual login hours, unexpected device changes, and IP shifts.
        </p>
      </div>

      {canWrite && (
        <form
          onSubmit={(e) => void handleAnalyze(e)}
          className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5 space-y-4"
        >
          <div className="flex items-center gap-2 font-semibold">
            <Fingerprint className="w-5 h-5 text-cyan-400" />
            <span>Analyze Authorized Auth Event</span>
          </div>
          <div className="grid grid-cols-2 sm:grid-cols-6 gap-3 text-xs">
            <input
              value={form.username}
              onChange={(e) => setForm({ ...form, username: e.target.value })}
              placeholder="Username"
              className="px-3 py-2 rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
            <input
              value={form.source_ip}
              onChange={(e) => setForm({ ...form, source_ip: e.target.value })}
              placeholder="Source IP"
              className="px-3 py-2 rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
            <input
              value={form.device_fingerprint}
              onChange={(e) => setForm({ ...form, device_fingerprint: e.target.value })}
              placeholder="Device"
              className="px-3 py-2 rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
            <input
              type="number"
              min={0}
              max={23}
              value={form.login_hour}
              onChange={(e) => setForm({ ...form, login_hour: Number(e.target.value) })}
              placeholder="Hour (0-23)"
              className="px-3 py-2 rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
            <input
              type="number"
              min={0}
              value={form.failed_attempts}
              onChange={(e) => setForm({ ...form, failed_attempts: Number(e.target.value) })}
              placeholder="Failed Logins"
              className="px-3 py-2 rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
            <button
              type="submit"
              className="py-2 rounded-xl text-sm font-semibold bg-gradient-to-r from-cyan-500 to-purple-600 text-white"
            >
              Evaluate UBA
            </button>
          </div>
        </form>
      )}

      <DataTable data={events} columns={columns} searchPlaceholder="Search user behavior events..." />
    </div>
  );
}
