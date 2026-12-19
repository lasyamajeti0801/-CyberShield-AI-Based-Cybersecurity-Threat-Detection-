import { useEffect, useState } from 'react';
import { ColumnDef, DataTable } from '../components/ui/DataTable';
import { SeverityBadge } from '../components/ui/SeverityBadge';
import { LoadingSkeleton } from '../components/ui/Skeleton';
import api from '../services/api';
import { AuditLogItem, PaginatedResponse } from '../types';

export function AuditLogsPage() {
  const [logs, setLogs] = useState<AuditLogItem[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    void api
      .get<PaginatedResponse<AuditLogItem>>('/audit/logs/')
      .then((res) => setLogs(res.data.results))
      .finally(() => setLoading(false));
  }, []);

  const columns: ColumnDef<AuditLogItem>[] = [
    { key: 'time', header: 'Timestamp', render: (r) => new Date(r.created_at).toLocaleString() },
    { key: 'actor', header: 'Actor', render: (r) => <span className="font-semibold">{r.actor_username}</span> },
    { key: 'cat', header: 'Category', render: (r) => <SeverityBadge value={r.category} /> },
    { key: 'act', header: 'Action', render: (r) => r.action },
    { key: 'tgt', header: 'Target', render: (r) => `${r.target_type || '-'} ${r.target_id ? `(${r.target_id.slice(0, 8)})` : ''}` },
    { key: 'ip', header: 'IP', render: (r) => <span className="font-mono text-xs">{r.ip_address || '-'}</span> },
  ];

  if (loading) return <LoadingSkeleton />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Security Audit Logs</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Tamper-resistant audit trail for authentication, configuration, incidents, models, and reports.
        </p>
      </div>
      <DataTable
        data={logs}
        columns={columns}
        filterKey="category"
        filterOptions={['AUTH', 'CONFIG', 'INCIDENT', 'ALERT', 'MODEL', 'REPORT', 'ADMIN']}
        searchPlaceholder="Search audit logs by actor, action, or target..."
      />
    </div>
  );
}
