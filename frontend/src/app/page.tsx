import { Activity, ShieldAlert, Network, GitBranch } from "lucide-react";

export default function HomePage() {
  return (
    <main className="flex-1 p-8 max-w-6xl mx-auto w-full space-y-8">
      <header className="border-b border-zinc-800 pb-6">
        <div className="flex items-center justify-between">
          <div>
            <h1 className="text-2xl font-semibold tracking-tight text-zinc-50">
              AgentDrift
            </h1>
            <p className="text-sm text-zinc-400 mt-1">
              Communication-Aware Behavioral Drift Detection &amp; Adaptive Recovery
            </p>
          </div>
          <span className="inline-flex items-center gap-2 rounded-full bg-emerald-500/10 px-3 py-1 text-xs font-medium text-emerald-400 border border-emerald-500/20">
            <span className="h-2 w-2 rounded-full bg-emerald-400" />
            Phase 1 Infrastructure Ready
          </span>
        </div>
      </header>

      <section className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-4">
        <div className="rounded-lg border border-zinc-800 bg-zinc-900/50 p-5 space-y-2">
          <div className="flex items-center justify-between text-zinc-400">
            <span className="text-xs font-medium uppercase tracking-wider">
              Monitored Agents
            </span>
            <Activity className="h-4 w-4" />
          </div>
          <p className="text-2xl font-semibold text-zinc-100">0</p>
          <p className="text-xs text-zinc-500">Pending Phase 2 network setup</p>
        </div>

        <div className="rounded-lg border border-zinc-800 bg-zinc-900/50 p-5 space-y-2">
          <div className="flex items-center justify-between text-zinc-400">
            <span className="text-xs font-medium uppercase tracking-wider">
              Active Incidents
            </span>
            <ShieldAlert className="h-4 w-4" />
          </div>
          <p className="text-2xl font-semibold text-zinc-100">0</p>
          <p className="text-xs text-zinc-500">Detection engine in Phase 4</p>
        </div>

        <div className="rounded-lg border border-zinc-800 bg-zinc-900/50 p-5 space-y-2">
          <div className="flex items-center justify-between text-zinc-400">
            <span className="text-xs font-medium uppercase tracking-wider">
              Network Edges
            </span>
            <Network className="h-4 w-4" />
          </div>
          <p className="text-2xl font-semibold text-zinc-100">0</p>
          <p className="text-xs text-zinc-500">Coordination graph in Phase 4</p>
        </div>

        <div className="rounded-lg border border-zinc-800 bg-zinc-900/50 p-5 space-y-2">
          <div className="flex items-center justify-between text-zinc-400">
            <span className="text-xs font-medium uppercase tracking-wider">
              Experiments
            </span>
            <GitBranch className="h-4 w-4" />
          </div>
          <p className="text-2xl font-semibold text-zinc-100">0</p>
          <p className="text-xs text-zinc-500">Evaluation suite in Phase 8</p>
        </div>
      </section>
    </main>
  );
}
