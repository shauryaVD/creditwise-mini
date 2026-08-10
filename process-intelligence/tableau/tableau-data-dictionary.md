# Tableau Data Dictionary

| Data Source | Grain | Primary Use |
|---|---|---|
| `application_summary.csv` | One row per synthetic application | Scorecard, segmentation, current vs improved comparison |
| `application_events.csv` | One row per stage event | Funnel, bottlenecks, queue aging, rework by stage |
| `daily_process_metrics.csv` | Day and scenario | SPC and daily monitoring |
| `weekly_process_metrics.csv` | Week and scenario | Weekly trend reporting |
| `defect_pareto.csv` | Defect category and scenario | Quality Pareto |
| `queue_monitoring.csv` | Stage and scenario | Queue alerts and bottleneck ranking |
| `metric_targets.csv` | Metric | Reference targets |
| `data_dictionary.csv` | Field | Metadata |
