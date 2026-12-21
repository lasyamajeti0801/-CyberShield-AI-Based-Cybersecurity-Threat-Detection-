import React, { useCallback, useEffect, useState } from 'react';
import { Globe2, Plus, Radar } from 'lucide-react';
import { ColumnDef, DataTable } from '../components/ui/DataTable';
import { SeverityBadge } from '../components/ui/SeverityBadge';
import { LoadingSkeleton } from '../components/ui/Skeleton';
import { useAuth, useToast } from '../hooks/useContexts';
import api from '../services/api';
import { PaginatedResponse, ThreatIndicatorItem } from '../types';

interface CorrelationMatch {
  traffic_log_id: string;
  source_ip: string;
  destination_ip: string;
  indicator_value: string;
  category: string;
  severity: string;
  source_feed: string;
}

export function ThreatIntelPage() {
  const { canWrite } = useAuth();
  const { showToast } = useToast();
  const [indicators, setIndicators] = useState<ThreatIndicatorItem[]>([]);
  const [matches, setMatches] = useState<CorrelationMatch[]>([]);
  const [loading, setLoading] = useState(true);
  const [correlating, setCorrelating] = useState(false);
  const [indicatorType, setIndicatorType] = useState('IP');
  const [value, setValue] = useState('');
  const [category, setCategory] = useState('BOTNET_C2');
  const [severity, setSeverity] = useState('HIGH');
  const [sourceFeed, setSourceFeed] = useState('Trusted-SOC-Feed');

  const loadIntel = useCallback(async () => {
    try {
      const res = await api.get<PaginatedResponse<ThreatIndicatorItem>>('/intelligence/');
      setIndicators(res.data.results);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadIntel();
  }, [loadIntel]);

  const handleAdd = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post('/intelligence/import_feed/', {
        indicators: [
          {
            indicator_type: indicatorType,
            value,
            category,
            severity,
            confidence: 0.9,
            source_feed: sourceFeed,
          },
        ],
      });
      setValue('');
      showToast('Threat indicator added to feed.', 'success');
      await loadIntel();
    } catch {
      showToast('Failed to import threat indicator.', 'error');
    }
  };

  const handleCorrelate = async () => {
    setCorrelating(true);
    try {
      const res = await api.get<{ match_count: number; matches: CorrelationMatch[] }>(
        '/intelligence/correlate/',
      );
      setMatches(res.data.matches);
      showToast(`Correlation complete: ${res.data.match_count} IOC match(es) found.`, 'info');
    } catch {
      showToast('Failed to run IOC correlation.', 'error');
    } finally {
      setCorrelating(false);
    }
  };

  const columns: ColumnDef<ThreatIndicatorItem>[] = [
    { key: 'type', header: 'Type', render: (r) => <span className="font-semibold text-cyan-400">{r.indicator_type}</span> },
    { key: 'val', header: 'Indicator Value', render: (r) => <span className="font-mono text-xs">{r.value}</span> },
    { key: 'cat', header: 'Category', render: (r) => r.category },
    { key: 'sev', header: 'Severity', render: (r) => <SeverityBadge value={r.severity} /> },
    { key: 'conf', header: 'Confidence', render: (r) => `${(r.confidence * 100).toFixed(0)}%` },
    { key: 'feed', header: 'Source Feed', render: (r) => r.source_feed },
  ];

  if (loading) return <LoadingSkeleton />;

  return (
    <div className="space-y-6">
      <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3">
        <div>
          <h1 className="text-2xl font-bold">Threat Intelligence Feeds</h1>
          <p className="text-sm text-slate-500 dark:text-slate-400">
            Manage indicators of compromise (IPs, domains, URLs, hashes), trusted feeds, and traffic IOC correlation.
          </p>
        </div>
        <button
          type="button"
          onClick={() => void handleCorrelate()}
          disabled={correlating}
          className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-semibold bg-purple-600 text-white hover:opacity-95"
        >
          <Radar className="w-4 h-4" />
          {correlating ? 'Correlating...' : 'Correlate Logs with IOCs'}
        </button>
      </div>

      {matches.length > 0 && (
        <div className="rounded-2xl border border-rose-500/40 bg-rose-950/20 p-4 space-y-2">
          <h2 className="text-sm font-semibold text-rose-300">
            Active IOC Correlation Matches ({matches.length})
          </h2>
          <div className="space-y-1 text-xs">
            {matches.slice(0, 10).map((m, idx) => (
              <p key={idx} className="font-mono text-slate-300">
                [{m.severity}] {m.source_ip} -&gt; {m.destination_ip} matched IOC {m.indicator_value} ({m.category})
              </p>
            ))}
          </div>
        </div>
      )}

      {canWrite && (
        <form
          onSubmit={(e) => void handleAdd(e)}
          className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5 space-y-3"
        >
          <div className="flex items-center gap-2 font-semibold">
            <Globe2 className="w-5 h-5 text-cyan-400" />
            <span>Import Threat Indicator</span>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-5 gap-3">
            <select
              value={indicatorType}
              onChange={(e) => setIndicatorType(e.target.value)}
              className="px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            >
              <option value="IP">IP Address</option>
              <option value="DOMAIN">Domain</option>
              <option value="URL">URL</option>
              <option value="HASH">File Hash</option>
              <option value="EMAIL">Email</option>
            </select>
            <input
              required
              placeholder="e.g. 203.0.113.55 or c2.example.invalid"
              value={value}
              onChange={(e) => setValue(e.target.value)}
              className="sm:col-span-2 px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
            <input
              placeholder="Category"
              value={category}
              onChange={(e) => setCategory(e.target.value)}
              className="px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
            <select
              value={severity}
              onChange={(e) => setSeverity(e.target.value)}
              className="px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            >
              <option value="CRITICAL">CRITICAL</option>
              <option value="HIGH">HIGH</option>
              <option value="MEDIUM">MEDIUM</option>
              <option value="LOW">LOW</option>
            </select>
          </div>
          <div className="flex gap-3">
            <input
              placeholder="Source Feed"
              value={sourceFeed}
              onChange={(e) => setSourceFeed(e.target.value)}
              className="flex-1 px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
            <button
              type="submit"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-sm font-semibold bg-gradient-to-r from-cyan-500 to-purple-600 text-white"
            >
              <Plus className="w-4 h-4" />
              Add Indicator
            </button>
          </div>
        </form>
      )}

      <DataTable
        data={indicators}
        columns={columns}
        filterKey="indicator_type"
        filterOptions={['IP', 'DOMAIN', 'URL', 'HASH', 'EMAIL']}
        searchPlaceholder="Search indicators, categories, or feeds..."
      />
    </div>
  );
}