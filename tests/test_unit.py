from datetime import date, timedelta
import jwt, pytest
from planner import analytics, auth, dependencies, priority, scheduler, workload

TODAY = date(2027, 1, 4)
AVAIL = {d: 3 for d in range(7)}

def task(i, days=5, effort=2, status="Pending"):
    return {"id": i, "title": f"T{i}", "due": str(TODAY + timedelta(days)), "importance": 3,
            "effort": effort, "done_hours": 0, "status": status}

def test_priority_bounds():
    assert priority.score(0, 5, 20) == 100.0
    assert priority.score(100, 1, 0) == 6.0
    assert priority.score(1, 3, 2) > priority.score(20, 3, 2)

@pytest.mark.parametrize("imp,effort", [(0, 1), (6, 1), (3, -1)])
def test_priority_invalid(imp, effort):
    with pytest.raises(ValueError):
        priority.score(1, imp, effort)

def test_workload():
    w = workload.summary([task(1, 0, 4)], AVAIL, TODAY, TODAY)
    assert (w["load"], w["capacity"], w["overloaded"]) == (4, 3, True)
    assert not workload.summary([], AVAIL, TODAY, TODAY)["overloaded"]
    assert workload.summary([task(1, 0)], {}, TODAY, TODAY)["overloaded"]
    assert any("preparation" in m for m in workload.conflicts([task(1, 0, 9)], {}, AVAIL, TODAY))

def test_cycles_and_blockers():
    assert dependencies.creates_cycle({}, 1, 1)
    assert dependencies.creates_cycle({2: {1}, 3: {2}}, 1, 3)
    assert not dependencies.creates_cycle({2: {1}}, 3, 2)
    assert dependencies.blockers([task(1), task(2)], {2: {1}}, 2) == ["T1"]
    assert dependencies.blockers([task(1, status="Completed"), task(2)], {2: {1}}, 2) == []

def test_schedule_rules():
    tasks = [task(1, 9, 4), task(2, 3, 4), task(3, 0, 8)]
    plan, missed = scheduler.generate(tasks, {2: {1}}, AVAIL, TODAY)
    for day in {p["date"] for p in plan}:
        assert sum(p["hours"] for p in plan if p["date"] == day) <= 3
    for t in tasks:
        assert sum(p["hours"] for p in plan if p["task_id"] == t["id"]) <= t["effort"]
    order = [p["task_id"] for p in plan]
    assert max(i for i, x in enumerate(order) if x == 1) < order.index(2)
    assert [m["task"] for m in missed] == ["T3"]

def test_zero_capacity_reports_all():
    plan, missed = scheduler.generate([task(1)], {}, {}, TODAY)
    assert plan == [] and len(missed) == 1

def test_analytics():
    p = analytics.progress([task(1, -1), task(2, status="Completed")], TODAY)
    assert (p["overdue"], p["percent"], p["remaining_hours"]) == (1, 50.0, 2)
    assert analytics.progress([], TODAY)["percent"] == 0

def test_jwt_claims():
    token = auth.issue_token(7)
    c = jwt.decode(token, auth.SECRET, algorithms=["HS256"])
    assert c["sub"] == "7" and c["exp"] - c["iat"] == auth.TTL
    assert auth.verify(token) == 7

@pytest.mark.parametrize("bad", [None, "", "abc.def", auth.issue_token(1, now=1000),
    jwt.encode({"sub": "1", "iat": 1, "exp": 9999999999}, "x" * 40, algorithm="HS256")],
    ids=["missing", "empty", "malformed", "expired", "bad-signature"])
def test_bad_tokens(bad):
    with pytest.raises(auth.AuthError):
        auth.verify(bad)
