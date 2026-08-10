# Generated Synthetic Metrics Summary

These figures are calculated from the local synthetic dataset. They are not production CreditPath results and do not represent real applicants, banks, or customers.

| Metric | Current synthetic state | Improved simulated state |
|---|---:|---:|
| Application Count | 25000 | 25000 |
| Average Cycle Time Hours | 40.14 | 15.52 |
| Median Cycle Time Hours | 33.55 | 8.66 |
| Average Wait Time Hours | 37.53 | 13.7 |
| Average Processing Time Hours | 2.61 | 1.82 |
| First Pass Yield Pct | 52.31 | 71.41 |
| Manual Review Rate Pct | 26.1 | 17.97 |
| Rework Rate Pct | 44.08 | 25.76 |
| Missing Document Rate Pct | 22.34 | 12.08 |
| Abandonment Rate Pct | 6.4 | 1.96 |
| Sla Compliance Pct | 83.26 | 99.35 |
| Defects Per 100 Applications | 13.18 | 5.94 |
| Quality Audit Pass Pct | 96.43 | 98.89 |
| Average Customer Contacts | 0.9 | 0.43 |
| Recommendation To Application Conversion Pct | 84.18 | 88.6 |

## Strongest Current-State Associations

| Target | Feature | Correlation | Note |
|---|---|---:|---|
| abandoned_flag | customer_contact_count | 0.3974 | directional association in synthetic data; not causal proof |
| abandoned_flag | total_wait_time_hours | 0.2085 | directional association in synthetic data; not causal proof |
| abandoned_flag | rework_count | 0.2053 | directional association in synthetic data; not causal proof |
| abandoned_flag | processing_time_hours | 0.1679 | directional association in synthetic data; not causal proof |
| abandoned_flag | missing_document_flag | 0.1672 | directional association in synthetic data; not causal proof |
| abandoned_flag | manual_review_flag | 0.0905 | directional association in synthetic data; not causal proof |
| sla_breach_flag | total_wait_time_hours | 0.7863 | directional association in synthetic data; not causal proof |
| sla_breach_flag | processing_time_hours | 0.616 | directional association in synthetic data; not causal proof |
