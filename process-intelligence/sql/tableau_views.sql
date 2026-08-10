-- Tableau-friendly views.
CREATE OR REPLACE VIEW process_intelligence.v_application_summary AS
SELECT * FROM process_intelligence.application_summary;

CREATE OR REPLACE VIEW process_intelligence.v_application_events AS
SELECT
  e.*,
  a.current_state_or_improved,
  a.province,
  a.acquisition_channel,
  a.risk_band,
  a.selected_card
FROM process_intelligence.application_events e
JOIN process_intelligence.application_summary a
  ON a.application_id = e.application_id;

CREATE OR REPLACE VIEW process_intelligence.v_queue_monitoring AS
SELECT
  current_state_or_improved,
  stage_name,
  COUNT(*) AS event_count,
  ROUND(AVG(wait_minutes) / 60.0, 2) AS avg_wait_hours,
  ROUND(PERCENTILE_CONT(0.9) WITHIN GROUP (ORDER BY wait_minutes) / 60.0, 2) AS p90_wait_hours
FROM process_intelligence.v_application_events
GROUP BY 1, 2;
