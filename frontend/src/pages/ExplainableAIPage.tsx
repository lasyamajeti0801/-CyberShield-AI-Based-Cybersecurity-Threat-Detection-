import React, { useState } from 'react';
import { Sparkles } from 'lucide-react';
import { Bar, BarChart, CartesianGrid, Cell, ResponsiveContainer, Tooltip, XAxis, YAxis } from 'recharts';
import { SeverityBadge } from '../components/ui/SeverityBadge';
import { useToast } from '../hooks/useContexts';
import api from '../services/api';
import { ExplanationResponse } from '../types';

export function ExplainableAIPage() {
  const { showToast } = useToast();
  const [method, setMethod] = useState<'both' | 'shap' | 'lime'>('both');
  const [srcBytes, setSrcBytes] = useState(72000);
  const [packetCount, setPacketCount] = useState(980);
  const [synFlags, setSynFlags] = useState(410);
  const [failedLogins, setFailedLogins] = useState(0);
  const [loading, setLoading] = useState(false);
  const [result, setResult] = useState<ExplanationResponse | null>(null);

  const handleExplain = async (e: React.FormEvent) => {
    e.preventDefault();
    setLoading(true);
    try {
      const res = await api.post<ExplanationResponse>('/threats/explain/', {
        method,
        record: {
          duration: 0.3,
          protocol: 'TCP',
          src_bytes: srcBytes,
          dst_bytes: 120,
          packet_count: packetCount,
          failed_logins: failedLogins,
          syn_flag_count: synFlags,
          ack_flag_count: 2,
          dst_port: 80,
        },
      });
      setResult(res.data);
      showToast('SHAP & LIME feature attributions computed.', 'success');
    } catch {
      showToast('Failed to generate XAI explanation.', 'error');
    } finally {
      setLoading(false);
    }
  };

  const shapChart = result?.shap_attributions
    ? Object.entries(result.shap_attributions).map(([feature, impact]) => ({ feature, impact }))
    : [];
  const limeChart = result?.lime_attributions
    ? Object.entries(result.lime_attributions).map(([feature, impact]) => ({ feature, impact }))
    : [];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Explainable AI (SHAP & LIME)</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Inspect feature importance, local SHAP/LIME attributions, confidence scores, and model limitations.
        </p>
      </div>

      <form
        onSubmit={(e) => void handleExplain(e)}
        className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5 grid grid-cols-1 sm:grid-cols-5 gap-4 items-end"
      >
        <div>
          <label className="block text-xs mb-1">Explainer Method</label>
          <select
            value={method}
            onChange={(e) => setMethod(e.target.value as 'both' | 'shap' | 'lime')}
            className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
          >
            <option value="both">SHAP + LIME</option>
            <option value="shap">SHAP Only</option>
            <option value="lime">LIME Only</option>
          </select>
        </div>
        <div>
          <label className="block text-xs mb-1">Src Bytes</label>
          <input
            type="number"
            value={srcBytes}
            onChange={(e) => setSrcBytes(Number(e.target.value))}
            className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
          />
        </div>
        <div>
          <label className="block text-xs mb-1">Packet Count</label>
          <input
            type="number"
            value={packetCount}
            onChange={(e) => setPacketCount(Number(e.target.value))}
            className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
          />
        </div>
        <div>
          <label className="block text-xs mb-1">SYN / Failed Logins</label>
          <div className="flex gap-2">
            <input
              type="number"
              value={synFlags}
              onChange={(e) => setSynFlags(Number(e.target.value))}
              aria-label="SYN flag count"
              className="w-1/2 px-2 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
            <input
              type="number"
              value={failedLogins}
              onChange={(e) => setFailedLogins(Number(e.target.value))}
              aria-label="Failed login count"
              className="w-1/2 px-2 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            />
          </div>
        </div>
        <button
          type="submit"
          disabled={loading}
          className="inline-flex items-center justify-center gap-2 py-2.5 px-4 rounded-xl text-sm font-semibold bg-gradient-to-r from-cyan-500 to-purple-600 text-white hover:opacity-95 disabled:opacity-60"
        >
          <Sparkles className="w-4 h-4" />
          {loading ? 'Explaining...' : 'Explain Prediction'}
        </button>
      </form>

      {result && (
        <div className="space-y-6">
          <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
            <div className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-4">
              <p className="text-xs text-slate-400">Prediction</p>
              <div className="mt-2">
                <SeverityBadge value={result.prediction} />
              </div>
            </div>
            <div className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-4">
              <p className="text-xs text-slate-400">Model Confidence</p>
              <p className="mt-1 text-xl font-bold text-cyan-400">
                {(result.confidence * 100).toFixed(2)}%
              </p>
            </div>
            <div className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-4">
              <p className="text-xs text-slate-400">Model Used</p>
              <p className="mt-1 text-sm font-semibold">
                {result.model.algorithm} ({result.model.version})
              </p>
            </div>
          </div>

          <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
            <div className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5">
              <h2 className="font-semibold mb-4">SHAP Feature Attributions</h2>
              <div className="h-72">
                <ResponsiveContainer width="100%" height="100%">
                  <BarChart data={shapChart} layout="vertical">
                    <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                    <XAxis type="number" stroke="#94a3b8" fontSize={11} />
                    <YAxis dataKey="feature" type="category" width={120} stroke="#94a3b8" fontSize={11} />
                    <Tooltip
                      contentStyle={{ backgroundColor: '#0a0f1e', borderColor: '#1e293b', borderRadius: 12 }}
                    />
                    <Bar dataKey="impact" radius={[0, 4, 4, 0]}>
                      {shapChart.map((d) => (
                        <Cell key={d.feature} fill={d.impact >= 0 ? '#f43f5e' : '#06b6d4'} />
                      ))}
                    </Bar>
                  </BarChart>
                </ResponsiveContainer>
              </div>
            </div>

            {limeChart.length > 0 && (
              <div className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5">
                <h2 className="font-semibold mb-4">LIME Local Feature Weights</h2>
                <div className="h-72">
                  <ResponsiveContainer width="100%" height="100%">
                    <BarChart data={limeChart} layout="vertical">
                      <CartesianGrid strokeDasharray="3 3" stroke="#1e293b" />
                      <XAxis type="number" stroke="#94a3b8" fontSize={11} />
                      <YAxis dataKey="feature" type="category" width={120} stroke="#94a3b8" fontSize={11} />
                      <Tooltip
                        contentStyle={{ backgroundColor: '#0a0f1e', borderColor: '#1e293b', borderRadius: 12 }}
                      />
                      <Bar dataKey="impact" radius={[0, 4, 4, 0]}>
                        {limeChart.map((d) => (
                          <Cell key={d.feature} fill={d.impact >= 0 ? '#8b5cf6' : '#06b6d4'} />
                        ))}
                      </Bar>
                    </BarChart>
                  </ResponsiveContainer>
                </div>
              </div>
            )}

            <div className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5 space-y-4">
              <h2 className="font-semibold">Top Contributing Risk Factors</h2>
              <div className="space-y-2">
                {result.contributing_risk_factors.map((f) => (
                  <div
                    key={f.feature}
                    className="flex items-center justify-between p-2.5 rounded-xl bg-slate-50 dark:bg-cyber-black/50 border border-slate-200 dark:border-cyber-border text-xs"
                  >
                    <div>
                      <span className="font-semibold">{f.feature}</span>
                      <span className="text-slate-400 ml-2">(val: {f.raw_value})</span>
                    </div>
                    <SeverityBadge value={f.direction === 'increases_risk' ? 'HIGH' : 'LOW'} />
                  </div>
                ))}
              </div>
              <div className="pt-3 border-t border-slate-200 dark:border-cyber-border">
                <h3 className="text-xs font-semibold uppercase text-amber-400 mb-2">
                  Model Limitations
                </h3>
                <ul className="list-disc pl-4 space-y-1 text-xs text-slate-400">
                  {result.model_limitations.map((lim, i) => (
                    <li key={i}>{lim}</li>
                  ))}
                </ul>
              </div>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
