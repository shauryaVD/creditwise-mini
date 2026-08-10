# Data Collection Plan

| Data Element | Source | Grain | Use |
|---|---|---|---|
| Application summary | Synthetic generator | One row per application | KPI reporting and segmentation |
| Application events | Synthetic generator | One row per process stage | Bottleneck and journey analysis |
| Defect category | Synthetic generator | Application | Pareto and quality controls |
| Queue wait time | Event timestamps | Stage event | SLA and bottleneck monitoring |
| Quality audit flag | Synthetic generator | Application | Control plan and QA sampling |

The fixed random seed and generation logic are stored in `src/generate_data.py`. Data is synthetic and reproducible.
