import React, { useEffect, useState } from 'react';
import { Settings } from 'lucide-react';
import { LoadingSkeleton } from '../components/ui/Skeleton';
import { useAuth, useToast } from '../hooks/useContexts';
import api from '../services/api';
import { SystemConfig } from '../types';

export function SettingsPage() {
  const { isAdmin } = useAuth();
  const { showToast } = useToast();
  const [config, setConfig] = useState<SystemConfig | null>(null);
  const [loading, setLoading] = useState(true);
  const [saving, setSaving] = useState(false);

  useEffect(() => {
    void api
      .get<SystemConfig>('/audit/settings/')
      .then((res) => setConfig(res.data))
      .finally(() => setLoading(false));
  }, []);

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!config) return;
    setSaving(true);
    try {
      const res = await api.patch<SystemConfig>('/audit/settings/', config);
      setConfig(res.data);
      showToast('System configuration saved.', 'success');
    } catch {
      showToast('Only Security Administrators can update configuration.', 'error');
    } finally {
      setSaving(false);
    }
  };

  if (loading || !config) return <LoadingSkeleton />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Settings & Detection Configuration</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Configure organization metadata, anomaly thresholds, risk score weights, retention, and notification policies.
        </p>
      </div>

      <form
        onSubmit={(e) => void handleSave(e)}
        className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-6 space-y-5 max-w-3xl"
      >
        <div className="flex items-center gap-2 font-semibold">
          <Settings className="w-5 h-5 text-cyan-400" />
          <span>Platform Policy & Thresholds</span>
        </div>

        <div className="grid grid-cols-1 sm:grid-cols-2 gap-4">
          <div className="sm:col-span-2">
            <label className="block text-xs text-slate-400 mb-1">Organization Name</label>
            <input
              disabled={!isAdmin}
              value={config.organization_name}
              onChange={(e) => setConfig({ ...config, organization_name: e.target.value })}
              className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
          </div>
          <div>
            <label className="block text-xs text-slate-400 mb-1">Anomaly Threshold (0-1)</label>
            <input
              type="number"
              step="0.01"
              min="0.1"
              max="0.99"
              disabled={!isAdmin}
              value={config.anomaly_threshold}
              onChange={(e) =>
                setConfig({ ...config, anomaly_threshold: Number(e.target.value) })
              }
              className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
          </div>
          <div>
            <label className="block text-xs text-slate-400 mb-1">Data Retention (Days)</label>
            <input
              type="number"
              min="7"
              max="3650"
              disabled={!isAdmin}
              value={config.data_retention_days}
              onChange={(e) =>
                setConfig({ ...config, data_retention_days: Number(e.target.value) })
              }
              className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
          </div>
          <div>
            <label className="block text-xs text-slate-400 mb-1">Threat Weight</label>
            <input
              type="number"
              step="0.05"
              disabled={!isAdmin}
              value={config.risk_weight_threat}
              onChange={(e) =>
                setConfig({ ...config, risk_weight_threat: Number(e.target.value) })
              }
              className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
          </div>
          <div>
            <label className="block text-xs text-slate-400 mb-1">Anomaly Weight</label>
            <input
              type="number"
              step="0.05"
              disabled={!isAdmin}
              value={config.risk_weight_anomaly}
              onChange={(e) =>
                setConfig({ ...config, risk_weight_anomaly: Number(e.target.value) })
              }
              className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
          </div>
        </div>

        <div className="flex flex-wrap gap-5 text-sm">
          <label className="flex items-center gap-2">
            <input
              type="checkbox"
              disabled={!isAdmin}
              checked={config.realtime_alerts_enabled}
              onChange={(e) =>
                setConfig({ ...config, realtime_alerts_enabled: e.target.checked })
              }
              className="accent-cyan-500"
            />
            Real-time WebSocket Alerts
          </label>
          <label className="flex items-center gap-2">
            <input
              type="checkbox"
              disabled={!isAdmin}
              checked={config.email_notifications}
              onChange={(e) =>
                setConfig({ ...config, email_notifications: e.target.checked })
              }
              className="accent-cyan-500"
            />
            Email Notifications
          </label>
        </div>

        {isAdmin && (
          <button
            type="submit"
            disabled={saving}
            className="px-4 py-2 rounded-xl text-sm font-semibold bg-gradient-to-r from-cyan-500 to-purple-600 text-white"
          >
            {saving ? 'Saving...' : 'Save Configuration'}
          </button>
        )}
      </form>
    </div>
  );
}
