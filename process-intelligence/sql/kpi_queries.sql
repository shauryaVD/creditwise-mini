-- Monthly KPI reporting for synthetic application operations.
SELECT
  date_trunc('month', application_created_at)::date AS month_start,
  current_state_or_improved,
  COUNT(*) AS applications,
  ROUND(AVG(total_cycle_time_hours), 2) AS avg_cycle_time_hours,
  PERCENTILE_CONT(0.5) WITHIN GROUP (ORDER BY total_cycle_time_hours) AS median_cycle_time_hours,
  ROUND(100.0 * AVG(first_pass_flag), 2) AS first_pass_yield_pct,
  ROUND(100.0 * (1 - AVG(sla_breach_flag)), 2) AS sla_compliance_pct,
  ROUND(100.0 * AVG(manual_review_flag), 2) AS manual_review_rate_pct,
  ROUND(100.0 * AVG(abandoned_flag), 2) AS abandonment_rate_pct,
  ROUND(100.0 * AVG(quality_audit_pass_flag), 2) AS quality_audit_pass_pct
FROM process_intelligence.application_summary
GROUP BY 1, 2
ORDER BY 1, 2;
