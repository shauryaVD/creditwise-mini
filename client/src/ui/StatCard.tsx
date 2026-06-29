export function StatCard({ label, value, helper }: { label: string; value: string | number; helper?: string }) {
  return (
    <div className="panel p-4">
      <div className="label">{label}</div>
      <div className="mt-2 text-2xl font-bold text-ink">{value}</div>
      {helper ? <div className="mt-1 text-sm text-muted">{helper}</div> : null}
    </div>
  );
}
