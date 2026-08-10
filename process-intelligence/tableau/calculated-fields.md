# Tableau Calculated Fields

Create these calculated fields in Tableau.

## SLA Compliance

```text
1 - AVG([sla_breach_flag])
```

Format as percentage.

## First-Pass Yield

```text
AVG([first_pass_flag])
```

## Manual Review Rate

```text
AVG([manual_review_flag])
```

## Abandonment Rate

```text
AVG([abandoned_flag])
```

## Rework Rate

```text
AVG(IIF([rework_count] > 0, 1, 0))
```

## Defects Per 100 Applications

```text
SUM(IIF([defect_category] <> "None", 1, 0)) / COUNT([application_id]) * 100
```

## Cycle Time SLA Status

```text
IF [total_cycle_time_hours] > 72 THEN "Breached" ELSE "Within SLA" END
```

## Scenario Label

```text
IF [current_state_or_improved] = "current" THEN "Current synthetic state" ELSE "Improved simulated state" END
```
