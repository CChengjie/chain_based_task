CREATE TABLE IF NOT EXISTS schema_migrations (version TEXT PRIMARY KEY, applied_at TIMESTAMPTZ NOT NULL DEFAULT now());
CREATE TABLE IF NOT EXISTS runtime_sentinel (id INTEGER PRIMARY KEY CHECK (id=1), value TEXT NOT NULL, updated_at TIMESTAMPTZ NOT NULL DEFAULT now());
INSERT INTO schema_migrations(version) VALUES ('001_init') ON CONFLICT DO NOTHING;
CREATE TABLE IF NOT EXISTS help_content (help_key TEXT PRIMARY KEY, context_key TEXT NOT NULL, content TEXT NOT NULL, version INTEGER NOT NULL DEFAULT 1, updated_at TIMESTAMPTZ NOT NULL DEFAULT now());
INSERT INTO help_content(help_key, context_key, content) VALUES
 ('public_request_submission','public.request.submit','Describe the issue, choose its type, and provide the location where City service is needed.'),
 ('anonymous_status_lookup','public.request.lookup','Enter the request number and the email used when the request was submitted.'),
 ('staff_triage','staff.request.triage','Confirm the service type, owning department, location, priority, and possible duplicate group.'),
 ('reassignment','staff.request.reassign','Choose an authorised primary assignee and explain why responsibility is changing.'),
 ('bulk_update','staff.request.bulk-update','Review the selected requests and confirm that the same change should apply to every eligible record.'),
 ('workflow_authoring','admin.workflow.author','Choose a trigger, add conditions and actions, test the workflow, then activate it.'),
 ('report_creation','staff.report.create','Choose a report, apply filters, grouping, and sorting, then save or export the result.'),
 ('branding_publication','admin.branding.publish','Preview mobile, tablet, and desktop views before publishing the new brand version.')
 ON CONFLICT (help_key) DO NOTHING;
