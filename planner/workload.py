from datetime import date, timedelta

def remaining(t):
    return 0.0 if t["status"] == "Completed" else max(0.0, t["effort"] - t["done_hours"])

def capacity(avail, start, end):
    """avail: {weekday 0=Mon: hours}; both dates inclusive."""
    return sum(avail.get((start + timedelta(i)).weekday(), 0) for i in range((end - start).days + 1))

def summary(tasks, avail, start, end):
    load = sum(remaining(t) for t in tasks if start <= date.fromisoformat(t["due"]) <= end)
    cap = capacity(avail, start, end)
    return {"load": load, "capacity": cap, "overloaded": load > cap}

def conflicts(tasks, edges, avail, today):
    out, by_id = [], {t["id"]: t for t in tasks}
    open_ = sorted((t for t in tasks if t["status"] != "Completed"), key=lambda t: t["due"])
    due = lambda t: date.fromisoformat(t["due"])
    for t in open_:
        if due(t) < today:
            out.append(f"Overdue: {t['title']}")
        elif remaining(t) > capacity(avail, today, due(t)):
            out.append(f"Not enough preparation time: {t['title']}")
        for p in edges.get(t["id"], ()):
            pre = by_id[p]
            if pre["status"] != "Completed" and (pre["due"] > t["due"] or
                    remaining(pre) + remaining(t) > capacity(avail, today, due(t))):
                out.append(f"Dependency risk: '{pre['title']}' may not finish before '{t['title']}' is due")
    for d in sorted({due(t) for t in open_ if due(t) >= today}):
        hours = sum(remaining(t) for t in open_ if due(t) == d)
        if hours > avail.get(d.weekday(), 0):
            out.append(f"Overloaded day {d}: {hours:g}h due, {avail.get(d.weekday(), 0):g}h available")
        near = [t for t in open_ if d <= due(t) <= d + timedelta(2)]
        if len(near) >= 3:
            out.append(f"{len(near)} tasks due close together from {d}")
        total = sum(remaining(t) for t in open_ if today <= due(t) <= d)
        if total > capacity(avail, today, d):
            out.append(f"Workload exceeds capacity up to {d}: {total:g}h needed")
    return out
