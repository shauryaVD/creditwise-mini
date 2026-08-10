# Tableau Dashboard Build Guide

## Data Sources and Relationships

1. Connect to all CSVs in `process-intelligence/data/tableau/`.
2. Relate `application_summary` to `application_events` on `application_id`.
3. Use `daily_process_metrics`, `weekly_process_metrics`, `defect_pareto`, `queue_monitoring`, and `metric_targets` as separate logical tables for purpose-built sheets.

## Global Filters

- Date range: `application_created_at`
- Province
- Acquisition channel
- Risk band
- Selected card
- Scenario: current vs improved

## Parameters

- SLA target hours: default `72`
- Queue alert hours: default `48`
- Scenario comparator: current vs improved

## Page 1: Executive Process Scorecard

Worksheets:

- KPI tiles: total applications, average cycle time, median cycle time, first-pass yield, SLA compliance, manual-review rate, abandonment rate, quality-audit pass rate.
- Current vs improved comparison: side-by-side bars using `current_state_or_improved`.
- Monthly trend: line chart by month for average cycle time and SLA compliance.

Marks:

- Use bars for scenario comparison.
- Use dual-axis line chart only where labels remain readable.
- Color current state red/orange and improved state green/blue.

Tooltip:

- Scenario, metric value, target, synthetic-data disclaimer.

## Page 2: Application Journey and Bottlenecks

Worksheets:

- Stage funnel by `stage_sequence` and `stage_name`.
- Stage processing and wait time bars.
- Application aging distribution by cycle-time band.
- Manual-review volume by week.
- Rework by stage.
- Bottleneck ranking from `queue_monitoring.csv`.
- Cases approaching SLA breach: applications above 48 hours and below 72 hours.

Marks:

- Sort bottlenecks by descending average wait hours.
- Use stacked bars for processing versus wait time.
- Use stage sequence as the process order.

## Page 3: Quality and Control Centre

Worksheets:

- Defect Pareto using `defect_pareto.csv`.
- Daily individuals chart using `daily_process_metrics.average_cycle_time_hours`.
- Weekly SLA compliance.
- First-pass yield trend.
- Quality-audit failures by scenario and defect.
- Metric targets and alert status.

SPC:

- Use daily average cycle time as the individuals chart measure.
- Add average, upper control limit, and lower control limit reference lines from Tableau calculations or a prepared SPC table if extended.

## Formatting

- Title all dashboards as synthetic CreditPath process simulation.
- Add a footer note: "Synthetic portfolio data only. Not real customers, banks, or production outcomes."
- Keep dashboard width at 1280px for portfolio screenshots.

## Testing Steps

1. Refresh extracts or CSV connections.
2. Confirm row counts match generated CSV files.
3. Confirm global filters affect application-level sheets.
4. Confirm event-level sheets preserve stage order.
5. Confirm all percentages are formatted as percentages, not whole-number rates.
6. Confirm no workbook text implies real banking data or production impact.
