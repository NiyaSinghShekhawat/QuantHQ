function StatCard({ label, value, variant }: { label: string; value: string; variant?: "profit" | "loss" }) {
  const valueClass =
    variant === "profit" ? "text-profit" : variant === "loss" ? "text-loss" : "text-foreground";
  return (
    <div className="rounded-lg border border-border bg-card p-4 shadow-sm">
      <p className="text-sm text-muted">{label}</p>
      <p className={`mt-1 text-2xl font-bold ${valueClass}`}>{value}</p>
    </div>
  );
}

export default function DashboardPage() {
  return (
    <div className="space-y-6">
      <p className="text-muted">
        Professional algorithmic trading research platform for Indian markets.
      </p>
      <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard label="Portfolio Value" value="—" />
        <StatCard label="Open Positions" value="0" />
        <StatCard label="Today's P&L" value="—" variant="profit" />
        <StatCard label="Win Rate" value="—" />
      </div>
      <div className="rounded-lg border border-border bg-card p-6">
        <h3 className="font-semibold">Getting Started</h3>
        <p className="mt-2 text-sm text-muted">
          Phase 1–2 complete: infrastructure and market data ingestion are online.
          Zone detection and TS scoring coming in Phase 3–4.
        </p>
      </div>
    </div>
  );
}
