import { useEffect, useState } from "react";
import { getAdminMetrics } from "../api";
import { CategoryChart } from "../ui/Charts";
import { StatCard } from "../ui/StatCard";

export function Admin() {
  const [metrics, setMetrics] = useState<Awaited<ReturnType<typeof getAdminMetrics>> | null>(null);

  useEffect(() => {
    getAdminMetrics().then(setMetrics);
  }, []);

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-3xl font-bold">Admin Dashboard</h1>
        <p className="mt-1 text-sm text-muted">Aggregate demo trends across local users and transactions.</p>
      </div>

      <div className="grid gap-4 md:grid-cols-5">
        <StatCard label="Demo users" value={metrics?.totalUsers ?? 0} />
        <StatCard label="Transactions" value={metrics?.totalTransactions ?? 0} />
        <StatCard label="Most recommended" value={metrics?.mostRecommendedCardType ?? "n/a"} />
        <StatCard label="Avg monthly spend" value={`$${(metrics?.averageMonthlySpending ?? 0).toFixed(2)}`} />
        <StatCard label="Top category" value={metrics?.topSpendingCategory ?? "n/a"} />
      </div>

      <section className="panel p-5">
        <h2 className="text-lg font-bold">Category demand across users</h2>
        <CategoryChart data={metrics?.categoryTotals ?? []} />
      </section>
    </div>
  );
}
