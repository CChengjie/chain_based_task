# RPT-01 Playwright plan

**RPT01-UI-01:** Authorized report user opens the report catalogue/builder named in 12.2.1, selects a required report, date range/filters, grouping and multi-column sort, saves, reruns, and exports CSV. Assert visible values/zero-result state, saved definition ownership, and downloaded CSV bytes. **RPT01-UI-02:** authorized manager exports verified/opt-out contact cases and observes only qualifying rows.

**APIRequestContext:** use only the documented `GET /api/v1/export/{entity}` contract in 11.7; test page_size/token/filter/scope/errors/rate limit. Do not invent a report-renderer route or treat a generated file alone as proof of correct rows. Negative scope tests use another department/district actor.
