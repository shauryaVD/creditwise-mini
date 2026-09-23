# CreditPath Power BI Analytics Plan

## Decision and scope

Build a companion Power BI report for a **synthetic CreditPath credit-health portfolio**. It demonstrates the portfolio-monitoring work a credit/product analytics team could perform while preserving CreditPath's identity as a Canadian credit-card readiness and spending-insights product.

The report is not embedded in the React application, is not an underwriting or default-prediction model, and does not imply that the live app collects this information. A versioned `.pbix`, deterministic synthetic data, SQL, Power Query documentation, DAX definitions, screenshots, and validation evidence are the portfolio artifacts.

### Current CreditPath evidence and boundary

| Current source data | Supported use | What it cannot support |
|---|---|---|
| `users` | Demo user key and creation date | Portfolio population beyond demo users. |
| `profiles` | Annual income, monthly debt payment, score **range**, card goal | Numerical score history, revolving balances/limits, or payment behavior. |
| `transactions` | Purchase-spend category and trend analysis | Credit utilization, statement balances, or payment obligations. |
| `process-intelligence/` CSVs | Separate synthetic application-operations case study | Customer credit-health reporting; these sources must not be combined. |

The analytics case study therefore introduces a separate, clearly labelled synthetic portfolio. It never derives credit-health metrics from the current score range or purchase transaction data.

## Repository layout

```text
analytics/
  POWERBI_IMPLEMENTATION_PLAN.md     # architecture and decision record
  README.md                           # setup, scope, limitations, screenshots
  data/raw/                           # deterministic synthetic source extracts
  data/curated/                       # accepted Power BI-ready extracts
  sql/analytics_schema.sql
  sql/credit_portfolio_views.sql
  sql/validation_queries.sql
  powerquery/transformations.md
  dax/measures.md
  docs/data-model.md
  docs/dashboard-spec.md
  docs/findings.md                    # empty until reproducible results exist
  screenshots/
  tests/test_generator.py
  tests/test_data_quality.py
```

The live application remains SQLite. The analytics data set starts as local files plus portable SQLite-compatible SQL; a PostgreSQL migration is neither assumed nor required.

## Analytical grain and data model

The model deliberately separates customer state from account exposure. This prevents customers with several cards from being over-weighted in score, income, DTI, or risk measures.

| Table | Grain and primary key | Purpose and required fields |
|---|---|---|
| `DimUser` | One row/customer; `UserID` | Synthetic user attributes, `ActiveFromMonth`, optional `InactiveAfterMonth`, cohort, and non-sensitive demo attributes. |
| `DimCreditAccount` | One row/revolving account; `AccountID` | Account type and account-open/close dates. `UserID` is lineage only, not a relationship to `DimUser`. Limits belong in account snapshots because they can change. |
| `DimDate` | One row/calendar date; `Date` | Year, quarter, month, `YearMonth`, `MonthEnd`, and `IsMonthEnd`. Mark as the Power BI date table. |
| `DimRiskCategory` | One row/monitoring segment; `RiskCategoryKey` | Low Risk, Moderate Risk, Elevated Risk, High Risk and display order. This small conformed dimension is necessary to apply the *customer-derived* risk segment consistently to customer, account-exception, and payment visuals. |
| `FactCustomerSnapshot` | One row/customer-month; `CustomerSnapshotID = UserID + SnapshotDate` | Numerical `CreditScore`, customer aggregate balance/limit, weighted `CustomerUtilizationRatio`, `MonthlyGrossIncome`, `MonthlyDebtPayment`, `DTIRatio`, score/DTI bands, prior score band, score movement, three-month score change, payment-history segment, customer risk key/reason, and risk component flags. |
| `FactAccountSnapshot` | One row/account-month; `AccountSnapshotID = AccountID + SnapshotDate` | `UserID`, limit, balance, `AccountUtilizationRatio`, utilization band, MoM utilization change, and account-exception flags. |
| `FactPayments` | One row/payment obligation; `PaymentID` | `UserID`, `AccountID`, `DueDate`, due/paid amounts, payment status, days late, missed flag, and the **customer-derived risk key at the due month**. |
| `AuditDataQuality` | One row/entity/refresh | Disconnected audit summary with expected, arrived, accepted, rejected, and duplicate counts plus `IsCurrentRefresh`. Detailed rejected-record/rule evidence remains in a separate staging exception query. This avoids double-counting audit totals across rules or refreshes. |

### Relationship diagram

```text
DimUser (1) ─────────────► (*) FactCustomerSnapshot ◄───────────── (1) DimDate [SnapshotDate]
      │                                  ▲
      │                                  │
      ├──────────────────► (*) FactAccountSnapshot  ◄───────────── (1) DimCreditAccount
      │                                  ▲
      │                                  │
      └──────────────────► (*) FactPayments         ◄───────────── (1) DimCreditAccount
                                         ▲
                                         │
                                      (1) DimDate [DueDate]

DimRiskCategory (1) ───► (*) FactCustomerSnapshot
DimRiskCategory (1) ───► (*) FactAccountSnapshot   (customer risk key copied as context only)
DimRiskCategory (1) ───► (*) FactPayments           (customer risk key at due month)

AuditDataQuality is intentionally disconnected.
```

Every relationship is one-to-many from dimension to fact and filters in one direction only. `DimUser` has direct relationships to all three facts; do **not** relate it to `DimCreditAccount`, because that creates unnecessary alternate filter paths. The account dimension's `UserID` remains audit lineage.

`SnapshotDate` is the active date relationship for both snapshot facts. `DueDate` is the active date relationship for payments. No inactive date relationship is needed now because payment posting date is not collected. If a later dataset adds `PaidDate`, keep `DueDate` active and add `PaidDate` as an inactive relationship used only by explicitly named measures with `USERELATIONSHIP`.

There are no fact-to-fact joins. A customer risk key is calculated once from `FactCustomerSnapshot`, then copied into account/payment rows as an **as-of contextual attribute**. It is not independently recalculated there and must never be used to count customers from account or payment rows.

## Decimal-ratio convention

All stored ratios use decimals, never percentage points.

| Meaning | Stored value | Power BI display |
|---|---:|---|
| 35% utilization | `0.35` | `35.0%` |
| 43% DTI | `0.43` | `43.0%` |
| 97% on-time rate | `0.97` | `97.0%` |

Every threshold follows the same convention: utilization `0.30`, `0.50`, `0.75`, `0.90`; DTI `0.36`, `0.43`, `0.50`. SQL and Power Query retain decimal values; only Power BI formatting renders percentages. No SQL view may multiply a ratio by 100.

## Synthetic portfolio design

Generate 500 synthetic customers for 12 month-end snapshots, each with 1–3 revolving accounts and a realistic sequence of payment obligations. Use a recorded fixed random seed, data version, and `synthetic_data = true` field in every source extract.

The generator must use dependent, noisy relationships rather than independent random columns:

- Customer score evolves from the prior month with modest noise, utilization, payment, and debt-burden effects.
- Customer utilization is always `SUM(account balances) / SUM(account limits)` for that customer-month. Its materialized value in `FactCustomerSnapshot` is reconciled against `FactAccountSnapshot`.
- Accounts can behave differently within one customer portfolio, including an account exception with high utilization while the customer's aggregate utilization stays moderate.
- Late/missed payments increase the probability of subsequent weaker score movement, but exceptions remain possible; no generated rule makes a high-utilization customer automatically low-scoring.
- Some cohorts improve, some deteriorate temporarily, and some move between score bands.

This creates analysis-worthy variation without claiming causality or real financial behaviour.

## SQL / export design

Build the analytics schema outside the live product tables. Illustrative ratio logic below stores decimals.

```sql
CREATE TABLE customer_snapshots (
  customer_snapshot_id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL,
  snapshot_date DATE NOT NULL,
  credit_score INTEGER NOT NULL CHECK (credit_score BETWEEN 300 AND 900),
  total_revolving_credit_limit NUMERIC NOT NULL CHECK (total_revolving_credit_limit > 0),
  total_revolving_credit_balance NUMERIC NOT NULL CHECK (total_revolving_credit_balance >= 0),
  customer_utilization_ratio NUMERIC NOT NULL CHECK (customer_utilization_ratio BETWEEN 0 AND 1),
  monthly_gross_income NUMERIC NOT NULL CHECK (monthly_gross_income > 0),
  monthly_debt_payment NUMERIC NOT NULL CHECK (monthly_debt_payment >= 0),
  dti_ratio NUMERIC NOT NULL CHECK (dti_ratio >= 0),
  previous_score_band TEXT,
  score_movement_category TEXT,
  three_month_score_change INTEGER,
  payment_history_segment TEXT,
  risk_category_key TEXT NOT NULL,
  risk_reason TEXT NOT NULL,
  UNIQUE (user_id, snapshot_date)
);

CREATE TABLE account_snapshots (
  account_snapshot_id TEXT PRIMARY KEY,
  account_id TEXT NOT NULL,
  user_id TEXT NOT NULL,
  snapshot_date DATE NOT NULL,
  credit_limit NUMERIC NOT NULL CHECK (credit_limit > 0),
  credit_balance NUMERIC NOT NULL CHECK (credit_balance >= 0),
  account_utilization_ratio NUMERIC NOT NULL CHECK (account_utilization_ratio BETWEEN 0 AND 1),
  account_utilization_mom_change NUMERIC,
  high_utilization_75_flag INTEGER NOT NULL,
  critical_utilization_90_flag INTEGER NOT NULL,
  sharp_utilization_increase_flag INTEGER NOT NULL,
  customer_risk_category_key TEXT NOT NULL,
  UNIQUE (account_id, snapshot_date)
);

CREATE TABLE payments (
  payment_id TEXT PRIMARY KEY,
  user_id TEXT NOT NULL,
  account_id TEXT NOT NULL,
  due_date DATE NOT NULL,
  amount_due NUMERIC NOT NULL CHECK (amount_due >= 0),
  amount_paid NUMERIC NOT NULL CHECK (amount_paid >= 0),
  payment_status TEXT NOT NULL CHECK (payment_status IN ('On Time', 'Late', 'Missed')),
  days_late INTEGER NOT NULL CHECK (days_late >= 0),
  customer_risk_category_key TEXT NOT NULL
);
```

```sql
CREATE VIEW vw_bi_customer_snapshot AS
SELECT customer_snapshot_id, user_id, snapshot_date, credit_score,
       total_revolving_credit_limit, total_revolving_credit_balance,
       customer_utilization_ratio, monthly_gross_income,
       monthly_debt_payment, dti_ratio, risk_category_key, risk_reason
FROM customer_snapshots;

CREATE VIEW vw_bi_account_snapshot AS
SELECT account_snapshot_id, account_id, user_id, snapshot_date,
       credit_limit, credit_balance, account_utilization_ratio,
       customer_risk_category_key
FROM account_snapshots;

CREATE VIEW vw_bi_payment AS
SELECT payment_id, user_id, account_id, due_date, amount_due, amount_paid,
       payment_status, days_late,
       CASE WHEN payment_status = 'Missed' THEN 1 ELSE 0 END AS missed_payment_flag,
       customer_risk_category_key
FROM payments;
```

Derived customer ratios are calculated in the generator/SQL export layer, then reconciled in validation SQL. Power Query standardizes and validates; DAX aggregates and applies time intelligence. Do not reimplement the risk model in DAX.

## Power Query and data-quality contract

1. Stage raw extracts without loading them to the model. Type dates as Date, money as fixed decimal, scores/days late as whole number, and ratios as decimal numbers formatted as Percentage only in the semantic model.
2. Trim text, standardize payment statuses to `On Time`, `Late`, or `Missed`, and quarantine unknown status values.
3. Validate business keys: one customer snapshot per `UserID`/month, one account snapshot per `AccountID`/month, and unique `PaymentID`. Duplicate keys are rejected, never summed.
4. Reject/quarantine invalid score ranges, missing required fields, negative balances, non-positive limits, account utilization outside `0–1`, negative days late, and inconsistent payment status/days-late combinations. The generator keeps balances within limits, so an over-limit row is a rejected synthetic record unless a future scenario explicitly supports it.
5. Reconcile each customer-month's materialized balance, limit, and utilization to the sum/divide result from its account snapshots. Reconcile risk keys on account/payment rows back to the customer-month rule result.
6. Derive display-only score, customer-utilization, account-utilization, and DTI bands after validation. Keep their source decimal thresholds unchanged.
7. Load an `AuditDataQuality` summary containing entity, refresh ID, `IsCurrentRefresh`, expected rows, arrived distinct business keys, accepted rows, rejected rows, and duplicate rows. Keep record-level rejected reasons in a staging exception query, not in the summary rows. The audit summary has no model relationships.

### Coverage versus quality

These guardrails intentionally answer different questions.

- **Data Completeness Rate**: `arrived distinct expected customer-month keys / expected active customer-month keys`. The expected set is `DimUser × DimDate[MonthEnd]`, restricted to months on/after `ActiveFromMonth` and, if present, on/before `InactiveAfterMonth`. This correctly handles cohorts instead of multiplying all customers by all months. A received but invalid record contributes to arrival coverage but fails quality.
- **Data Quality Pass Rate**: `accepted submitted records / (accepted submitted records + rejected submitted records)`, calculated separately by entity and overall from the audit table. Missing customer-months are not hidden inside this rate.

Track separate coverage checks for accounts and payment obligations when their generation contract defines an expected universe, but present customer-month completeness as the portfolio-health guardrail.

## KPI framework

No performance target is set before the synthetic baseline exists. The report uses three outcome KPIs, two diagnostics, and two integrity guardrails.

| Role | Metric | Correct source / definition | Decision support |
|---|---|---|---|
| Outcome | Average Credit Score | Mean `FactCustomerSnapshot[CreditScore]` at customer-month grain | Is customer credit health changing? |
| Outcome | On-Time Payment Rate | On-time `FactPayments` events / all payment events | Is repayment behaviour weakening? |
| Outcome | High-Risk Customer Rate | High-risk customer snapshots / customer snapshots | How much of the portfolio warrants investigation? |
| Diagnostic | Portfolio Utilization | Account-snapshot balance sum / account-snapshot limit sum | Is aggregate revolving exposure rising? |
| Diagnostic | Average DTI | Mean customer-month debt-payment / gross-income ratio | Is debt-burden proxy changing? |
| Guardrail | Data Completeness Rate | Arrived expected customer-month keys / expected active keys | Are apparent trends coverage-safe? |
| Guardrail | Data Quality Pass Rate | Accepted submitted records / accepted plus rejected records | Are loaded records trustworthy? |

## Explainable risk methodology

Risk is assigned **once per customer-month** in `FactCustomerSnapshot`. It is a synthetic portfolio-monitoring label, never an approval category, default prediction, or universal underwriting rule.

| Customer-level signal | Watch | Elevated | High |
|---|---:|---:|---:|
| Credit score | `< 660` | `< 600` | `< 550` |
| Weighted customer utilization | `>= 0.50` | `>= 0.75` | `>= 0.90` |
| DTI proxy | `>= 0.36` | `>= 0.43` | `>= 0.50` |
| Prior three months' payments | one late | one missed | two or more missed |
| Three-month score change | `<= -20` | `<= -40` | `<= -60` |

Apply the most severe level for each signal, then classify in order:

1. `High Risk`: one High signal or at least two Elevated signals.
2. `Elevated Risk`: one Elevated signal or at least two Watch signals.
3. `Moderate Risk`: one Watch signal.
4. `Low Risk`: no listed signals.

`RiskReason` contains the triggered signal names and observed values (for example, weighted utilization, missed-payment count, and score change), not an opaque score. The data-quality suite verifies that the reason matches the component flags and final segment.

### Account-level exceptions are separate

`FactAccountSnapshot` has monitoring flags for `AccountUtilizationRatio >= 0.75`, `>= 0.90`, and a sharp MoM rise (`>= 0.20` ratio points with current utilization `>= 0.50`). These identify account-level exceptions only. A highly utilized account does not automatically make its customer high risk: the risk model uses the customer's weighted total balance / total limit ratio.

## Six report pages

Every page displays “Synthetic portfolio monitoring data — not a lending decision” and uses CreditPath's restrained navy, blue, mint, amber, and red palette. Core Date and User slicers synchronize across facts. Risk, score, DTI, and customer-utilization filters apply to customer-grain visuals; account-utilization filters apply to account-grain visuals. Do not synchronize a filter across a fact it cannot validly filter.

| Page | Analytical purpose and grain-aware content |
|---|---|
| 1. Credit Health Executive Overview | At a glance: average customer score and MoM change, **weighted portfolio utilization** from accounts, customer DTI, payment-event on-time rate, high-risk customer count/rate. Customer score/risk distribution, customer score trend, account-derived utilization trend, and a customer-level utilization-versus-score scatter make grain explicit. |
| 2. Credit Score Trend Analysis | Customer-month score trend, prior month, MoM, rolling score, analytical movement groups, score-band migration, and customer score-change versus customer utilization/DTI. Payment context is descriptive and the customer investigation table is at customer grain. |
| 3. Credit Utilization Analysis | Side-by-side weighted portfolio/customer utilization and **median account utilization**. Customer portfolio-utilization distribution, account-utilization distribution, account balance/limit totals, customer utilization versus score, and account-exception table make the weighted-versus-average distinction visible. |
| 4. Payment Behavior and Delinquency | Payment-event KPIs, status mix/trend, customer payment-history segment versus customer score, descriptive pre/post missed-payment view, and customer drill-through. It states association only, never causation. |
| 5. Debt / DTI Analysis | Customer-month DTI: average/median DTI, income, debt payment, customer shares above `0.36`/`0.43`, bands, customer-level DTI/score scatter and trend. Subtitle defines the debt-burden proxy. |
| 6. Risk Segmentation and Customer Analysis | Customer risk counts, customer score/utilization/DTI by risk, payment rates by risk (using the as-of customer-derived risk key), score-band × customer-utilization heatmap, risk reasons, and an at-risk customer table. Drill-through passes `UserID` to customer score/utilization/DTI trends, account snapshots, payment ledger, and risk history. |

Score movement groups are analytical groupings: significant improvement `>= +30`, slight improvement `+10` to `+29`, stable `-9` to `+9`, slight decline `-29` to `-10`, significant decline `<= -30`. Score bands are documented portfolio display bands, not financial-industry rules.

## Core DAX measures

`DimDate` is marked as the date table. Monthly snapshot visuals default to one MonthEnd or use the current month-axis context. Ratios are formatted as Percentage; formulas use decimal ratios.

| Measure | DAX | Meaning and grain |
|---|---|---|
| As-Of Snapshot Date | `MAX(DimDate[Date])` | Latest selected MonthEnd for snapshot cards. |
| Average Credit Score (Snapshot Context) | `AVERAGE(FactCustomerSnapshot[CreditScore])` | Base customer-grain measure used by trends and rolling calculations. |
| Customer Snapshot Count | `VAR d = [As-Of Snapshot Date] RETURN CALCULATE(DISTINCTCOUNT(FactCustomerSnapshot[UserID]), KEEPFILTERS(FactCustomerSnapshot[SnapshotDate] = d))` | Customer count at customer-month grain. |
| Average Credit Score | `VAR d = [As-Of Snapshot Date] RETURN CALCULATE([Average Credit Score (Snapshot Context)], KEEPFILTERS(FactCustomerSnapshot[SnapshotDate] = d))` | Unweighted as-of customer score; multiple accounts cannot alter it. |
| Previous Month Credit Score | `CALCULATE([Average Credit Score], DATEADD(DimDate[Date], -1, MONTH))` | Prior customer-month baseline. |
| Credit Score MoM Change | `[Average Credit Score] - [Previous Month Credit Score]` | Score-point movement. |
| Credit Score MoM % | `DIVIDE([Credit Score MoM Change], [Previous Month Credit Score])` | Relative score movement. |
| 3-Month Rolling Credit Score | `VAR d = MAX(DimDate[Date]) RETURN AVERAGEX(CALCULATETABLE(VALUES(DimDate[MonthEnd]), DATESINPERIOD(DimDate[Date], d, -3, MONTH)), CALCULATE([Average Credit Score (Snapshot Context)]))` | Smoothed customer-score trend that genuinely averages the three monthly observations, rather than reusing only the latest month. |
| Total Available Credit | `VAR d = [As-Of Snapshot Date] RETURN CALCULATE(SUM(FactAccountSnapshot[CreditLimit]), KEEPFILTERS(FactAccountSnapshot[SnapshotDate] = d))` | Latest selected account-snapshot limit total. |
| Total Credit Balance | `VAR d = [As-Of Snapshot Date] RETURN CALCULATE(SUM(FactAccountSnapshot[CreditBalance]), KEEPFILTERS(FactAccountSnapshot[SnapshotDate] = d))` | Latest selected account-snapshot balance total. |
| Portfolio Utilization | `DIVIDE([Total Credit Balance], [Total Available Credit])` | Weighted exposure, never an average of account ratios. |
| Median Account Utilization | `VAR d = [As-Of Snapshot Date] RETURN CALCULATE(MEDIAN(FactAccountSnapshot[AccountUtilizationRatio]), KEEPFILTERS(FactAccountSnapshot[SnapshotDate] = d))` | Typical individual-account utilization; intentionally distinct from portfolio utilization. |
| Customers Above 30% Portfolio Utilization | `VAR d = [As-Of Snapshot Date] RETURN CALCULATE(DISTINCTCOUNT(FactCustomerSnapshot[UserID]), KEEPFILTERS(FactCustomerSnapshot[SnapshotDate] = d), FactCustomerSnapshot[CustomerUtilizationRatio] > 0.30)` | Customer-level threshold count. |
| Accounts Above 75% Utilization | `VAR d = [As-Of Snapshot Date] RETURN CALCULATE(DISTINCTCOUNT(FactAccountSnapshot[AccountID]), KEEPFILTERS(FactAccountSnapshot[SnapshotDate] = d), FactAccountSnapshot[AccountUtilizationRatio] >= 0.75)` | Account exception count; duplicate for `0.50` and `0.90`. |
| Average DTI | `VAR d = [As-Of Snapshot Date] RETURN CALCULATE(AVERAGE(FactCustomerSnapshot[DTIRatio]), KEEPFILTERS(FactCustomerSnapshot[SnapshotDate] = d))` | Customer debt-burden proxy. |
| % Customers Above 43% DTI | `DIVIDE(CALCULATE([Customer Snapshot Count], FactCustomerSnapshot[DTIRatio] > 0.43), [Customer Snapshot Count])` | Customer-level DTI concentration. |
| Payment Obligations | `COUNTROWS(FactPayments)` | Payment-event denominator; follows `DueDate`, User, Account, and Risk filters. |
| On-Time Payment Rate | `DIVIDE(CALCULATE([Payment Obligations], FactPayments[PaymentStatus] = "On Time"), [Payment Obligations])` | Payment-event timeliness. |
| Late Payment Rate | `DIVIDE(CALCULATE([Payment Obligations], FactPayments[PaymentStatus] = "Late"), [Payment Obligations])` | Payment-event late-rate diagnostic. |
| Missed Payment Rate | `DIVIDE(CALCULATE([Payment Obligations], FactPayments[PaymentStatus] = "Missed"), [Payment Obligations])` | Payment-event missed-rate diagnostic. |
| Average Days Late | `AVERAGE(FactPayments[DaysLate])` | Event-level lateness severity. |
| Customers With Missed Payments | `CALCULATE(DISTINCTCOUNT(FactPayments[UserID]), FactPayments[MissedPaymentFlag] = 1)` | Affected customers, not payment rows. |
| High-Risk Customer Count | `VAR d = [As-Of Snapshot Date] RETURN CALCULATE(DISTINCTCOUNT(FactCustomerSnapshot[UserID]), KEEPFILTERS(FactCustomerSnapshot[SnapshotDate] = d), DimRiskCategory[RiskCategory] = "High Risk")` | Customer-level high-risk count. |
| High-Risk Customer Rate | `DIVIDE([High-Risk Customer Count], [Customer Snapshot Count])` | Customer-level risk concentration. |
| Data Completeness Rate | `DIVIDE(CALCULATE(SUM(AuditDataQuality[ArrivedDistinctExpectedKeys]), AuditDataQuality[Entity] = "Customer Snapshot", AuditDataQuality[IsCurrentRefresh] = TRUE()), CALCULATE(SUM(AuditDataQuality[ExpectedRows]), AuditDataQuality[Entity] = "Customer Snapshot", AuditDataQuality[IsCurrentRefresh] = TRUE()))` | Customer-snapshot coverage metric from the current-refresh audit summary. |
| Data Quality Pass Rate | `DIVIDE(CALCULATE(SUM(AuditDataQuality[AcceptedRows]), AuditDataQuality[IsCurrentRefresh] = TRUE()), CALCULATE(SUM(AuditDataQuality[AcceptedRows]) + SUM(AuditDataQuality[RejectedRows]), AuditDataQuality[IsCurrentRefresh] = TRUE()))` | Accepted submitted data from the current refresh; distinct from completeness. |

For payment-rate-by-risk visuals, `DimRiskCategory` filters the copied as-of risk key on `FactPayments`. This is valid only because the generator maps each payment's due month to the corresponding customer-month risk classification and tests the mapping.

## Questions, findings, and validation

The completed report can answer whether the synthetic portfolio's customer score, weighted utilization, debt burden, payment behaviour, and monitoring segments are changing; which customers/accounts merit follow-up; and which observed variables co-occur. It cannot establish causal effects, recommend lending outcomes, estimate default, or describe real people.

`docs/findings.md` remains empty until the deterministic data and queries exist. Each eventual finding must state its data version, exact metric or numerator/denominator, cautious interpretation, and limitation. No prose template may pre-claim a numerical result.

### Implementation sequence

1. Generate and unit-test the three fact tables, dimensions, and audit data with the fixed seed.
2. Run SQL reconciliation for customer aggregate balance/limit/utilization, risk-key propagation, expected customer-month coverage, and accepted/rejected records.
3. Build Power Query staging, validation, curated outputs, bands, and disconnected audit table.
4. Load the star schema, create single-direction relationships, and reconcile DAX measures with SQL spot checks.
5. Build the six pages and drill-through only after the measures reconcile.
6. Capture screenshots, document a successful Power BI Desktop refresh, and create findings from actual generated output.

### Acceptance checks

- Exactly one customer snapshot exists per active customer-month and one account snapshot per active account-month.
- Customer score, DTI, risk, and risk counts are never calculated from account rows.
- Every customer utilization ratio equals account balance sum / account limit sum; portfolio utilization equals the analogous filtered account aggregate.
- Ratio values remain decimal in CSV, SQL, Power Query, and DAX; only their display is percentage formatted.
- Payment events reconcile by status, days late, missed flag, and due-month customer risk key.
- Customer-month completeness and submitted-record quality pass rate reconcile to the disconnected audit table and remain distinct.
- Date, User, and Risk slices reconcile to SQL controls without bidirectional relationships or direct fact joins.
- Every page and screenshot labels the data synthetic and avoids approval, causality, or real-customer claims.
