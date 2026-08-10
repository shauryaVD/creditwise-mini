# Metric Definitions

| Metric | Definition |
|---|---|
| Application volume | Count of synthetic application IDs |
| Cycle time | Hours from application creation to final status notification event |
| Processing time | Sum of touch-time minutes across process events |
| Wait time | Sum of queue or non-touch wait minutes across process events |
| First-pass yield | Share of applications with no missing documents, defects, or rework |
| Manual-review rate | Share of applications routed to manual review |
| Rework rate | Share of applications with `rework_count > 0` |
| Missing-document rate | Share of applications with `missing_document_flag = 1` |
| Abandonment rate | Share of applications with `abandoned_flag = 1` |
| SLA compliance | Share of applications at or below 72 cycle-time hours |
| Defects per 100 applications | Defect-bearing applications divided by volume, multiplied by 100 |
| Quality-audit pass rate | Share of applications passing the synthetic closure audit |
| Recommendation-to-application conversion | Share of applications where selected card equals recommended card in the synthetic data |
