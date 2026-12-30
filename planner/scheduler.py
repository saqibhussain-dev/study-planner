"""Greedy heuristic: each day pick ready tasks by (effective deadline, -priority).
A prerequisite inherits the earliest deadline of the tasks that depend on it.
Never exceeds daily capacity or remaining effort; unplaced hours are reported."""
from datetime import date, timedelta
from .priority import score
from .workload import remaining

def generate(tasks, edges, avail, today, session=1.5, horizon=60):
    if session <= 0:
        raise ValueError("Session length must be positive.")
    due = {t["id"]: date.fromisoformat(t["due"]) for t in tasks}
    left = {t["id"]: remaining(t) for t in tasks}
    eff = dict(due)
    for _ in tasks:  # propagate deadlines down dependency chains
        for t, pres in edges.items():
            for p in pres:
                eff[p] = min(eff[p], max(eff[t], today))
    done = {t["id"] for t in tasks if t["status"] == "Completed"}
    order = sorted(tasks, key=lambda t: (eff[t["id"]],
                   -score((due[t["id"]] - today).days, t["importance"], t["effort"]), t["id"]))
    plan = []
    for i in range(horizon):
        day = today + timedelta(i)
        cap = avail.get(day.weekday(), 0)
        while cap > 1e-9:
            # overdue tasks may be planned any day; others never after their deadline
            ready = next((t for t in order if t["id"] not in done and left[t["id"]] > 1e-9
                          and edges.get(t["id"], set()) <= done
                          and (day <= due[t["id"]] or due[t["id"]] < today)), None)
            if not ready:
                break
            tid = ready["id"]
            hours = min(session, left[tid], cap)
            plan.append({"date": day.isoformat(), "task_id": tid, "task": ready["title"], "hours": round(hours, 2)})
            left[tid] -= hours
            cap -= hours
            if left[tid] <= 1e-9:
                done.add(tid)
    unscheduled = []
    for t in tasks:
        tid = t["id"]
        if tid not in done:
            why = "waiting on a prerequisite" if not edges.get(tid, set()) <= done else "not enough capacity before deadline"
            unscheduled.append({"task": t["title"], "hours": round(left[tid], 2), "reason": why})
    return plan, unscheduled
