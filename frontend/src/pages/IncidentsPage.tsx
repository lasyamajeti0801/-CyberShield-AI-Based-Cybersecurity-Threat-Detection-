import React, { useCallback, useEffect, useState } from 'react';
import { Clock, FileText, Plus, ShieldAlert } from 'lucide-react';
import { SeverityBadge } from '../components/ui/SeverityBadge';
import { LoadingSkeleton } from '../components/ui/Skeleton';
import { useAuth, useToast } from '../hooks/useContexts';
import api from '../services/api';
import { PaginatedResponse, SecurityIncident } from '../types';

export function IncidentsPage() {
  const { canWrite } = useAuth();
  const { showToast } = useToast();
  const [incidents, setIncidents] = useState<SecurityIncident[]>([]);
  const [selected, setSelected] = useState<SecurityIncident | null>(null);
  const [loading, setLoading] = useState(true);
  const [title, setTitle] = useState('');
  const [description, setDescription] = useState('');
  const [priority, setPriority] = useState<'P1' | 'P2' | 'P3' | 'P4'>('P2');
  const [affectedAsset, setAffectedAsset] = useState('app-prod-01');
  const [noteText, setNoteText] = useState('');
  const [resolutionText, setResolutionText] = useState('');

  const loadIncidents = useCallback(async (keepSelectedId?: string) => {
    try {
      const res = await api.get<PaginatedResponse<SecurityIncident>>('/incidents/');
      setIncidents(res.data.results);
      if (keepSelectedId) {
        const updated = res.data.results.find((i) => i.id === keepSelectedId) || null;
        setSelected(updated);
      } else if (res.data.results.length > 0) {
        setSelected((prev) =>
          prev ? res.data.results.find((i) => i.id === prev.id) || res.data.results[0] : res.data.results[0],
        );
      }
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadIncidents();
  }, [loadIncidents]);

  const handleCreate = async (e: React.FormEvent) => {
    e.preventDefault();
    try {
      const res = await api.post<SecurityIncident>('/incidents/', {
        title,
        description,
        priority,
        affected_asset: affectedAsset,
      });
      setTitle('');
      setDescription('');
      setSelected(res.data);
      showToast('Incident created.', 'success');
      await loadIncidents(res.data.id);
    } catch {
      showToast('Could not create incident.', 'error');
    }
  };

  const handleAddNote = async (e: React.FormEvent) => {
    e.preventDefault();
    if (!selected || !noteText.trim()) return;
    await api.post(`/incidents/${selected.id}/add_note/`, { content: noteText });
    setNoteText('');
    showToast('Investigation note added.', 'success');
    await loadIncidents(selected.id);
  };

  const handleResolve = async () => {
    if (!selected) return;
    await api.post(`/incidents/${selected.id}/resolve/`, {
      resolution_report: resolutionText || 'Containment and remediation verified.',
    });
    setResolutionText('');
    showToast('Incident resolved.', 'success');
    await loadIncidents(selected.id);
  };

  const handleStatusChange = async (newStatus: string) => {
    if (!selected) return;
    await api.patch(`/incidents/${selected.id}/`, { status: newStatus });
    showToast(`Incident status updated to ${newStatus}.`, 'info');
    await loadIncidents(selected.id);
  };

  if (loading) return <LoadingSkeleton />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Security Incident Management</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Track incident priorities, investigation notes, timeline history, and resolution reports.
        </p>
      </div>

      {canWrite && (
        <form
          onSubmit={(e) => void handleCreate(e)}
          className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5 space-y-3"
        >
          <div className="flex items-center gap-2 font-semibold">
            <ShieldAlert className="w-5 h-5 text-rose-400" />
            <span>Open Security Incident</span>
          </div>
          <div className="grid grid-cols-1 sm:grid-cols-4 gap-3">
            <input
              required
              placeholder="Incident title"
              value={title}
              onChange={(e) => setTitle(e.target.value)}
              className="sm:col-span-2 px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
            <select
              value={priority}
              onChange={(e) => setPriority(e.target.value as 'P1' | 'P2' | 'P3' | 'P4')}
              className="px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            >
              <option value="P1">P1 - Critical</option>
              <option value="P2">P2 - High</option>
              <option value="P3">P3 - Medium</option>
              <option value="P4">P4 - Low</option>
            </select>
            <input
              placeholder="Affected asset"
              value={affectedAsset}
              onChange={(e) => setAffectedAsset(e.target.value)}
              className="px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
          </div>
          <textarea
            required
            rows={2}
            placeholder="Incident scope and initial indicators..."
            value={description}
            onChange={(e) => setDescription(e.target.value)}
            className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
          />
          <button
            type="submit"
            className="inline-flex items-center gap-1.5 px-4 py-2 rounded-xl text-sm font-semibold bg-gradient-to-r from-cyan-500 to-purple-600 text-white"
          >
            <Plus className="w-4 h-4" />
            Create Incident
          </button>
        </form>
      )}

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-4 space-y-2.5">
          <h2 className="font-semibold text-sm px-1">Incidents ({incidents.length})</h2>
          {incidents.map((inc) => (
            <button
              key={inc.id}
              type="button"
              onClick={() => setSelected(inc)}
              className={`w-full text-left p-3 rounded-xl border transition-colors ${
                selected?.id === inc.id
                  ? 'border-cyan-500/50 bg-cyan-500/10'
                  : 'border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/40'
              }`}
            >
              <div className="flex items-center justify-between gap-2 mb-1">
                <SeverityBadge value={inc.priority} />
                <SeverityBadge value={inc.status} />
              </div>
              <p className="text-sm font-semibold truncate">{inc.title}</p>
              <p className="text-xs text-slate-400 truncate">{inc.affected_asset}</p>
            </button>
          ))}
        </div>

        <div className="lg:col-span-2 rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5 space-y-5">
          {!selected ? (
            <p className="text-sm text-slate-400 py-8 text-center">Select an incident to inspect details.</p>
          ) : (
            <>
              <div className="flex flex-col sm:flex-row sm:items-center justify-between gap-3 border-b border-slate-200 dark:border-cyber-border pb-4">
                <div>
                  <div className="flex items-center gap-2 mb-1">
                    <SeverityBadge value={selected.priority} />
                    <SeverityBadge value={selected.status} />
                  </div>
                  <h2 className="text-xl font-bold">{selected.title}</h2>
                  <p className="text-xs text-slate-400">
                    Asset: {selected.affected_asset || 'N/A'} • Created by {selected.created_by_username}
                  </p>
                </div>
                {canWrite && (
                  <select
                    value={selected.status}
                    onChange={(e) => void handleStatusChange(e.target.value)}
                    aria-label="Update incident status"
                    className="px-3 py-1.5 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
                  >
                    <option value="OPEN">OPEN</option>
                    <option value="INVESTIGATING">INVESTIGATING</option>
                    <option value="CONTAINED">CONTAINED</option>
                    <option value="RESOLVED">RESOLVED</option>
                    <option value="CLOSED">CLOSED</option>
                  </select>
                )}
              </div>

              <p className="text-sm text-slate-600 dark:text-slate-300">{selected.description}</p>

              <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                <div className="space-y-2">
                  <h3 className="text-xs font-semibold uppercase text-slate-400 flex items-center gap-1.5">
                    <FileText className="w-3.5 h-3.5" /> Investigation Notes
                  </h3>
                  <div className="space-y-2 max-h-48 overflow-y-auto">
                    {selected.notes.map((n) => (
                      <div key={n.id} className="p-2.5 rounded-xl bg-slate-50 dark:bg-cyber-black/50 text-xs border border-slate-200 dark:border-cyber-border">
                        <p className="font-semibold text-cyan-400">{n.author_username}</p>
                        <p className="mt-0.5">{n.content}</p>
                      </div>
                    ))}
                  </div>
                  {canWrite && (
                    <form onSubmit={(e) => void handleAddNote(e)} className="flex gap-2">
                      <input
                        value={noteText}
                        onChange={(e) => setNoteText(e.target.value)}
                        placeholder="Add investigation note..."
                        className="flex-1 px-3 py-1.5 text-xs rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
                      />
                      <button
                        type="submit"
                        className="px-3 py-1.5 rounded-xl text-xs font-semibold bg-cyan-500 text-slate-950"
                      >
                        Add
                      </button>
                    </form>
                  )}
                </div>

                <div className="space-y-2">
                  <h3 className="text-xs font-semibold uppercase text-slate-400 flex items-center gap-1.5">
                    <Clock className="w-3.5 h-3.5" /> Timeline
                  </h3>
                  <div className="space-y-2 max-h-56 overflow-y-auto">
                    {selected.timeline.map((ev) => (
                      <div key={ev.id} className="p-2.5 rounded-xl bg-slate-50 dark:bg-cyber-black/50 text-xs border border-slate-200 dark:border-cyber-border">
                        <span className="font-semibold text-purple-400">{ev.event_type}</span> — {ev.description}
                        <p className="text-[11px] text-slate-400 mt-0.5">
                          {ev.actor_username} • {new Date(ev.created_at).toLocaleString()}
                        </p>
                      </div>
                    ))}
                  </div>
                </div>
              </div>

              {canWrite && selected.status !== 'RESOLVED' && (
                <div className="pt-4 border-t border-slate-200 dark:border-cyber-border flex flex-col sm:flex-row gap-2">
                  <input
                    value={resolutionText}
                    onChange={(e) => setResolutionText(e.target.value)}
                    placeholder="Resolution summary report..."
                    className="flex-1 px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
                  />
                  <button
                    type="button"
                    onClick={() => void handleResolve()}
                    className="px-4 py-2 rounded-xl text-sm font-semibold bg-emerald-500 text-slate-950 hover:bg-emerald-400"
                  >
                    Mark Resolved
                  </button>
                </div>
              )}
            </>
          )}
        </div>
      </div>
    </div>
  );
}
