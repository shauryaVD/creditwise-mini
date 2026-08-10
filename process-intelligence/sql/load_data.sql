-- Example local load commands. Update file paths for your machine.
\copy process_intelligence.application_summary FROM 'process-intelligence/data/tableau/application_summary.csv' WITH (FORMAT csv, HEADER true);
\copy process_intelligence.application_events FROM 'process-intelligence/data/tableau/application_events.csv' WITH (FORMAT csv, HEADER true);
