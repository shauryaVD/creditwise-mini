# Dashboard Wireframes

## Executive Process Scorecard

```mermaid
flowchart TD
  A[Filters: date, province, channel, risk band, card] --> B[KPI Tiles]
  B --> C[Current vs Improved Comparison]
  B --> D[Monthly Performance Trend]
  C --> E[Target Status Callouts]
```

## Application Journey and Bottlenecks

```mermaid
flowchart LR
  A[Process Funnel] --> B[Stage Wait and Processing Time]
  B --> C[Bottleneck Ranking]
  C --> D[Cases Approaching SLA Breach]
  B --> E[Manual Review and Rework by Stage]
```

## Quality and Control Centre

```mermaid
flowchart TD
  A[Defect Pareto] --> B[Quality Audit Failures]
  C[SPC Cycle Time Chart] --> D[Weekly SLA Compliance]
  D --> E[Metric Targets and Alert Status]
```
