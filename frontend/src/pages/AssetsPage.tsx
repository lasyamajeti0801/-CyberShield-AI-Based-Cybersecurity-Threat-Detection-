import React, { useCallback, useEffect, useState } from 'react';
import { Plus, RefreshCw, Server } from 'lucide-react';
import { ColumnDef, DataTable } from '../components/ui/DataTable';
import { SeverityBadge } from '../components/ui/SeverityBadge';
import { LoadingSkeleton } from '../components/ui/Skeleton';
import { useAuth, useToast } from '../hooks/useContexts';
import api from '../services/api';
import { AssetItem, PaginatedResponse } from '../types';

export function AssetsPage() {
  const { canWrite } = useAuth();
  const { showToast } = useToast();
  const [assets, setAssets] = useState<AssetItem[]>([]);
  const [loading, setLoading] = useState(true);
  const [deviceName, setDeviceName] = useState('');
  const [ipAddress, setIpAddress] = useState('10.10.2.15');
  const [assetType, setAssetType] = useState('SERVER');
  const [osName, setOsName] = useState('Ubuntu 24.04 LTS');
  const [owner, setOwner] = useState('Platform Security');
  const [riskLevel, setRiskLevel] = useState('MEDIUM');

  const loadAssets = useCallback(async () => {
    try {
      const res = await api.get<PaginatedResponse<AssetItem>>('/assets/');
      setAssets(res.data.results);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadAssets();
  }, [loadAssets]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      await api.post('/assets/', {
        device_name: deviceName,
        ip_address: ipAddress,
        asset_type: assetType,
        operating_system: osName,
        owner,
        security_risk_level: riskLevel,
        risk_score: riskLevel === 'CRITICAL' ? 88 : riskLevel === 'HIGH' ? 68 : 35,
      });
      setDeviceName('');
      showToast('Asset registered to inventory.', 'success');
      await loadAssets();
    } catch {
      showToast('Failed to add asset (device name must be unique).', 'error');
    }
  };

  const handleRecalculate = async (id: string) => {
    await api.post(`/assets/${id}/recalculate_risk/`);
    showToast('Asset risk recalculated from open vulnerabilities.', 'success');
    await loadAssets();
  };

  const columns: ColumnDef<AssetItem>[] = [
    { key: 'name', header: 'Device Name', render: (r) => <span className="font-semibold">{r.device_name}</span> },
    { key: 'ip', header: 'IP Address', render: (r) => <span className="font-mono text-xs">{r.ip_address || '-'}</span> },
    { key: 'type', header: 'Type', render: (r) => r.asset_type },
    { key: 'os', header: 'Operating System', render: (r) => r.operating_system },
    { key: 'owner', header: 'Owner', render: (r) => r.owner },
    { key: 'status', header: 'Status', render: (r) => <SeverityBadge value={r.status} /> },
    { key: 'risk', header: 'Risk Level', render: (r) => <SeverityBadge value={r.security_risk_level} /> },
    {
      key: 'recalc',
      header: 'Risk Sync',
      render: (r) =>
        canWrite ? (
          <button
            type="button"
            onClick={() => void handleRecalculate(r.id)}
            className="inline-flex items-center gap-1 px-2 py-1 rounded-lg text-xs border border-cyan-500/30 text-cyan-400"
          >
            <RefreshCw className="w-3 h-3" />
            Recalc ({r.risk_score.toFixed(0)})
          </button>
        ) : (
          <span className="text-xs text-slate-400">{r.risk_score.toFixed(0)}</span>
        ),
    },
  ];

  if (loading) return <LoadingSkeleton />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Asset Inventory</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Maintain authorized organizational assets, owners, OS baselines, and security risk levels.
        </p>
      </div>

      {canWrite && (
        <form
          onSubmit={(e) => void handleCreate(e)}
          className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5 space-y-3"
        >
          <div className="flex items-center gap-2 font-semibold">
            <Server className="w-5 h-5 text-cyan-400" />
            <span>Register Organizational Asset</span>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-3 lg:grid-cols-6 gap-3">
            <input
              required
              placeholder="Device name"
              value={deviceName}
              onChange={(e) => setDeviceName(e.target.value)}
              className="px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
            <input
              placeholder="IP Address"
              value={ipAddress}
              onChange={(e) => setIpAddress(e.target.value)}
              className="px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
            <select
              value={assetType}
              onChange={(e) => setAssetType(e.target.value)}
              className="px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            >
              <option value="SERVER">Server</option>
              <option value="WORKSTATION">Workstation</option>
              <option value="NETWORK_DEVICE">Network Device</option>
              <option value="CLOUD_INSTANCE">Cloud Instance</option>
              <option value="DATABASE">Database</option>
              <option value="IOT">IoT / OT</option>
            </select>
            <input
              placeholder="OS"
              value={osName}
              onChange={(e) => setOsName(e.target.value)}
              className="px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
            <input
              placeholder="Owner"
              value={owner}
              onChange={(e) => setOwner(e.target.value)}
              className="px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
            <select
              value={riskLevel}
              onChange={(e) => setRiskLevel(e.target.value)}
              className="px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            >
              <option value="LOW">LOW</option>
              <option value="MEDIUM">MEDIUM</option>
              <option value="HIGH">HIGH</option>
              <option value="CRITICAL">CRITICAL</option>
            </select>
          </div>
          <button
            type="submit"
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-sm font-semibold bg-gradient-to-r from-cyan-500 to-purple-600 text-white"
          >
            <Plus className="w-4 h-4" />
            Add Asset
          </button>
        </form>
      )}

      <DataTable
        data={assets}
        columns={columns}
        filterKey="security_risk_level"
        filterOptions={['CRITICAL', 'HIGH', 'MEDIUM', 'LOW']}
        searchPlaceholder="Search assets by name, IP, OS, or owner..."
      />
    </div>
  );
}
