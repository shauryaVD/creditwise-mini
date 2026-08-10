# Current-State Process

```mermaid
flowchart TD
  A[Customer creates or updates CreditPath profile] --> B[Uploads transactions or enters spending preferences]
  B --> C[CreditPath produces recommendations]
  C --> D[Customer selects recommended card]
  D --> E[Customer starts application]
  E --> F[Completeness validation]
  F -->|Missing information| G[Rework request]
  G --> F
  F -->|Complete| H[Eligibility and risk rules]
  H -->|Inconsistent routing| I[Manual review queue]
  H -->|Automated path| J[Decision prepared]
  I --> J
  J --> K{Outcome}
  K -->|Approved| L[Status notification]
  K -->|Declined| L
  K -->|Pending| M[Queue aging]
  M --> L
  G -->|Customer disengages| N[Abandoned]
```

Current-state pain points in the synthetic model include delayed validation, inconsistent routing, high manual-review wait time, missing-document rework, and late status notifications.
