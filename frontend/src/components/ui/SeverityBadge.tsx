const BADGE_MAP: Record<string, string> = {
  CRITICAL: 'bg-rose-500/15 text-rose-400 border-rose-500/30',
  P1: 'bg-rose-500/15 text-rose-400 border-rose-500/30',
  MALICIOUS: 'bg-rose-500/15 text-rose-400 border-rose-500/30',
  THREAT: 'bg-rose-500/15 text-rose-400 border-rose-500/30',
  HIGH: 'bg-orange-500/15 text-orange-400 border-orange-500/30',
  P2: 'bg-orange-500/15 text-orange-400 border-orange-500/30',
  SUSPICIOUS: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
  MEDIUM: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
  P3: 'bg-amber-500/15 text-amber-400 border-amber-500/30',
  ACKNOWLEDGED: 'bg-purple-500/15 text-purple-400 border-purple-500/30',
  INVESTIGATING: 'bg-purple-500/15 text-purple-400 border-purple-500/30',
  LOW: 'bg-cyan-500/15 text-cyan-400 border-cyan-500/30',
  P4: 'bg-cyan-500/15 text-cyan-400 border-cyan-500/30',
  INFO: 'bg-slate-500/15 text-slate-400 border-slate-500/30',
  NORMAL: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
  RESOLVED: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
  REMEDIATED: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
  ACTIVE: 'bg-emerald-500/15 text-emerald-400 border-emerald-500/30',
  OPEN: 'bg-rose-500/15 text-rose-400 border-rose-500/30',
};

export function SeverityBadge({ value }: { value: string }) {
  const key = (value || 'INFO').toUpperCase();
  const cls = BADGE_MAP[key] || 'bg-slate-500/15 text-slate-400 border-slate-500/30';
  return (
    <span
      className={`inline-flex items-center px-2.5 py-0.5 rounded-full text-xs font-semibold border ${cls}`}
    >
      {key}
    </span>
  );
}
