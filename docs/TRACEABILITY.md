# Requirements traceability
| Requirement | Design element | Module | Test |
|---|---|---|---|
| FR-01 | ER model, CRUD | service.py, app.py | test_ownership, test_dependencies_priority_schedule |
| FR-02 | Priority formula | priority.py | test_priority_bounds |
| FR-03 | Workload algorithm | workload.py | test_workload |
| FR-04 | Conflict rules | workload.py | test_workload |
| FR-05 | Greedy schedule | scheduler.py | test_schedule_rules |
| FR-06 | Cycle check, status rules | dependencies.py, service.py | test_cycles_and_blockers |
| FR-07 | Analytics | analytics.py | test_analytics |
| FR-08 | Password hashing | auth.py | test_register_login_rules |
| FR-09 | JWT sequence | auth.py | test_jwt_claims, test_bad_tokens |
| FR-10 | Presentation layer | app.py | test_app_starts |
| FR-11 | Session handling | app.py, auth.py | test_bad_tokens (expiry); logout checked manually |
| NFR-01 | Simple pages | app.py | Manual check |
| NFR-02, 03 | Layered modules | planner/ | Code review |
| NFR-04 | Validation | priority.py, service.py, auth.py | test_priority_invalid |
| NFR-05 | DB constraints, status rules | db.py, service.py | test_dependencies_priority_schedule |
| NFR-06 | Setup steps | README.md, main.py | Manual check |
| NFR-07 | This table | docs/ | Review |
| NFR-08 | Owner filtering | service.py | test_ownership |
