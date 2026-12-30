# Live change practice (apni practice ke liye; submit karna zaroori nahi)
Har change ke baad `pytest -q` chalayein.

| Sir kahein | Kahan badlein | Kya karein |
|---|---|---|
| Priority weights badlo | planner/priority.py | 0.5, 0.3, 0.2 (jor 1 rahe); tests ke expected scores bhi badlein |
| Token 30 minute ka ho | planner/auth.py | TTL = 1800 |
| Password kam az kam 10 | planner/auth.py | 8 ko 10 karein, message bhi; tests aur demo password bhi dekhein |
| Naya status "On Hold" | planner/service.py | STATUSES mein add karein |
| Cluster 4 tasks par ho | planner/workload.py | `len(near) >= 3` ko 4 |
| Default hours 4 hon | planner/auth.py | register mein 3 ko 4 (sirf naye users) |
| Dashboard par naya metric | planner/analytics.py, app.py | dict mein key add karein, st.columns(5) ko 6 |

Flow: app.py (screen) -> service.py (token aur ownership check) -> database. Rules alag files mein hain.
