export function LoadingSkeleton({ rows = 4 }: { rows?: number }) {
  return (
    <div className="space-y-3 animate-pulse" aria-busy="true" aria-label="Loading content">
      <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
        <div className="h-24 rounded-2xl bg-slate-200 dark:bg-slate-800/70" />
        <div className="h-24 rounded-2xl bg-slate-200 dark:bg-slate-800/70" />
        <div className="h-24 rounded-2xl bg-slate-200 dark:bg-slate-800/70" />
      </div>
      {Array.from({ length: rows }).map((_, i) => (
        <div key={i} className="h-12 rounded-xl bg-slate-200 dark:bg-slate-800/50" />
      ))}
    </div>
  );
}
