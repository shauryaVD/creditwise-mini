import Papa from "papaparse";
import { useEffect, useState } from "react";
import { addTransaction, getTransactions, uploadTransactions } from "../api";
import { CategoryChart, MonthlyTrendChart } from "../ui/Charts";
import { categories, SpendingCategory, SpendingSummary, Transaction } from "../types";

export function Transactions() {
  const [transactions, setTransactions] = useState<Transaction[]>([]);
  const [summary, setSummary] = useState<SpendingSummary | null>(null);
  const [form, setForm] = useState({ date: "2026-06-28", merchant: "", category: "Groceries" as SpendingCategory, amount: 25 });

  async function refresh() {
    const data = await getTransactions();
    setTransactions(data.transactions);
    setSummary(data.summary);
  }

  useEffect(() => {
    refresh();
  }, []);

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    await addTransaction(form);
    setForm({ ...form, merchant: "", amount: 25 });
    await refresh();
  }

  async function handleCsv(file: File) {
    Papa.parse<Record<string, string>>(file, {
      header: true,
      skipEmptyLines: true,
      complete: async (results) => {
        const rows = results.data
          .map((row) => ({
            date: row.date,
            merchant: row.merchant,
            category: row.category as SpendingCategory,
            amount: Number(row.amount)
          }))
          .filter((row) => row.date && row.merchant && categories.includes(row.category) && row.amount > 0);
        if (rows.length) {
          await uploadTransactions(rows);
          await refresh();
        }
      }
    });
  }

  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-3xl font-bold">Transactions</h1>
        <p className="mt-1 text-sm text-muted">Add demo purchases manually or upload CSV columns: date, merchant, category, amount.</p>
      </div>

      <div className="grid gap-5 xl:grid-cols-[0.8fr_1.2fr]">
        <section className="panel p-5">
          <h2 className="text-lg font-bold">Add transaction</h2>
          <form className="mt-4 space-y-4" onSubmit={handleSubmit}>
            <label>
              <span className="label">Date</span>
              <input className="input mt-1" type="date" value={form.date} onChange={(e) => setForm({ ...form, date: e.target.value })} />
            </label>
            <label>
              <span className="label">Merchant</span>
              <input className="input mt-1" value={form.merchant} onChange={(e) => setForm({ ...form, merchant: e.target.value })} />
            </label>
            <label>
              <span className="label">Category</span>
              <select className="input mt-1" value={form.category} onChange={(e) => setForm({ ...form, category: e.target.value as SpendingCategory })}>
                {categories.map((category) => <option key={category}>{category}</option>)}
              </select>
            </label>
            <label>
              <span className="label">Amount</span>
              <input className="input mt-1" type="number" min="0.01" step="0.01" value={form.amount} onChange={(e) => setForm({ ...form, amount: Number(e.target.value) })} />
            </label>
            <button className="btn-primary w-full" type="submit">Add transaction</button>
          </form>

          <div className="mt-6 rounded-md border border-dashed border-line p-4">
            <div className="text-sm font-bold">Upload CSV</div>
            <p className="mt-1 text-xs text-muted">Expected headers: date, merchant, category, amount</p>
            <input className="mt-3 block w-full text-sm" type="file" accept=".csv" onChange={(e) => e.target.files?.[0] && handleCsv(e.target.files[0])} />
          </div>
        </section>

        <section className="panel p-5">
          <h2 className="text-lg font-bold">Transaction ledger</h2>
          <div className="mt-3 max-h-[520px] overflow-auto rounded-md border border-line">
            <table className="w-full text-left text-sm">
              <thead className="sticky top-0 bg-slate-50 text-xs uppercase text-muted">
                <tr>
                  <th className="px-3 py-2">Date</th>
                  <th className="px-3 py-2">Merchant</th>
                  <th className="px-3 py-2">Category</th>
                  <th className="px-3 py-2 text-right">Amount</th>
                </tr>
              </thead>
              <tbody className="divide-y divide-line">
                {transactions.map((tx) => (
                  <tr key={tx.id}>
                    <td className="px-3 py-2">{tx.date}</td>
                    <td className="px-3 py-2 font-semibold">{tx.merchant}</td>
                    <td className="px-3 py-2">{tx.category}</td>
                    <td className="px-3 py-2 text-right font-semibold">${tx.amount.toFixed(2)}</td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </div>

      <div className="grid gap-5 xl:grid-cols-2">
        <section className="panel p-5">
          <h2 className="text-lg font-bold">Spending by category</h2>
          <CategoryChart data={summary?.categoryTotals ?? []} />
        </section>
        <section className="panel p-5">
          <h2 className="text-lg font-bold">Monthly trend</h2>
          <MonthlyTrendChart data={summary?.monthlyTrend ?? []} />
        </section>
      </div>
    </div>
  );
}
