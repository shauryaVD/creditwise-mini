-- Duplicate-safe quality queries are intentionally stored in this file for analyst review.
SELECT
  current_state_or_improved,
  defect_category,
  COUNT(*) AS defect_count,
  ROUND(100.0 * COUNT(*) / SUM(COUNT(*)) OVER (PARTITION BY current_state_or_improved), 2) AS defect_pct
FROM process_intelligence.application_summary
WHERE defect_category <> 'None'
GROUP BY 1, 2
ORDER BY 1, defect_count DESC;
