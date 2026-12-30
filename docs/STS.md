# Software Test Specification
Strategy: pytest unit tests on pure rules; integration tests through services on a temporary database (`tmp_path`), never `planner.db`. Test data: fixed dates, throwaway users, seed generator.

| Test (tests/) | Requirement | Expected result |
|---|---|---|
| test_priority_bounds, test_priority_invalid | FR-02, NFR-04 | Correct scores; invalid input rejected |
| test_workload | FR-03, FR-04 | Totals, overload, empty, zero hours, low preparation time |
| test_cycles_and_blockers | FR-06 | Self/circular detected; blockers listed |
| test_schedule_rules, test_zero_capacity_reports_all | FR-05 | Capacity and order respected; unplaced reported |
| test_analytics | FR-07 | Correct counts and percentage |
| test_jwt_claims, test_bad_tokens | FR-09, FR-11 | Claims correct; missing, malformed, expired, bad signature rejected |
| test_register_login_rules | FR-08 | Hashing, duplicates, wrong password |
| test_ownership | FR-01, NFR-08 | Other user cannot read, change, delete or link |
| test_protected_calls_denied | FR-09 | Access denied |
| test_dependencies_priority_schedule | FR-01, 02, 05, 06 | Persisted values and completion rules |
| test_seed_data | Demo data | 2 users, 6 to 7 courses, 8 to 12 tasks each |
| test_app_starts | FR-10 | Register and open every page without error |

Manual checks: Log out returns to login (FR-11); follow README on a clean PC (NFR-06).

Execution results: see `test_results.txt` (local run). Add your GitHub Actions screenshot here: [CI success] and [deliberate failure].
