import React, { useCallback, useEffect, useState } from 'react';
import { Activity } from 'lucide-react';
import { Bar, BarChart, CartesianGrid, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { ColumnDef, DataTable } from '../components/ui/DataTable';
import { SeverityBadge } from '../components/ui/SeverityBadge';
import { LoadingSkeleton } from '../components/ui/Skeleton';
import { useAuth, useToast } from '../hooks/useContexts';
import api from '../services/api';
import { AnomalyEvent, PaginatedResponse } from '../types';

interface AnomalyHistory {
  total_analyzed: number;
  total_anomalies: number;
  by_detector: Array<{ detector_type: string; total: number; avg_score: number }>;
}

export function AnomalyDetectionPage() {
  const { canWrite } = useAuth();
  const { showToast } = useToast();
  const [events, setEvents] = useState<AnomalyEvent[]>([]);
  const [history, setHistory] = useState<AnomalyHistory | null>(null);
  const [loading, setLoading] = useState(true);
  const [detector, setDetector] = useState('isolation_forest');
  const [threshold, setThreshold] = useState(0.65);
  const [srcBytes, setSrcBytes] = useState(85000);
  const [pktCount, setPktCount] = useState(1250);
  const [running, setRunning] = useState(false);

  const loadData = useCallback(async () => {
    try {
      const [evRes, histRes] = await Promise.all([
        api.get<PaginatedResponse<AnomalyEvent>>('/anomalies/events/'),
        api.get<AnomalyHistory>('/anomalies/history/'),
      ]);
      setEvents(evRes.data.results);
      setHistory(histRes.data);
    } catch {
      showToast('Failed to load anomaly telemetry.', 'error');
    } finally {
      setLoading(false);
    }
  }, [showToast]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const handleScore = async (e: React.FormEvent) => {
    e.preventDefault();
    setRunning(true);
    try {
      const res = await api.post('/anomalies/detect/', {
        detector_type: detector,
        threshold,
        records: [
          {
            source_ip: '10.0.5.77',
            protocol: 'TCP',
            duration: 0.2,
            src_bytes: srcBytes,
            dst_bytes: 90,
            packet_count: pktCount,
            syn_flag_count: 500,
            dst_port: 80,
          },
        ],
      });
      const ev = res.data.events?.[0];
      showToast(
        `${detector}: score ${ev?.anomaly_score} (${ev?.is_anomaly ? 'ANOMALY' : 'NORMAL'})`,
        ev?.is_anomaly ? 'warning' : 'success',
      );
      await loadData();
    } catch {
      showToast('Anomaly scoring failed.', 'error');
    } finally {
      setRunning(false);
    }
  };

  const columns: ColumnDef<AnomalyEvent>[] = [
    { key: 'ip', header: 'Source IP', render: (r) => <span className="font-mono text-xs">{r.source_ip}</span> },
    { key: 'det', header: 'Detector', render: (r) => <span className="text-purple-400 font-medium">{r.detector_type}</span> },
    { key: 'score', header: 'Score', render: (r) => r.anomaly_score.toFixed(4) },
    { key: 'thresh', header: 'Threshold', render: (r) => r.threshold_used.toFixed(2) },
    { key: 'sev', header: 'Severity', render: (r) => <SeverityBadge value={r.severity} /> },
    { key: 'sum', header: 'Summary', render: (r) => <span className="text-xs text-slate-400">{r.summary}</span> },
  ];

  if (loading) return <LoadingSkeleton rows={5} />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Anomaly Detection</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Compare Isolation Forest, TensorFlow Autoencoder, and Statistical Z-Score detectors with configurable thresholds.
        </p>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {canWrite && (
          <form
            onSubmit={(e) => void handleScore(e)}
            className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5 space-y-4"
          >
            <div className="flex items-center gap-2 font-semibold">
              <Activity className="w-5 h-5 text-purple-400" />
              <span>Run Anomaly Scorer</span>
            </div>
            <div className="grid grid-cols-1 sm:grid-cols-2 gap-3 text-sm">
              <div>
                <label className="block text-xs mb-1">Detector Model</label>
                <select
                  value={detector}
                  onChange={(e) => setDetector(e.target.value)}
                  className="w-full px-3 py-2 rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
                >
                  <option value="isolation_forest">Isolation Forest</option>
                  <option value="autoencoder">TensorFlow Autoencoder</option>
                  <option value="statistical_zscore">Statistical Z-Score / MAD</option>
                </select>
              </div>
              <div>
                <label className="block text-xs mb-1">Threshold ({threshold.toFixed(2)})</label>
                <input
                  type="range"
                  min={0.1}
                  max={0.95}
                  step={0.05}
                  value={threshold}
                  onChange={(e) => setThreshold(Number(e.target.value))}
                  className="w-full accent-cyan-400 mt-2"
                />
              </div>
              <div>
                <label className="block text-xs mb-1">Source Bytes</label>
                <input
                  type="number"
                  value={srcBytes}
                  onChange={(e) => setSrcBytes(Number(e.target.value))}
                  className="w-full px-3 py-2 rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
                />
              </div>
              <div>
                <label className="block text-xs mb-1">Packet Count</label>
                <input
                  type="number"
                  value={pktCount}
                  onChange={(e) => setPktCount(Number(e.target.value))}
                  className="w-full px-3 py-2 rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
                />
              </div>
            </div>
            <button
              type="submit"
              disabled={running}
              className="w-full py-2.5 rounded-xl text-sm font-semibold bg-gradient-to-r from-cyan-500 to-purple-600 text-white hover:opacity-95 disabled:opacity-60"
            >
              {running ? 'Scoring...' : 'Evaluate Anomaly Score'}
            </button>
          </form>
        )}

        <div className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5">
          <h2 className="font-semibold mb-4">Historical Detector Comparison (Avg Score)</h2>
          <div className="h-52">
            <ResponsiveContainer width="100%" height="100%">
              <BarChart data={history?.by_detector || []}>
                <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                <XAxis dataKey="detector_type" stroke="#94a3b8" fontSize={12} />
                <YAxis stroke="#94a3b8" fontSize={12} domain={[0, 1]} />
                <Tooltip
                  contentStyle={{ backgroundColor: '#0a0f1e', borderColor: '#1e293b', borderRadius: 12 }}
                />
                <Bar dataKey="avg_score" fill="#8b5cf6" radius={[6, 6, 0, 0]} />
              </BarChart>
            </ResponsiveContainer>
          </div>
        </div>
      </div>

      <DataTable
        data={events}
        columns={columns}
        searchPlaceholder="Search anomaly events..."
        filterKey="severity"
        filterOptions={['CRITICAL', 'HIGH', 'MEDIUM', 'LOW', 'INFO']}
      />
    </div>
  );
}
