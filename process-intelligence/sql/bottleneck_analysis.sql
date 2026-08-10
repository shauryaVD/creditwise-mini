-- Process-stage bottleneck analysis using average and total queue time.
SELECT
  a.current_state_or_improved,
  e.stage_name,
  COUNT(*) AS event_count,
  ROUND(AVG(e.processing_minutes), 2) AS avg_processing_minutes,
  ROUND(AVG(e.wait_minutes), 2) AS avg_wait_minutes,
  ROUND(SUM(e.wait_minutes) / 60.0, 2) AS total_wait_hours,
  SUM(e.rework_required) AS rework_events,
  SUM(e.defect_detected) AS defect_events
FROM process_intelligence.application_events e
JOIN process_intelligence.application_summary a
  ON a.application_id = e.application_id
GROUP BY 1, 2
ORDER BY 1, total_wait_hours DESC;
