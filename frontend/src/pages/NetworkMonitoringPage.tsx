import React, { useCallback, useEffect, useState } from 'react';
import { Network, Upload } from 'lucide-react';
import {
  Bar,
  BarChart,
  CartesianGrid,
  Line,
  LineChart,
  ResponsiveContainer,
  Tooltip,
  XAxis,
  YAxis,
} from 'recharts';
import { ColumnDef, DataTable } from '../components/ui/DataTable';
import { SeverityBadge } from '../components/ui/SeverityBadge';
import { LoadingSkeleton } from '../components/ui/Skeleton';
import { StatCard } from '../components/ui/StatCard';
import { useAuth, useToast } from '../hooks/useContexts';
import api from '../services/api';
import { NetworkTrafficLog, PaginatedResponse } from '../types';

interface TrafficAnalyticsResponse {
  summary: {
    total_events: number;
    total_src_bytes: number;
    total_dst_bytes: number;
    total_bandwidth_bytes: number;
    total_packets: number;
  };
  protocol_distribution: Array<{ protocol: string; count: number; bytes: number }>;
  historical_trend: Array<{ timestamp: string; events: number; bytes: number }>;
}

export function NetworkMonitoringPage() {
  const { canWrite } = useAuth();
  const { showToast } = useToast();
  const [logs, setLogs] = useState<NetworkTrafficLog[]>([]);
  const [analytics, setAnalytics] = useState<TrafficAnalyticsResponse | null>(null);
  const [loading, setLoading] = useState(true);
  const [uploading, setUploading] = useState(false);

  const loadData = useCallback(async () => {
    setLoading(true);
    try {
      const [logsRes, analyticsRes] = await Promise.all([
        api.get<PaginatedResponse<NetworkTrafficLog>>('/monitoring/logs/'),
        api.get<TrafficAnalyticsResponse>('/monitoring/analytics/'),
      ]);
      setLogs(logsRes.data.results);
      setAnalytics(analyticsRes.data);
    } catch {
      showToast('Failed to load network traffic telemetry.', 'error');
    } finally {
      setLoading(false);
    }
  }, [showToast]);

  useEffect(() => {
    void loadData();
  }, [loadData]);

  const handleFileUpload = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    setUploading(true);
    try {
      const formData = new FormData();
      formData.append('file', file);
      formData.append('dataset_source', 'UI_UPLOAD');
      const res = await api.post('/monitoring/ingest/', formData, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      showToast(`Ingested ${res.data.ingested} authorized traffic logs.`, 'success');
      await loadData();
    } catch {
      showToast('Upload failed. Ensure valid .csv or .json network log format.', 'error');
    } finally {
      setUploading(false);
      e.target.value = '';
    }
  };

  const columns: ColumnDef<NetworkTrafficLog>[] = [
    { key: 'src', header: 'Source IP', render: (r) => <span className="font-mono text-xs">{r.source_ip}:{r.source_port}</span> },
    { key: 'dst', header: 'Destination IP', render: (r) => <span className="font-mono text-xs">{r.destination_ip}:{r.destination_port}</span> },
    { key: 'proto', header: 'Protocol', render: (r) => <span className="text-cyan-400 font-semibold">{r.protocol}</span> },
    { key: 'bytes', header: 'Bandwidth', render: (r) => `${r.total_bytes.toLocaleString()} B` },
    { key: 'pkts', header: 'Packets', render: (r) => r.packet_count.toLocaleString() },
    { key: 'status', header: 'Status', render: (r) => <SeverityBadge value={r.status} /> },
    { key: 'cat', header: 'Category', render: (r) => r.threat_category },
  ];

  if (loading) return <LoadingSkeleton rows={5} />;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold">Network Traffic Monitoring</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Ingest authorized CSV/JSON logs, inspect protocol breakdowns, and track bandwidth.
          </p>
        </div>
        {canWrite && (
          <label className="inline-flex items-center gap-2 px-4 py-2 rounded-xl bg-gradient-to-r from-cyan-500 to-purple-600 text-white text-sm font-semibold cursor-pointer hover:opacity-95">
            <Upload className="w-4 h-4" />
            <span>{uploading ? 'Uploading...' : 'Upload CSV / JSON Logs'}</span>
            <input
              type="file"
              accept=".csv,.json"
              className="hidden"
              disabled={uploading}
              onChange={(e) => void handleFileUpload(e)}
            />
          </label>
        )}
      </div>

      {analytics && (
        <>
          <div className="grid grid-cols-1 sm:grid-cols-3 gap-4">
            <StatCard
              title="Total Traffic Flows"
              value={analytics.summary.total_events.toLocaleString()}
              icon={Network}
              accent="cyan"
            />
            <StatCard
              title="Total Bandwidth"
              value={`${(analytics.summary.total_bandwidth_bytes / 1024).toFixed(1)} KB`}
              icon={Network}
              accent="purple"
            />
            <StatCard
              title="Total Packets"
              value={analytics.summary.total_packets.toLocaleString()}
              icon={Network}
              accent="emerald"
            />
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5">
              <h2 className="font-semibold mb-4">Protocol Classification</h2>
              <div className="h-56">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={analytics.protocol_distribution}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                    <XAxis dataKey="protocol" stroke="#94a3b8" fontSize={12} />
                    <YAxis stroke="#94a3b8" fontSize={12} />
                    <Tooltip
                      contentStyle={{ backgroundColor: '#0a0f1e', borderColor: '#1e293b', borderRadius: 12 }}
                    />
                    <Bar dataKey="count" fill="#06b6d4" radius={[6, 6, 0, 0]} />
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            <div className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5">
              <h2 className="font-semibold mb-4">Historical Traffic Volume</h2>
              <div className="h-56">
                <ResponsiveContainer width="100%" height="100%">
                  <LineChart data={analytics.historical_trend}>
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                    <XAxis dataKey="timestamp" stroke="#94a3b8" fontSize={11} />
                    <YAxis stroke="#94a3b8" fontSize={12} />
                    <Tooltip
                      contentStyle={{ backgroundColor: '#0a0f1e', borderColor: '#1e293b', borderRadius: 12 }}
                    />
                    <Line type="monotone" dataKey="events" stroke="#8b5cf6" strokeWidth={2} />
                  </LineChart>
                </ResponsiveContainer>
              </div>
            </div>
          </div>
        </>
      )}

      <DataTable
        data={logs}
        columns={columns}
        searchPlaceholder="Search by IP, protocol, or threat category..."
        filterKey="status"
        filterOptions={['NORMAL', 'SUSPICIOUS', 'MALICIOUS']}
      />
    </div>
  );
}
