def creates_cycle(edges, task, prereq):
    """edges: {task_id: set(prereq_ids)}. True if task -> prereq would close a loop."""
    stack, seen = [prereq], set()
    while stack:
        node = stack.pop()
        if node == task:
            return True
        if node not in seen:
            seen.add(node)
            stack.extend(edges.get(node, ()))
    return False

def blockers(tasks, edges, task_id):
    by_id = {t["id"]: t for t in tasks}
    return [by_id[p]["title"] for p in edges.get(task_id, ()) if by_id[p]["status"] != "Completed"]
