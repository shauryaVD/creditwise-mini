import { SpendingCategory, SpendingSummary, Transaction } from "../types";

export function summarizeSpending(transactions: Transaction[]): SpendingSummary {
  const categoryMap = new Map<SpendingCategory, number>();
  const monthMap = new Map<string, number>();

  for (const tx of transactions) {
    categoryMap.set(tx.category, (categoryMap.get(tx.category) ?? 0) + tx.amount);
    const month = tx.date.slice(0, 7);
    monthMap.set(month, (monthMap.get(month) ?? 0) + tx.amount);
  }

  const categoryTotals = [...categoryMap.entries()]
    .map(([category, total]) => ({ category, total: round(total) }))
    .sort((a, b) => b.total - a.total);

  const monthlyTrend = [...monthMap.entries()]
    .map(([month, total]) => ({ month, total: round(total) }))
    .sort((a, b) => a.month.localeCompare(b.month));

  const monthlyTotal = monthlyTrend.at(-1)?.total ?? round(transactions.reduce((sum, tx) => sum + tx.amount, 0));
  const topCategory = categoryTotals[0]?.category ?? null;
  const unusualAlert = buildUnusualAlert(categoryTotals);

  return { monthlyTotal, categoryTotals, monthlyTrend, topCategory, unusualAlert };
}

function buildUnusualAlert(categoryTotals: Array<{ category: SpendingCategory; total: number }>) {
  if (categoryTotals.length < 2) return null;
  const [top, second] = categoryTotals;
  if (top.total >= second.total * 1.75 && top.total > 250) {
    return `${top.category} is much higher than other categories this period. Review recent purchases before applying for a new card.`;
  }
  return null;
}

function round(value: number) {
  return Math.round(value * 100) / 100;
}
