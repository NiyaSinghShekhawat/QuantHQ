function StubPage({ title, description }: { title: string; description: string }) {
  return (
    <div className="rounded-lg border border-border bg-card p-6">
      <h3 className="text-lg font-semibold">{title}</h3>
      <p className="mt-2 text-sm text-muted">{description}</p>
    </div>
  );
}

export default function TradesPage() {
  return (
    <StubPage
      title="Trades"
      description="View open and closed trades with full TS breakdown and reasoning. Available in Phase 7."
    />
  );
}
