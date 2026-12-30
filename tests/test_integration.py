from datetime import date, timedelta
import pytest
from planner import auth, priority, scheduler, service
from seed import seed

DUE = date.today() + timedelta(5)

def test_register_login_rules(con, user):
    user("alice")
    stored = con.execute("SELECT password_hash FROM users").fetchone()[0]
    assert stored != "Secret123" and stored.startswith("$2")
    for args in [("ALICE", "Secret123"), ("bob", "short")]:
        with pytest.raises(ValueError):
            auth.register(con, *args)
    with pytest.raises(auth.AuthError):
        auth.login(con, "alice", "wrongpass")

def test_ownership(con, user):
    a, course = user("alice")
    b, b_course = user("bobby")
    tid = service.save_task(con, a, course, "Mine", DUE, 3, 2)
    assert service.get_task(con, a, tid)["title"] == "Mine"
    assert service.tasks(con, b) == []
    for attack in [lambda: service.get_task(con, b, tid),
                   lambda: service.delete(con, b, "tasks", tid),
                   lambda: service.save_task(con, b, b_course, "x", DUE, 3, 2, task_id=tid),
                   lambda: service.save_task(con, b, course, "x", DUE, 3, 2),
                   lambda: service.save_task(con, b, b_course, "x", DUE, 3, 2, prereqs=[tid])]:
        with pytest.raises(service.Forbidden):
            attack()

@pytest.mark.parametrize("token", [None, auth.issue_token(1, now=1000), auth.issue_token(1) + "x"],
                         ids=["none", "expired", "tampered"])
def test_protected_calls_denied(con, token):
    with pytest.raises(auth.AuthError):
        service.tasks(con, token)

def test_dependencies_priority_schedule(con, user):
    t, c = user("alice")
    first = service.save_task(con, t, c, "First", DUE, 4, 2)
    second = service.save_task(con, t, c, "Second", DUE, 4, 2, prereqs=[first])
    with pytest.raises(ValueError):
        service.save_task(con, t, c, "Second", DUE, 4, 2, "Completed", prereqs=[first], task_id=second)
    with pytest.raises(ValueError):
        service.save_task(con, t, c, "First", DUE, 4, 2, prereqs=[second], task_id=first)
    saved = service.get_task(con, t, first)
    assert (saved["effort"], saved["importance"]) == (2, 4)
    assert priority.score(5, saved["importance"], saved["effort"]) == 67.7
    avail, session = service.settings(con, t)
    plan, missed = scheduler.generate(service.tasks(con, t), service.edges(con, t), avail, date.today(), session)
    assert not missed and sum(p["hours"] for p in plan) == 4
    service.save_task(con, t, c, "First", DUE, 4, 2, "Completed", task_id=first)
    service.save_task(con, t, c, "Second", DUE, 4, 2, "Completed", prereqs=[first], task_id=second)

def test_seed_data(con):
    seed(con)
    assert con.execute("SELECT COUNT(*) FROM users").fetchone()[0] == 2
    counts = [r[0] for r in con.execute("SELECT COUNT(*) FROM tasks GROUP BY course_id")]
    assert len(counts) == 13 and all(8 <= n <= 12 for n in counts)

def test_app_starts(tmp_path, monkeypatch):
    from pathlib import Path
    from streamlit.testing.v1 import AppTest
    app = Path(__file__).parents[1] / "app.py"
    monkeypatch.chdir(tmp_path)
    at = AppTest.from_file(str(app), default_timeout=30).run()
    at.text_input[0].input("tester")
    at.radio[0].set_value("Register").run()
    at.text_input[0].input("tester")
    at.text_input[1].input("Secret123")
    at.button[0].click().run()
    for page in ["Dashboard", "Courses", "Tasks", "Schedule"]:
        at.sidebar.radio[0].set_value(page).run()
        assert not at.exception
