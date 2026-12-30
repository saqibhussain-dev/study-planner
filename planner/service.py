"""Authorization layer: every call validates the JWT and filters by the token's user id."""
from datetime import date
from . import auth, dependencies

STATUSES = ["Pending", "In Progress", "Completed"]

class Forbidden(Exception):
    pass

def _own(con, uid, table, rid):
    row = con.execute(f"SELECT * FROM {table} WHERE id=? AND user_id=?", (rid, uid)).fetchone()
    if not row:
        raise Forbidden("Record not found or access denied.")
    return row

def courses(con, token):
    uid = auth.verify(token)
    return [dict(r) for r in con.execute("SELECT * FROM courses WHERE user_id=? ORDER BY code", (uid,))]

def save_course(con, token, code, name, course_id=None):
    uid = auth.verify(token)
    code, name = code.strip().upper(), name.strip()
    if not code or not name:
        raise ValueError("Course code and name are required.")
    if course_id:
        _own(con, uid, "courses", course_id)
    if con.execute("SELECT 1 FROM courses WHERE user_id=? AND code=? AND id IS NOT ?", (uid, code, course_id)).fetchone():
        raise ValueError("Course code already exists.")
    with con:
        if course_id:
            con.execute("UPDATE courses SET code=?, name=? WHERE id=?", (code, name, course_id))
            return course_id
        return con.execute("INSERT INTO courses(user_id,code,name) VALUES(?,?,?)", (uid, code, name)).lastrowid

def delete(con, token, table, rid):
    if table not in ("courses", "tasks"):
        raise ValueError("Unknown record type.")
    _own(con, auth.verify(token), table, rid)
    with con:
        con.execute(f"DELETE FROM {table} WHERE id=?", (rid,))

def tasks(con, token):
    uid = auth.verify(token)
    return [dict(r) for r in con.execute("SELECT t.*, c.code AS course FROM tasks t JOIN courses c ON c.id=t.course_id "
                                         "WHERE t.user_id=? ORDER BY due", (uid,))]

def get_task(con, token, task_id):
    return dict(_own(con, auth.verify(token), "tasks", task_id))

def edges(con, token):
    uid = auth.verify(token)
    out = {}
    for r in con.execute("SELECT d.* FROM deps d JOIN tasks t ON t.id=d.task_id WHERE t.user_id=?", (uid,)):
        out.setdefault(r["task_id"], set()).add(r["prereq_id"])
    return out

def save_task(con, token, course_id, title, due, importance, effort, status="Pending",
              done_hours=0, prereqs=(), task_id=None):
    uid = auth.verify(token)
    _own(con, uid, "courses", course_id)
    if task_id:
        _own(con, uid, "tasks", task_id)
    title, due, prereqs = title.strip(), str(due), set(prereqs)
    date.fromisoformat(due)
    if not title or importance not in range(1, 6) or not 0 < effort <= 500 or done_hours < 0 or status not in STATUSES:
        raise ValueError("Check title, importance (1-5), effort (0-500h), hours done and status.")
    graph, all_tasks = edges(con, token), tasks(con, token)
    for p in prereqs:
        _own(con, uid, "tasks", p)
        if task_id and dependencies.creates_cycle(graph, task_id, p):
            raise ValueError("Self or circular dependency is not allowed.")
    graph[task_id] = prereqs
    if status == "Completed" and dependencies.blockers(all_tasks, graph, task_id):
        raise ValueError("Complete the prerequisites first.")
    if status != "Completed" and any(task_id in graph.get(t["id"], ()) and t["status"] == "Completed" for t in all_tasks):
        raise ValueError("A completed task depends on this one. Reopen that task first.")
    values = (course_id, title, due, importance, effort, done_hours, status)
    with con:
        if task_id:
            con.execute("UPDATE tasks SET course_id=?,title=?,due=?,importance=?,effort=?,done_hours=?,status=? WHERE id=?",
                        values + (task_id,))
            con.execute("DELETE FROM deps WHERE task_id=?", (task_id,))
        else:
            task_id = con.execute("INSERT INTO tasks(course_id,title,due,importance,effort,done_hours,status,user_id) "
                                  "VALUES(?,?,?,?,?,?,?,?)", values + (uid,)).lastrowid
        con.executemany("INSERT INTO deps VALUES(?,?)", [(task_id, p) for p in prereqs])
    return task_id

def settings(con, token):
    uid = auth.verify(token)
    avail = {r["weekday"]: r["hours"] for r in con.execute("SELECT * FROM availability WHERE user_id=?", (uid,))}
    return avail, con.execute("SELECT session_hours FROM users WHERE id=?", (uid,)).fetchone()[0]

def save_settings(con, token, avail, session):
    uid = auth.verify(token)
    if not 0.25 <= session <= 8 or any(not 0 <= h <= 24 for h in avail.values()):
        raise ValueError("Hours must be 0-24 and session 0.25-8.")
    with con:
        con.executemany("REPLACE INTO availability VALUES(?,?,?)", [(uid, d, h) for d, h in avail.items()])
        con.execute("UPDATE users SET session_hours=? WHERE id=?", (session, uid))
