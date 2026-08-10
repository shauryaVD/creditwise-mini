# Future-State Process

```mermaid
flowchart TD
  A[Profile and spending inputs] --> B[Recommendation produced]
  B --> C[Card selected]
  C --> D[Application starts with standardized required fields]
  D --> E[Upfront completeness validation]
  E -->|Missing item| F[Immediate document prompt]
  F --> D
  E -->|Complete| G[Eligibility pre-check]
  G --> H[Risk-based automated routing]
  H -->|Low risk| I[Automated decision path]
  H -->|Exception| J[Manual review checklist]
  J --> K[Closure quality check]
  I --> K
  K --> L[Status notification]
  K --> M[Queue and SLA monitoring]
```

The future state is simulated through lower missing-document probability, reduced low-risk manual routing, shorter queue waits, better checklist quality, and customer status notifications.
