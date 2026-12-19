import React, { useCallback, useEffect, useState } from 'react';
import { Radar } from 'lucide-react';
import { ColumnDef, DataTable } from '../components/ui/DataTable';
import { SeverityBadge } from '../components/ui/SeverityBadge';
import { LoadingSkeleton } from '../components/ui/Skeleton';
import { useAuth, useToast } from '../hooks/useContexts';
import api from '../services/api';
import { PaginatedResponse, ThreatDetectionEvent } from '../types';

const PRESETS = {
  dos: {
    source_ip: '10.0.4.88',
    destination_ip: '172.16.0.10',
    protocol: 'TCP',
    duration: 0.25,
    src_bytes: 72000,
    dst_bytes: 120,
    packet_count: 1150,
    failed_logins: 0,
    syn_flag_count: 460,
    ack_flag_count: 2,
    dst_port: 80,
  },
  bruteforce: {
    source_ip: '10.0.9.44',
    destination_ip: '172.16.0.22',
    protocol: 'SSH',
    duration: 14.0,
    src_bytes: 950,
    dst_bytes: 420,
    packet_count: 40,
    failed_logins: 16,
    syn_flag_count: 6,
    ack_flag_count: 10,
    dst_port: 22,
  },
  normal: {
    source_ip: '10.0.1.15',
    destination_ip: '172.16.0.10',
    protocol: 'HTTPS',
    duration: 3.5,
    src_bytes: 1450,
    dst_bytes: 3400,
    packet_count: 18,
    failed_logins: 0,
    syn_flag_count: 1,
    ack_flag_count: 9,
    dst_port: 443,
  },
};

export function IntrusionDetectionPage() {
  const { canWrite } = useAuth();
  const { showToast } = useToast();
  const [events, setEvents] = useState<ThreatDetectionEvent[]>([]);
  const [loading, setLoading] = useState(true);
  const [running, setRunning] = useState(false);
  const [form, setForm] = useState(PRESETS.dos);

  const loadEvents = useCallback(async () => {
    try {
      const res = await api.get<PaginatedResponse<ThreatDetectionEvent>>('/threats/events/');
      setEvents(res.data.results);
    } catch {
      showToast('Failed to load intrusion detection history.', 'error');
    } finally {
      setLoading(false);
    }
  }, [showToast]);

  useEffect(() => {
    void loadEvents();
  }, [loadEvents]);

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    setRunning(true);
    try {
      const res = await api.post('/threats/detect/', { records: [form] });
      const det = res.data.detections?.[0];
      showToast(
        `Classification: ${det?.prediction} (${det?.threat_category}) — ${(det?.confidence * 100).toFixed(1)}% confidence`,
        det?.prediction === 'THREAT' ? 'warning' : 'success',
      );
      await loadEvents();
    } catch {
      showToast('Failed to run intrusion classification.', 'error');
    } finally {
      setRunning(false);
    }
  };

  const columns: ColumnDef<ThreatDetectionEvent>[] = [
    { key: 'src', header: 'Source IP', render: (r) => <span className="font-mono text-xs">{r.source_ip}</span> },
    { key: 'dst', header: 'Destination IP', render: (r) => <span className="font-mono text-xs">{r.destination_ip}</span> },
    { key: 'proto', header: 'Protocol', render: (r) => r.protocol },
    { key: 'pred', header: 'Prediction', render: (r) => <SeverityBadge value={r.prediction} /> },
    { key: 'cat', header: 'Indicator Category', render: (r) => <span className="text-xs font-medium">{r.threat_category}</span> },
    { key: 'conf', header: 'Confidence', render: (r) => `${(r.confidence * 100).toFixed(1)}%` },
    { key: 'model', header: 'Model', render: (r) => r.model_name || 'Active RF' },
  ];

  if (loading) return <LoadingSkeleton rows={5} />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">AI Intrusion Detection</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Classify network flow telemetry for DoS, brute-force, botnet, and suspicious connection indicators.
        </p>
      </div>

      {canWrite && (
        <form
          onSubmit={(e) => void handleAnalyze(e)}
          className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5 space-y-4"
        >
          <div className="flex flex-wrap items-center justify-between gap-3">
            <div className="flex items-center gap-2 font-semibold">
              <Radar className="w-5 h-5 text-cyan-400" />
              <span>Run Flow Inference</span>
            </div>
            <div className="flex gap-2 text-xs">
              <button
                type="button"
                onClick={() => setForm(PRESETS.dos)}
                className="px-3 py-1 rounded-lg border border-rose-500/30 text-rose-400 hover:bg-rose-500/10"
              >
                Load DoS Sample
              </button>
              <button
                type="button"
                onClick={() => setForm(PRESETS.bruteforce)}
                className="px-3 py-1 rounded-lg border border-amber-500/30 text-amber-400 hover:bg-amber-500/10"
              >
                Load Brute-Force Sample
              </button>
              <button
                type="button"
                onClick={() => setForm(PRESETS.normal)}
                className="px-3 py-1 rounded-lg border border-emerald-500/30 text-emerald-400 hover:bg-emerald-500/10"
              >
                Load Normal Sample
              </button>
            </div>
          </div>

          <div className="grid grid-cols-2 sm:grid-cols-4 gap-3 text-xs">
            <div>
              <label className="block mb-1 text-slate-400">Source IP</label>
              <input
                value={form.source_ip}
                onChange={(e) => setForm({ ...form, source_ip: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
              />
            </div>
            <div>
              <label className="block mb-1 text-slate-400">Protocol</label>
              <input
                value={form.protocol}
                onChange={(e) => setForm({ ...form, protocol: e.target.value })}
                className="w-full px-3 py-2 rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
              />
            </div>
            <div>
              <label className="block mb-1 text-slate-400">Src Bytes</label>
              <input
                type="number"
                value={form.src_bytes}
                onChange={(e) => setForm({ ...form, src_bytes: Number(e.target.value) })}
                className="w-full px-3 py-2 rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
              />
            </div>
            <div>
              <label className="block mb-1 text-slate-400">Packet Count</label>
              <input
                type="number"
                value={form.packet_count}
                onChange={(e) => setForm({ ...form, packet_count: Number(e.target.value) })}
                className="w-full px-3 py-2 rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
              />
            </div>
            <div>
              <label className="block mb-1 text-slate-400">SYN Flags</label>
              <input
                type="number"
                value={form.syn_flag_count}
                onChange={(e) => setForm({ ...form, syn_flag_count: Number(e.target.value) })}
                className="w-full px-3 py-2 rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
              />
            </div>
            <div>
              <label className="block mb-1 text-slate-400">Failed Logins</label>
              <input
                type="number"
                value={form.failed_logins}
                onChange={(e) => setForm({ ...form, failed_logins: Number(e.target.value) })}
                className="w-full px-3 py-2 rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
              />
            </div>
            <div>
              <label className="block mb-1 text-slate-400">Dst Port</label>
              <input
                type="number"
                value={form.dst_port}
                onChange={(e) => setForm({ ...form, dst_port: Number(e.target.value) })}
                className="w-full px-3 py-2 rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
              />
            </div>
            <div className="flex items-end">
              <button
                type="submit"
                disabled={running}
                className="w-full py-2 rounded-xl text-sm font-semibold bg-gradient-to-r from-cyan-500 to-purple-600 text-white hover:opacity-95 disabled:opacity-60"
              >
                {running ? 'Classifying...' : 'Detect Threat'}
              </button>
            </div>
          </div>
        </form>
      )}

      <DataTable
        data={events}
        columns={columns}
        searchPlaceholder="Search detected threat events..."
        filterKey="prediction"
        filterOptions={['THREAT', 'NORMAL']}
      />
    </div>
  );
}
