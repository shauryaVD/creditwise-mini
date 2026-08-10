-- PostgreSQL-compatible schema for synthetic CreditPath process intelligence data.
CREATE SCHEMA IF NOT EXISTS process_intelligence;

CREATE TABLE IF NOT EXISTS process_intelligence.application_summary (
  application_id TEXT PRIMARY KEY,
  customer_id TEXT NOT NULL,
  application_created_at TIMESTAMP NOT NULL,
  province TEXT NOT NULL,
  acquisition_channel TEXT NOT NULL,
  recommendation_source TEXT NOT NULL,
  recommended_card TEXT NOT NULL,
  selected_card TEXT NOT NULL,
  spending_goal TEXT NOT NULL,
  risk_band TEXT NOT NULL,
  application_status TEXT NOT NULL,
  final_decision TEXT NOT NULL,
  missing_document_flag INTEGER NOT NULL,
  manual_review_flag INTEGER NOT NULL,
  rework_count INTEGER NOT NULL,
  customer_contact_count INTEGER NOT NULL,
  abandoned_flag INTEGER NOT NULL,
  sla_breach_flag INTEGER NOT NULL,
  defect_category TEXT NOT NULL,
  current_state_or_improved TEXT NOT NULL,
  total_cycle_time_hours NUMERIC(10,2) NOT NULL,
  total_wait_time_hours NUMERIC(10,2) NOT NULL,
  processing_time_hours NUMERIC(10,2) NOT NULL,
  first_pass_flag INTEGER NOT NULL,
  quality_audit_pass_flag INTEGER NOT NULL
);

CREATE TABLE IF NOT EXISTS process_intelligence.application_events (
  application_id TEXT NOT NULL REFERENCES process_intelligence.application_summary(application_id),
  event_id TEXT PRIMARY KEY,
  stage_name TEXT NOT NULL,
  stage_sequence INTEGER NOT NULL,
  event_start_at TIMESTAMP NOT NULL,
  event_end_at TIMESTAMP NOT NULL,
  processing_minutes NUMERIC(10,2) NOT NULL,
  wait_minutes NUMERIC(10,2) NOT NULL,
  assigned_team TEXT NOT NULL,
  routing_type TEXT NOT NULL,
  defect_detected INTEGER NOT NULL,
  rework_required INTEGER NOT NULL,
  event_outcome TEXT NOT NULL
);
