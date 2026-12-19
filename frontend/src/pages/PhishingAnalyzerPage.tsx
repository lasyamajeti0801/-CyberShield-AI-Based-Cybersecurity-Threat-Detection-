import React, { useCallback, useEffect, useState } from 'react';
import { MailWarning, ShieldAlert } from 'lucide-react';
import { ColumnDef, DataTable } from '../components/ui/DataTable';
import { SeverityBadge } from '../components/ui/SeverityBadge';
import { useAuth, useToast } from '../hooks/useContexts';
import api from '../services/api';
import { PaginatedResponse, PhishingAnalysis } from '../types';

export function PhishingAnalyzerPage() {
  const { canWrite } = useAuth();
  const { showToast } = useToast();
  const [url, setUrl] = useState('');
  const [emailText, setEmailText] = useState('');
  const [result, setResult] = useState<PhishingAnalysis | null>(null);
  const [history, setHistory] = useState<PhishingAnalysis[]>([]);
  const [analyzing, setAnalyzing] = useState(false);

  const loadHistory = useCallback(async () => {
    try {
      const res = await api.get<PaginatedResponse<PhishingAnalysis>>('/threats/phishing/history/');
      setHistory(res.data.results);
    } catch {
      // ignore initial empty
    }
  }, []);

  useEffect(() => {
    void loadHistory();
  }, [loadHistory]);

  const handleAnalyze = async (e: React.FormEvent) => {
    e.preventDefault();
    setAnalyzing(true);
    try {
      const res = await api.post<PhishingAnalysis>('/threats/phishing/analyze/', {
        url,
        email_text: emailText,
      });
      setResult(res.data);
      showToast(`Phishing risk classified as ${res.data.risk_category}`, 'info');
      await loadHistory();
    } catch {
      showToast('Provide a URL or email text to analyze.', 'error');
    } finally {
      setAnalyzing(false);
    }
  };

  const columns: ColumnDef<PhishingAnalysis>[] = [
    { key: 'type', header: 'Type', render: (r) => r.input_type },
    { key: 'subj', header: 'Supplied Input', render: (r) => <span className="text-xs font-mono truncate max-w-xs block">{r.subject_or_url}</span> },
    { key: 'cat', header: 'Risk Category', render: (r) => <SeverityBadge value={r.risk_category} /> },
    { key: 'conf', header: 'Confidence', render: (r) => `${(r.confidence * 100).toFixed(1)}%` },
  ];

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Offline Phishing Detection</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Analyze suspicious URLs and email text offline. CyberShield never visits or resolves supplied URLs.
        </p>
      </div>

      {canWrite && (
        <form
          onSubmit={(e) => void handleAnalyze(e)}
          className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5 space-y-4"
        >
          <div className="flex items-center gap-2 font-semibold">
            <MailWarning className="w-5 h-5 text-amber-400" />
            <span>Analyze URL / Email Content</span>
          </div>
          <input
            value={url}
            onChange={(e) => setUrl(e.target.value)}
            placeholder="http://192.168.10.5/verify-login-secure.tk"
            className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
          />
          <textarea
            rows={4}
            value={emailText}
            onChange={(e) => setEmailText(e.target.value)}
            placeholder="Paste suspicious email body text for offline lexical analysis..."
            className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
          />
          <button
            type="submit"
            disabled={analyzing}
            className="px-5 py-2.5 rounded-xl text-sm font-semibold bg-gradient-to-r from-cyan-500 to-purple-600 text-white hover:opacity-95 disabled:opacity-60"
          >
            {analyzing ? 'Analyzing Offline...' : 'Run Offline Phishing Check'}
          </button>
        </form>
      )}

      {result && (
        <div className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5 space-y-3">
          <div className="flex items-center justify-between">
            <div className="flex items-center gap-2 font-semibold">
              <ShieldAlert className="w-5 h-5 text-cyan-400" />
              <span>Analysis Result</span>
            </div>
            <div className="flex items-center gap-3">
              <span className="text-xs text-slate-400">
                Confidence: {(result.confidence * 100).toFixed(1)}%
              </span>
              <SeverityBadge value={result.risk_category} />
            </div>
          </div>
          <div className="grid grid-cols-1 md:grid-cols-2 gap-4 text-xs">
            <div>
              <p className="font-semibold mb-1 text-amber-400">Suspicious Indicators</p>
              <ul className="list-disc pl-4 space-y-1 text-slate-300">
                {result.suspicious_indicators.map((ind, i) => (
                  <li key={i}>{ind}</li>
                ))}
              </ul>
            </div>
            <div>
              <p className="font-semibold mb-1 text-cyan-400">Recommended Defensive Actions</p>
              <ul className="list-disc pl-4 space-y-1 text-slate-300">
                {result.recommended_actions.map((act, i) => (
                  <li key={i}>{act}</li>
                ))}
              </ul>
            </div>
          </div>
        </div>
      )}

      <DataTable data={history} columns={columns} searchPlaceholder="Search phishing analysis history..." />
    </div>
  );
}
