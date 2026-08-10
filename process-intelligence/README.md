# CreditPath Process Intelligence

CreditPath is a portfolio web MVP for credit-card recommendations and spending insights. This folder extends that product context with a synthetic Lean Six Sigma and analytics case study for the operational journey after a customer selects a recommended card and starts an application.

All data, defects, results, applicants, customer journeys, controls, and improvements in this folder are synthetic or simulated. Nothing here comes from Capital One, a bank, real applicants, or real CreditPath users.

## Business Problem

The case study asks how CreditPath could reduce application processing time, prevent errors and rework, reduce abandonment, and improve service-level compliance while maintaining operational controls.

## DMAIC Method

- Define: project charter, SIPOC, voice of customer, CTQs, current-state process.
- Measure: deterministic synthetic application and event datasets with KPI definitions.
- Analyze: bottlenecks, defect Pareto, segmentation, correlations, and driver analysis.
- Improve: simulated future state with completeness checks, risk-based routing, queue controls, and status notifications.
- Control: metric owners, thresholds, QA sampling, escalation actions, and SPC monitoring.

## Architecture

```mermaid
flowchart LR
  A[Customer information and spending data] --> B[CreditPath recommendation engine]
  B --> C[Card selection]
  C --> D[Simulated application workflow]
  D --> E[SQL and Python process analysis]
  E --> F[Lean Six Sigma improvements]
  F --> G[Tableau monitoring and control]
```

## Data

The generator creates at least 50,000 synthetic applications across a 12-month window, split between current-state and improved-state scenarios. It also creates one event row per process stage.

Modeled relationships include:

- Missing documents increase rework, customer contacts, wait time, and SLA breach risk.
- Manual review increases queue time.
- Higher rework lowers first-pass yield and quality-audit pass probability.
- Longer cycle time and more rework increase abandonment probability.
- Improved-state routing, validation, notifications, and checklists reduce defects and waiting.

## Tableau Artifact

Tableau-ready CSV files are generated in `data/tableau/`:

- `application_summary.csv`
- `application_events.csv`
- `daily_process_metrics.csv`
- `weekly_process_metrics.csv`
- `defect_pareto.csv`
- `queue_monitoring.csv`
- `metric_targets.csv`
- `data_dictionary.csv`

No `.twb`, `.twbx`, or `.hyper` file is claimed unless it is actually generated and validated in your local environment. The Tableau construction guide is in `tableau/dashboard-build-guide.md`, and static design previews are generated under `tableau/dashboard-preview/`.

## How To Run

```bash
cd process-intelligence
make data
make validate
make analysis
make visuals
make test
```

Use a smaller local sample for quick iteration:

```bash
make data APP_COUNT=1000
make validate APP_COUNT=1000
make analysis
make visuals
make test
```

## Reproducibility

The fixed random seed is defined in `config/metrics.yaml`. The generated metrics are calculated from CSV outputs by the scripts in `src/`; the report files describe the method and should not be treated as hard-coded evidence.

## Results

Run `make report` to generate local data and `reports/generated-metrics-summary.md`. The executive narrative is in `reports/executive-summary.md`; metric definitions are in `reports/metric-definitions.md`.

## Limitations

- This is a portfolio simulation, not a production operations study.
- Correlation outputs identify directional synthetic associations only; they are not causal proof.
- The Tableau deliverable is a build-ready artifact and construction guide unless Tableau is installed and a workbook is manually built and tested.
- No real banking, applicant, customer, or employment impact is implied.
