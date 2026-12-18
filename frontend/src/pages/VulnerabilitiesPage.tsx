import React, { useCallback, useEffect, useState } from 'react';
import { Cpu, Plus } from 'lucide-react';
import { ColumnDef, DataTable } from '../components/ui/DataTable';
import { SeverityBadge } from '../components/ui/SeverityBadge';
import { LoadingSkeleton } from '../components/ui/Skeleton';
import { useAuth, useToast } from '../hooks/useContexts';
import api from '../services/api';
import { PaginatedResponse, VulnerabilityItem } from '../types';

export function VulnerabilitiesPage() {
  const { canWrite } = useAuth();
  const { showToast } = useToast();
  const [vulns, setVulns] = useState<VulnerabilityItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [cveId, setCveId] = useState('CVE-2026-2041');
  const [title, setTitle] = useState('');
  const [cvssScore, setCvssScore] = useState('8.2');
  const [assetName, setAssetName] = useState('app-prod-01');
  const [remediation, setRemediation] = useState('Apply vendor security update.');

  const loadVulns = useCallback(async () => {
    try {
      const res = await api.get<PaginatedResponse<VulnerabilityItem>>('/vulnerabilities/');
      setVulns(res.data.results);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadVulns();
  }, [loadVulns]);

  const handleImportSingle = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post('/vulnerabilities/import_report/', {
        vulnerabilities: [
          {
            cve_id: cveId,
            title,
            cvss_score: Number(cvssScore),
            asset_name: assetName,
            remediation_recommendation: remediation,
          },
        ],
      });
      setTitle('');
      showToast('Vulnerability assessment finding recorded.', 'success');
      await loadVulns();
    } catch {
      showToast('Failed to record finding.', 'error');
    }
  };

  const markRemediated = async (id: string) => {
    await api.patch(`/vulnerabilities/${id}/`, { remediation_status: 'REMEDIATED' });
    showToast('Vulnerability marked remediated.', 'success');
    await loadVulns();
  };

  const columns: ColumnDef<VulnerabilityItem>[] = [
    { key: 'cve', header: 'CVE ID', render: (r) => <span className="font-mono text-xs text-cyan-400">{r.cve_id}</span> },
    { key: 'title', header: 'Finding', render: (r) => <span className="font-medium">{r.title}</span> },
    { key: 'cvss', header: 'CVSS', render: (r) => r.cvss_score.toFixed(1) },
    { key: 'sev', header: 'Severity', render: (r) => <SeverityBadge value={r.severity} /> },
    { key: 'asset', header: 'Affected Asset', render: (r) => r.asset_name || '-' },
    { key: 'status', header: 'Remediation', render: (r) => <SeverityBadge value={r.remediation_status} /> },
    {
      key: 'act',
      header: 'Action',
      render: (r) =>
        canWrite && r.remediation_status !== 'REMEDIATED' ? (
          <button
            type="button"
            onClick={() => void markRemediated(r.id)}
            className="px-2.5 py-1 rounded-lg text-xs font-medium bg-emerald-500/15 text-emerald-400 border border-emerald-500/30 hover:bg-emerald-500/25"
          >
            Mark Remediated
          </button>
        ) : (
          <span className="text-xs text-slate-400">-</span>
        ),
    },
  ];

  if (loading) return <LoadingSkeleton />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Vulnerability Management</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Track imported vulnerability assessments, CVSS severity scores, affected assets, and remediation status.
        </p>
      </div>

      {canWrite && (
        <form
          onSubmit={(e) => void handleImportSingle(e)}
          className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5 space-y-3"
        >
          <div className="flex items-center gap-2 font-semibold">
            <Cpu className="w-5 h-5 text-purple-400" />
            <span>Import Vulnerability Assessment Finding</span>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-5 gap-3">
            <input
              required
              placeholder="CVE ID"
              value={cveId}
              onChange={(e) => setCveId(e.target.value)}
              className="px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
            <input
              required
              placeholder="Finding title"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="sm:col-span-2 px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
            <input
              type="number"
              step="0.1"
              min="0"
              max="10"
              value={cvssScore}
              onChange={(e) => setCvssScore(e.target.value)}
              className="px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
            <input
              placeholder="Affected asset"
              value={assetName}
              onChange={(e) => setAssetName(e.target.value)}
              className="px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
          </div>
          <div className="flex flex-col sm:flex-row gap-3">
            <input
              placeholder="Remediation recommendation"
              value={remediation}
              onChange={(e) => setRemediation(e.target.value)}
              className="flex-1 px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
            <button
              type="submit"
              className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-sm font-semibold bg-gradient-to-r from-cyan-500 to-purple-600 text-white"
            >
              <Plus className="w-4 h-4" />
              Import Finding
            </button>
          </div>
        </form>
      )}

      <DataTable
        data={vulns}
        columns={columns}
        filterKey="severity"
        filterOptions={['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']}
        searchPlaceholder="Search by CVE ID, title, or affected asset..."
      />
    </div>
  );
}
