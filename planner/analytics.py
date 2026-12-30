from datetime import date
from .workload import remaining

def progress(tasks, today):
    done = sum(t["status"] == "Completed" for t in tasks)
    return {"completed": done, "pending": len(tasks) - done,
            "overdue": sum(t["status"] != "Completed" and date.fromisoformat(t["due"]) < today for t in tasks),
            "remaining_hours": sum(map(remaining, tasks)),
            "percent": round(100 * done / len(tasks), 1) if tasks else 0.0}
