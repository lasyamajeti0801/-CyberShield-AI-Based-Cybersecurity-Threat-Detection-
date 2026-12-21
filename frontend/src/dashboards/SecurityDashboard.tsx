import { useCallback, useEffect, useState } from 'react';
import {
  Activity,
  AlertOctagon,
  CheckCircle2,
  Gauge,
  RefreshCw,
  ShieldAlert,
  ShieldCheck,
} from 'lucide-react';
import {
  Area,
  AreaChart,
  Bar,
  BarChart,
  CartesianGrid,
  Cell,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { RiskGauge } from '../components/ui/RiskGauge';
import { SeverityBadge } from '../components/ui/SeverityBadge';
import { LoadingSkeleton } from '../components/ui/Skeleton';
import { StatCard } from '../components/ui/StatCard';
import { useAuth, useToast } from '../hooks/useContexts';
import api from '../services/api';
import { DashboardSummary } from '../types';

const SEVERITY_COLORS: Record<string, string> = {
  CRITICAL: '#f43f5e',
  HIGH: '#f97316',
  MEDIUM: '#eab308',
  LOW: '#06b6d4',
  INFO: '#8b5cf6',
};

export function SecurityDashboard() {
  const { canWrite } = useAuth();
  const { showToast } = useToast();
  const [data, setData] = useState<DashboardSummary | null>(null);
  const [loading, setLoading] = useState(true);
  const [recalculating, setRecalculating] = useState(false);

  const loadDashboard = useCallback(async () => {
    try {
      const res = await api.get<DashboardSummary>('/analytics/dashboard/');
      setData(res.data);
    } catch {
      showToast('Failed to load SOC dashboard telemetry.', 'error');
    } finally {
      setLoading(false);
    }
  }, [showToast]);

  useEffect(() => {
    void loadDashboard();
  }, [loadDashboard]);

  const handleRecalculateRisk = async () => {
    setRecalculating(true);
    try {
      await api.post('/analytics/risk-score/');
      await loadDashboard();
      showToast('Security risk score recalculated.', 'success');
    } catch {
      showToast('Could not recalculate risk score.', 'error');
    } finally {
      setRecalculating(false);
    }
  };

  if (loading || !data) {
    return <LoadingSkeleton rows={6} />;
  }

  const { kpis } = data;
  const trendMap = new Map<string, { date: string; THREAT: number; NORMAL: number }>();
  for (const row of data.detection_trends) {
    const entry = trendMap.get(row.date) || { date: row.date, THREAT: 0, NORMAL: 0 };
    if (row.prediction === 'THREAT') {
      entry.THREAT += row.count;
    } else {
      entry.NORMAL += row.count;
    }
    trendMap.set(row.date, entry);
  }
  const trendSeries = Array.from(trendMap.values());

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight">Security Operations Dashboard</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Real-time threat posture, detection trends, incidents, and measured ML performance.
          </p>
        </div>
        <div className="flex items-center gap-3">
          {canWrite && (
            <button
              type="button"
              onClick={() => void handleRecalculateRisk()}
              disabled={recalculating}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-semibold bg-gradient-to-r from-cyan-500 to-purple-600 text-white hover:opacity-95 disabled:opacity-60"
            >
              <RefreshCw className={`w-4 h-4 ${recalculating ? 'animate-spin' : ''}`} />
              Recalculate Risk Score
            </button>
          )}
        </div>
      </div>

      <div className="grid grid-cols-1 sm:grid-cols-2 xl:grid-cols-3 gap-4">
        <StatCard
          title="Total Monitored Events"
          value={kpis.total_monitored_events.toLocaleString()}
          subtitle="Authorized network telemetry logs"
          icon={Activity}
          accent="cyan"
        />
        <StatCard
          title="Detected Threats"
          value={kpis.detected_threats.toLocaleString()}
          subtitle="AI-flagged suspicious & intrusion flows"
          icon={ShieldAlert}
          accent="rose"
        />
        <StatCard
          title="Critical Alerts"
          value={kpis.critical_alerts.toLocaleString()}
          subtitle="High-priority SOC notifications"
          icon={AlertOctagon}
          accent="amber"
        />
        <StatCard
          title="Active Incidents"
          value={kpis.active_incidents.toLocaleString()}
          subtitle="Open, investigating, or contained"
          icon={ShieldCheck}
          accent="purple"
        />
        <StatCard
          title="Resolved Incidents"
          value={kpis.resolved_incidents.toLocaleString()}
          subtitle="Closed with documented remediation"
          icon={CheckCircle2}
          accent="emerald"
        />
        <StatCard
          title="Network Risk Score"
          value={`${kpis.network_risk_score} / 100`}
          subtitle={`Current posture: ${kpis.risk_level}`}
          icon={Gauge}
          accent={kpis.network_risk_score >= 60 ? 'rose' : 'cyan'}
        />
      </div>

      <RiskGauge
        score={data.risk_breakdown.overall_score}
        level={data.risk_breakdown.risk_level}
        components={data.risk_breakdown.components}
      />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5">
          <h2 className="text-base font-semibold mb-4">Detection Trends</h2>
          <div className="h-64">
            {trendSeries.length === 0 ? (
              <div className="h-full flex items-center justify-center text-sm text-slate-400">
                No detection trend records yet. Run AI Intrusion Detection to populate trends.
              </div>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <AreaChart data={trendSeries}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="date" stroke="#94a3b8" fontSize={12} />
                  <YAxis stroke="#94a3b8" fontSize={12} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#0a0f1e',
                      borderColor: '#1e293b',
                      borderRadius: '12px',
                    }}
                  />
                  <Area
                    type="monotone"
                    dataKey="THREAT"
                    stroke="#f43f5e"
                    fill="#f43f5e"
                    fillOpacity={0.25}
                  />
                  <Area
                    type="monotone"
                    dataKey="NORMAL"
                    stroke="#06b6d4"
                    fill="#06b6d4"
                    fillOpacity={0.2}
                  />
                </AreaChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5">
          <h2 className="text-base font-semibold mb-4">Alert Severity Distribution</h2>
          <div className="h-64">
            {data.threat_severity_distribution.length === 0 ? (
              <div className="h-full flex items-center justify-center text-sm text-slate-400">
                No alert severity records yet.
              </div>
            ) : (
              <ResponsiveContainer width="100%" height="100%">
                <BarChart data={data.threat_severity_distribution}>
                  <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                  <XAxis dataKey="severity" stroke="#94a3b8" fontSize={12} />
                  <YAxis stroke="#94a3b8" fontSize={12} />
                  <Tooltip
                    contentStyle={{
                      backgroundColor: '#0a0f1e',
                      borderColor: '#1e293b',
                      borderRadius: '12px',
                    }}
                  />
                  <Bar dataKey="count" radius={[8, 8, 0, 0]}>
                    {data.threat_severity_distribution.map((entry) => (
                      <Cell
                        key={entry.severity}
                        fill={SEVERITY_COLORS[entry.severity] || '#06b6d4'}
                      />
                    ))}
                  </Bar>
                </BarChart>
              </ResponsiveContainer>
            )}
          </div>
        </div>
      </div>

      <RiskGauge
        score={data.risk_breakdown.overall_score}
        level={data.risk_breakdown.risk_level}
        components={data.risk_breakdown.components}
      />

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        <div className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5">
          <h2 className="text-base font-semibold mb-4">Measured ML Model Performance</h2>
          <div className="overflow-x-auto">
            <table className="w-full text-sm text-left">
              <thead className="text-xs uppercase text-slate-400 border-b border-slate-200 dark:border-cyber-border">
                <tr>
                  <th className="py-2 pr-3">Model</th>
                  <th className="py-2 pr-3">Acc</th>
                  <th className="py-2 pr-3">F1</th>
                  <th className="py-2 pr-3">FPR</th>
                  <th className="py-2">Status</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-slate-200 dark:divide-cyber-border/70">
                {data.model_performance_metrics.length === 0 ? (
                  <tr>
                    <td colSpan={5} className="py-6 text-center text-slate-400">
                      No trained models registered yet.
                    </td>
                  </tr>
                ) : (
                  data.model_performance_metrics.map((m) => (
                    <tr key={m.id}>
                      <td className="py-2.5 pr-3 font-medium">
                        {m.algorithm} <span className="text-xs text-slate-400">({m.version})</span>
                      </td>
                      <td className="py-2.5 pr-3">{(m.accuracy * 100).toFixed(1)}%</td>
                      <td className="py-2.5 pr-3">{(m.f1_score * 100).toFixed(1)}%</td>
                      <td className="py-2.5 pr-3">{(m.false_positive_rate * 100).toFixed(1)}%</td>
                      <td className="py-2.5">
                        <SeverityBadge value={m.is_active ? 'ACTIVE' : 'INFO'} />
                      </td>
                    </tr>
                  ))
                )}
              </tbody>
            </table>
          </div>
        </div>

        <div className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5">
          <h2 className="text-base font-semibold mb-4">Recent Security Activities</h2>
          <div className="space-y-3">
            {data.recent_activities.length === 0 ? (
              <p className="text-sm text-slate-400 py-4 text-center">No recent audit activity.</p>
            ) : (
              data.recent_activities.map((act) => (
                <div
                  key={act.id}
                  className="flex items-center justify-between gap-3 p-3 rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/40"
                >
                  <div className="min-w-0">
                    <p className="text-sm font-medium truncate">{act.action}</p>
                    <p className="text-xs text-slate-400">
                      {act.actor_username} • {act.category}
                    </p>
                  </div>
                  <span className="text-xs text-slate-400 shrink-0">
                    {new Date(act.created_at).toLocaleTimeString()}
                  </span>
                </div>
              ))
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
