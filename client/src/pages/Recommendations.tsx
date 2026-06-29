import { useEffect, useState } from "react";
import { getRecommendation } from "../api";
import { Recommendation, SpendingSummary } from "../types";

export function Recommendations() {
  const [recommendation, setRecommendation] = useState<Recommendation | null>(null);
  const [spending, setSpending] = useState<SpendingSummary | null>(null);

  useEffect(() => {
    getRecommendation().then((data) => {
      setRecommendation(data.recommendation);
      setSpending(data.spending);
    });
  }, []);

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-3xl font-bold">Recommendations</h1>
        <p className="mt-1 text-sm text-muted">Transparent rule-based card fit. This is not an approval guarantee.</p>
      </div>

      <section className="panel overflow-hidden">
        <div className="grid gap-0 lg:grid-cols-[0.9fr_1.1fr]">
          <div className="bg-ink p-8 text-white">
            <div className="text-sm font-semibold text-slate-300">Recommended card path</div>
            <div className="mt-4 text-4xl font-bold">{recommendation?.cardType ?? "Profile needed"}</div>
            <div className="mt-4 inline-flex rounded-md bg-white/10 px-3 py-2 text-sm font-semibold">
              {recommendation?.confidence ?? 0}% rule confidence
            </div>
          </div>
          <div className="p-6">
            <h2 className="text-lg font-bold">Explanation</h2>
            <div className="mt-4 space-y-3">
              {(recommendation?.reasons ?? []).map((reason) => (
                <div className="rounded-md border border-line bg-white p-3 text-sm" key={reason}>{reason}</div>
              ))}
            </div>
            <h2 className="mt-6 text-lg font-bold">Credit readiness tips</h2>
            <ul className="mt-3 space-y-2">
              {(recommendation?.readinessTips ?? []).map((tip) => (
                <li className="rounded-md bg-mint-50 p-3 text-sm text-mint-700" key={tip}>{tip}</li>
              ))}
            </ul>
          </div>
        </div>
      </section>

      <section className="panel p-5">
        <h2 className="text-lg font-bold">Spending signal used</h2>
        <p className="mt-2 text-sm text-muted">
          Top category: <span className="font-semibold text-ink">{spending?.topCategory ?? "No transaction data"}</span>.
          Monthly tracked spend: <span className="font-semibold text-ink">${(spending?.monthlyTotal ?? 0).toFixed(2)}</span>.
        </p>
      </section>
    </div>
  );
}
