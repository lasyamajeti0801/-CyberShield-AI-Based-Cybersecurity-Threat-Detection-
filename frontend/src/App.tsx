import { ShieldCheck } from 'lucide-react';

export function App() {
  return (
    <div className="min-h-screen bg-cyber-black text-slate-100 flex items-center justify-center p-6">
      <div className="max-w-lg w-full rounded-2xl border border-cyber-border bg-cyber-navy/90 p-8 shadow-2xl">
        <div className="flex items-center gap-3 mb-4">
          <div className="p-2.5 rounded-xl bg-cyan-500/15 border border-cyan-500/30 text-cyan-400">
            <ShieldCheck className="w-7 h-7" />
          </div>
          <div>
            <h1 className="text-xl font-bold tracking-tight">CyberShield</h1>
            <p className="text-xs text-purple-400 font-medium">
              AI-Based Cybersecurity Threat Detection System
            </p>
          </div>
        </div>
        <p className="text-sm text-slate-400">
          Frontend workspace initialized with React, TypeScript, Vite, and Tailwind CSS.
        </p>
      </div>
    </div>
  );
}

export default App;
