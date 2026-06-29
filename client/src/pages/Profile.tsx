import { useEffect, useState } from "react";
import { getProfile, saveProfile } from "../api";

export function Profile() {
  const [form, setForm] = useState({
    income: 45000,
    student: false,
    carriesBalance: false,
    priority: "cashback" as const,
    creditScoreRange: "unknown" as const,
    monthlyDebtPayment: 0
  });
  const [saved, setSaved] = useState(false);

  useEffect(() => {
    getProfile().then((profile) => {
      if (profile) {
        setForm({
          income: profile.income,
          student: profile.student,
          carriesBalance: profile.carriesBalance,
          priority: profile.priority,
          creditScoreRange: profile.creditScoreRange,
          monthlyDebtPayment: profile.monthlyDebtPayment
        });
      }
    });
  }, []);

  async function handleSubmit(event: React.FormEvent) {
    event.preventDefault();
    await saveProfile(form);
    setSaved(true);
    window.setTimeout(() => setSaved(false), 2000);
  }

  return (
    <div className="mx-auto max-w-3xl space-y-5">
      <div>
        <h1 className="text-3xl font-bold">Profile</h1>
        <p className="mt-1 text-sm text-muted">Basic financial context used for transparent card matching.</p>
      </div>
      <form className="panel space-y-5 p-5" onSubmit={handleSubmit}>
        <div className="grid gap-4 md:grid-cols-2">
          <label>
            <span className="label">Annual income</span>
            <input className="input mt-1" type="number" value={form.income} onChange={(e) => setForm({ ...form, income: Number(e.target.value) })} />
          </label>
          <label>
            <span className="label">Monthly debt payment</span>
            <input className="input mt-1" type="number" value={form.monthlyDebtPayment} onChange={(e) => setForm({ ...form, monthlyDebtPayment: Number(e.target.value) })} />
          </label>
          <label>
            <span className="label">Credit score range</span>
            <select className="input mt-1" value={form.creditScoreRange} onChange={(e) => setForm({ ...form, creditScoreRange: e.target.value as any })}>
              <option value="unknown">Unknown</option>
              <option value="poor">Poor</option>
              <option value="fair">Fair</option>
              <option value="good">Good</option>
              <option value="excellent">Excellent</option>
            </select>
          </label>
          <label>
            <span className="label">Primary card goal</span>
            <select className="input mt-1" value={form.priority} onChange={(e) => setForm({ ...form, priority: e.target.value as any })}>
              <option value="cashback">Earn cashback</option>
              <option value="travel">Travel rewards</option>
              <option value="low-interest">Lower interest</option>
              <option value="build-credit">Build credit</option>
            </select>
          </label>
        </div>
        <div className="grid gap-3 md:grid-cols-2">
          <label className="flex items-center gap-3 rounded-md border border-line p-3 text-sm font-semibold">
            <input type="checkbox" checked={form.student} onChange={(e) => setForm({ ...form, student: e.target.checked })} />
            I am a student or new credit builder
          </label>
          <label className="flex items-center gap-3 rounded-md border border-line p-3 text-sm font-semibold">
            <input type="checkbox" checked={form.carriesBalance} onChange={(e) => setForm({ ...form, carriesBalance: e.target.checked })} />
            I may carry a balance month to month
          </label>
        </div>
        <div className="flex items-center gap-3">
          <button className="btn-primary" type="submit">Save profile</button>
          {saved ? <span className="text-sm font-semibold text-mint-700">Profile saved</span> : null}
        </div>
      </form>
    </div>
  );
}
