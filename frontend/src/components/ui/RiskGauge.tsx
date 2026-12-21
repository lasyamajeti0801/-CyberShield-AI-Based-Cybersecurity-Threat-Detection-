interface RiskGaugeProps {
  score: number;
  level: string;
  components: Record<string, number>;
}

export function RiskGauge({ score, level, components }: RiskGaugeProps) {
  const clamped = Math.max(0, Math.min(100, score));
  const barColor =
    clamped >= 75
      ? 'from-rose-500 to-orange-500'
      : clamped >= 50
        ? 'from-orange-400 to-amber-400'
        : clamped >= 25
          ? 'from-amber-400 to-cyan-400'
          : 'from-emerald-400 to-cyan-500';

  return (
    <div className="rounded-2xl border border-slate-200 dark:border-cyber-border bg-white dark:bg-cyber-navy/85 p-5 space-y-4">
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-base font-semibold">Enterprise Risk Posture</h2>
          <p className="text-xs text-slate-400">
            Weighted composite of threats, anomalies, asset criticality, vulnerabilities, and incidents
          </p>
        </div>
        <div className="text-right">
          <span className="text-2xl font-bold text-cyan-400">{clamped.toFixed(1)}</span>
          <span className="text-xs text-slate-400"> / 100 ({level})</span>
        </div>
      </div>

      <div className="w-full h-3 rounded-full bg-slate-200 dark:bg-cyber-black overflow-hidden">
        <div
          className={`h-full rounded-full bg-gradient-to-r ${barColor} transition-all duration-500`}
          style={{ width: `${clamped}%` }}
        />
      </div>

      <div className="grid grid-cols-2 sm:grid-cols-5 gap-2 text-xs">
        {Object.entries(components).map(([k, v]) => (
          <div
            key={k}
            className="p-2.5 rounded-xl bg-slate-50 dark:bg-cyber-black/50 border border-slate-200 dark:border-cyber-border"
          >
            <p className="text-[11px] text-slate-400 truncate">{k.replace('_component', '')}</p>
            <p className="font-semibold mt-0.5">{Number(v).toFixed(1)}</p>
          </div>
        ))}
      </div>
    </div>
  );
}
