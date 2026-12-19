import { useCallback, useEffect, useState } from 'react';
import { KeyRound, ShieldOff } from 'lucide-react';
import { ColumnDef, DataTable } from '../components/ui/DataTable';
import { SeverityBadge } from '../components/ui/SeverityBadge';
import { LoadingSkeleton } from '../components/ui/Skeleton';
import { useToast } from '../hooks/useContexts';
import api from '../services/api';
import { PaginatedResponse, UserSession } from '../types';

export function SessionsPage() {
  const [sessions, setSessions] = useState<UserSession[]>([]);
  const [loading, setLoading] = useState(true);
  const { showToast } = useToast();

  const loadSessions = useCallback(async () => {
    try {
      const res = await api.get<PaginatedResponse<UserSession>>('/auth/sessions/');
      setSessions(res.data.results || []);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadSessions();
  }, [loadSessions]);

  const revokeSession = async (id: string) => {
    await api.post(`/auth/sessions/${id}/revoke/`);
    showToast('Session revoked.', 'success');
    await loadSessions();
  };

  const columns: ColumnDef<UserSession>[] = [
    { key: 'device', header: 'Device / Client', render: (r) => r.device_label || 'Web Browser' },
    { key: 'ip', header: 'IP Address', render: (r) => r.ip_address || 'Unknown' },
    {
      key: 'status',
      header: 'State',
      render: (r) => <SeverityBadge value={r.revoked ? 'CLOSED' : 'ACTIVE'} />,
    },
    {
      key: 'created',
      header: 'Created',
      render: (r) => new Date(r.created_at).toLocaleString(),
    },
    {
      key: 'actions',
      header: 'Action',
      render: (r) =>
        !r.revoked ? (
          <button
            type="button"
            onClick={() => void revokeSession(r.id)}
            className="inline-flex items-center gap-1 px-2.5 py-1 rounded-lg text-xs font-medium bg-rose-500/15 text-rose-400 border border-rose-500/30 hover:bg-rose-500/25"
          >
            <ShieldOff className="w-3.5 h-3.5" />
            Revoke
          </button>
        ) : (
          <span className="text-xs text-slate-400">Revoked</span>
        ),
    },
  ];

  if (loading) return <LoadingSkeleton />;

  return (
    <div className="space-y-6">
      <div className="flex items-center gap-3">
        <KeyRound className="w-6 h-6 text-cyan-400" />
        <div>
          <h2 className="text-xl font-bold">Active JWT Sessions</h2>
          <p className="text-xs text-slate-500 dark:text-slate-400">
            Review and revoke active authenticated sessions for your account
          </p>
        </div>
      </div>

      <DataTable data={sessions} columns={columns} searchPlaceholder="Search IP or device..." />
    </div>
  );
}
