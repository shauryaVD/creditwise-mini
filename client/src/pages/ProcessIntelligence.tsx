import { Activity, Bell, ClipboardCheck, Route, ShieldCheck } from "lucide-react";
import { StatCard } from "../ui/StatCard";

const kpis = [
  { label: "Synthetic apps", value: "50k+" },
  { label: "Cycle target", value: "72h" },
  { label: "Control focus", value: "SLA" },
  { label: "Data source", value: "Simulated" }
];

const controls = [
  { icon: ClipboardCheck, title: "Upfront validation", body: "Required fields and document prompts are modeled before queue time accumulates." },
  { icon: Route, title: "Risk-based routing", body: "Lower-risk applications follow automated paths while exceptions move to review." },
  { icon: Bell, title: "Status notifications", body: "Customer updates are treated as a process control for abandonment risk." },
  { icon: ShieldCheck, title: "Closure QA", body: "A final quality check helps prevent reopenings and inconsistent outcomes." }
];

export function ProcessIntelligence() {
  return (
    <div className="space-y-5">
      <div>
        <h1 className="text-3xl font-bold">Process Intelligence</h1>
        <p className="mt-1 max-w-3xl text-sm text-muted">
          Internal demo view for the synthetic CreditPath application-operations case study. The full dashboard is designed for Tableau; these values are representative portfolio labels, not production metrics.
        </p>
      </div>

      <div className="grid gap-4 md:grid-cols-4">
        {kpis.map((kpi) => (
          <StatCard key={kpi.label} label={kpi.label} value={kpi.value} />
        ))}
      </div>

      <section className="panel p-5">
        <div className="flex items-start gap-3">
          <div className="mt-1 rounded-md bg-brand-50 p-2 text-brand-700">
            <Activity size={20} />
          </div>
          <div>
            <h2 className="text-lg font-bold">Operational journey modeled after recommendation selection</h2>
            <p className="mt-1 text-sm leading-6 text-muted">
              The case study follows profile updates, spending input, card recommendation, card selection, application start, validation, eligibility/risk rules, manual review, missing-information rework, final decision, and status notification.
            </p>
          </div>
        </div>
      </section>

      <section className="grid gap-4 lg:grid-cols-4">
        {controls.map((item) => (
          <article className="panel p-5" key={item.title}>
            <div className="mb-4 flex h-10 w-10 items-center justify-center rounded-md bg-emerald-50 text-emerald-700">
              <item.icon size={20} />
            </div>
            <h3 className="text-base font-bold">{item.title}</h3>
            <p className="mt-2 text-sm leading-6 text-muted">{item.body}</p>
          </article>
        ))}
      </section>
    </div>
  );
}
