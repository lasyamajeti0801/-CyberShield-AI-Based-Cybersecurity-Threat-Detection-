import React, { useCallback, useEffect, useState } from 'react';
import { BrainCircuit, CheckCircle2, Play, Upload } from 'lucide-react';
import { SeverityBadge } from '../components/ui/SeverityBadge';
import { LoadingSkeleton } from '../components/ui/Skeleton';
import { useAuth, useToast } from '../hooks/useContexts';
import api from '../services/api';
import { DatasetRecord, MLModelVersion, PaginatedResponse } from '../types';

const ALL_ALGORITHMS = [
  { id: 'random_forest', label: 'Random Forest' },
  { id: 'logistic_regression', label: 'Logistic Regression' },
  { id: 'decision_tree', label: 'Decision Tree' },
  { id: 'svm', label: 'Support Vector Machine' },
  { id: 'xgboost', label: 'XGBoost' },
  { id: 'ann', label: 'Artificial Neural Network (TF)' },
];

export function ModelsPage() {
  const { canWrite } = useAuth();
  const { showToast } = useToast();
  const [models, setModels] = useState<MLModelVersion[]>([]);
  const [datasets, setDatasets] = useState<DatasetRecord[]>([]);
  const [loading, setLoading] = useState(true);
  const [selectedDataset, setSelectedDataset] = useState('');
  const [selectedAlgos, setSelectedAlgos] = useState<string[]>(['random_forest', 'xgboost']);
  const [includeAnomaly, setIncludeAnomaly] = useState(true);
  const [training, setTraining] = useState(false);

  const loadAll = useCallback(async () => {
    try {
      const [mRes, dRes] = await Promise.all([
        api.get<PaginatedResponse<MLModelVersion>>('/threats/models/'),
        api.get<PaginatedResponse<DatasetRecord>>('/monitoring/datasets/records/'),
      ]);
      setModels(mRes.data.results);
      setDatasets(dRes.data.results);
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    void loadAll();
  }, [loadAll]);

  const toggleAlgo = (id: string) => {
    setSelectedAlgos((prev) =>
      prev.includes(id) ? prev.filter((a) => a !== id) : [...prev, id],
    );
  };

  const handleUploadDataset = async (e: React.ChangeEvent<HTMLInputElement>) => {
    const file = e.target.files?.[0];
    if (!file) return;
    const fd = new FormData();
    fd.append('file', file);
    fd.append('name', file.name.replace('.csv', ''));
    try {
      await api.post('/monitoring/datasets/', fd, {
        headers: { 'Content-Type': 'multipart/form-data' },
      });
      showToast('Dataset validated and uploaded.', 'success');
      await loadAll();
    } catch {
      showToast('Dataset schema validation failed.', 'error');
    } finally {
      e.target.value = '';
    }
  };

  const handleGenerateSynth = async () => {
    await api.post('/monitoring/datasets/', {
      name: `Synthetic-Benchmark-${Date.now().toString().slice(-4)}`,
      dataset_type: 'CUSTOM',
      generate_synthetic: true,
      rows: 400,
    });
    showToast('Synthetic benchmark dataset generated.', 'success');
    await loadAll();
  };

  const handleTrain = async () => {
    if (selectedAlgos.length === 0 && !includeAnomaly) {
      showToast('Select at least one algorithm.', 'warning');
      return;
    }
    setTraining(true);
    try {
      await api.post('/threats/models/train/', {
        dataset_id: selectedDataset || undefined,
        algorithms: selectedAlgos,
        include_anomaly: includeAnomaly,
      });
      showToast('Models trained and evaluated with measured metrics.', 'success');
      await loadAll();
    } catch {
      showToast('Training failed.', 'error');
    } finally {
      setTraining(false);
    }
  };

  const activateModel = async (id: string) => {
    await api.post(`/threats/models/${id}/activate/`);
    showToast('Active model updated.', 'success');
    await loadAll();
  };

  if (loading) return <LoadingSkeleton />;

  return (
    <div className="space-y-6">
      <div>
        <h1 className="text-2xl font-bold">Model & Dataset Management</h1>
        <p className="text-sm text-slate-500 dark:text-slate-400">
          Validate public datasets (CICIDS2017, UNSW-NB15, NSL-KDD, CIC-DDoS2019, TON_IoT), train ML models, and compare measured metrics.
        </p>
      </div>

      {canWrite && (
        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5 space-y-4">
            <div className="flex items-center justify-between">
              <span className="font-semibold">Datasets ({datasets.length})</span>
              <div className="flex gap-2">
                <button
                  type="button"
                  onClick={() => void handleGenerateSynth()}
                  className="px-3 py-1.5 rounded-xl text-xs font-semibold bg-purple-500/20 text-purple-300 border border-purple-500/30"
                >
                  Generate Synthetic
                </button>
                <label className="inline-flex items-center gap-1.5 px-3 py-1.5 rounded-xl text-xs font-semibold bg-cyan-500/20 text-cyan-300 border border-cyan-500/30 cursor-pointer">
                  <Upload className="w-3.5 h-3.5" />
                  Upload CSV
                  <input
                    type="file"
                    accept=".csv"
                    className="hidden"
                    onChange={(e) => void handleUploadDataset(e)}
                  />
                </label>
              </div>
            </div>
            <select
              value={selectedDataset}
              onChange={(e) => setSelectedDataset(e.target.value)}
              aria-label="Select training dataset"
              className="w-full px-3 py-2 text-sm rounded-xl border border-slate-200 dark:border-cyber-border bg-slate-50 dark:bg-cyber-black/60"
            >
              <option value="">Built-in Synthetic Benchmark (400 flows)</option>
              {datasets
                .filter((d) => d.is_valid)
                .map((d) => (
                  <option key={d.id} value={d.id}>
                    {d.name} ({d.dataset_type}, {d.row_count} rows)
                  </option>
                ))}
            </select>
          </div>

          <div className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5 space-y-4">
            <div className="flex items-center gap-2 font-semibold">
              <BrainCircuit className="w-5 h-5 text-cyan-400" />
              <span>Train & Evaluate Algorithms</span>
            </div>
            <div className="grid grid-cols-2 gap-2 text-xs">
              {ALL_ALGORITHMS.map((a) => (
                <label key={a.id} className="flex items-center gap-2 cursor-pointer">
                  <input
                    type="checkbox"
                    checked={selectedAlgos.includes(a.id)}
                    onChange={() => toggleAlgo(a.id)}
                    className="accent-cyan-500"
                  />
                  <span>{a.label}</span>
                </label>
              ))}
              <label className="col-span-2 flex items-center gap-2 cursor-pointer pt-1 border-t border-slate-200 dark:border-cyber-border">
                <input
                  type="checkbox"
                  checked={includeAnomaly}
                  onChange={(e) => setIncludeAnomaly(e.target.checked)}
                  className="accent-purple-500"
                />
                <span>Include Isolation Forest, Autoencoder & Statistical Anomaly Models</span>
              </label>
            </div>
            <button
              type="button"
              disabled={training}
              onClick={() => void handleTrain()}
              className="inline-flex items-center gap-2 px-4 py-2 rounded-xl text-sm font-semibold bg-gradient-to-r from-cyan-500 to-purple-600 text-white"
            >
              <Play className="w-4 h-4" />
              {training ? 'Training Models...' : 'Train & Benchmark'}
            </button>
          </div>
        </div>
      )}

      <div className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5 overflow-x-auto">
        <h2 className="font-semibold mb-4">Model Version Registry & Comparison</h2>
        <table className="w-full text-sm text-left">
          <thead className="text-xs uppercase text-slate-400 border-b border-slate-200 dark:border-cyber-border">
            <tr>
              <th className="py-2 pr-3">Algorithm</th>
              <th className="py-2 pr-3">Version</th>
              <th className="py-2 pr-3">Task</th>
              <th className="py-2 pr-3">Accuracy</th>
              <th className="py-2 pr-3">Precision</th>
              <th className="py-2 pr-3">Recall</th>
              <th className="py-2 pr-3">F1</th>
              <th className="py-2 pr-3">FPR</th>
              <th className="py-2 pr-3">Latency</th>
              <th className="py-2 pr-3">Confusion (TP/FP/FN/TN)</th>
              <th className="py-2">Status</th>
            </tr>
          </thead>
          <tbody className="divide-y divide-slate-200 dark:divide-cyber-border/70">
            {models.map((m) => (
              <tr key={m.id}>
                <td className="py-2.5 pr-3 font-medium">{m.algorithm}</td>
                <td className="py-2.5 pr-3">{m.version}</td>
                <td className="py-2.5 pr-3">{m.task_type}</td>
                <td className="py-2.5 pr-3">{(m.accuracy * 100).toFixed(1)}%</td>
                <td className="py-2.5 pr-3">{(m.precision * 100).toFixed(1)}%</td>
                <td className="py-2.5 pr-3">{(m.recall * 100).toFixed(1)}%</td>
                <td className="py-2.5 pr-3 font-semibold text-cyan-400">
                  {(m.f1_score * 100).toFixed(1)}%
                </td>
                <td className="py-2.5 pr-3">{(m.false_positive_rate * 100).toFixed(2)}%</td>
                <td className="py-2.5 pr-3">{m.inference_latency_ms.toFixed(3)} ms</td>
                <td className="py-2.5 pr-3 font-mono text-xs">{m.confusion_matrix ? `${m.confusion_matrix.tp}/${m.confusion_matrix.fp}/${m.confusion_matrix.fn}/${m.confusion_matrix.tn}` : "-"}</td>
                <td className="py-2.5">
                  {m.is_active ? (
                    <SeverityBadge value="ACTIVE" />
                  ) : (
                    canWrite && (
                      <button
                        type="button"
                        onClick={() => void activateModel(m.id)}
                        className="inline-flex items-center gap-1 px-2 py-1 rounded-lg text-xs bg-cyan-500/15 text-cyan-400 border border-cyan-500/30"
                      >
                        <CheckCircle2 className="w-3.5 h-3.5" />
                        Activate
                      </button>
                    )
                  )}
                </td>
              </tr>
            ))}
          </tbody>
        </table>
      </div>
    </div>
  );
}
