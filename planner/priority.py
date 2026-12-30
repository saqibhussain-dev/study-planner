"""score = 100 * (0.5*U + 0.3*I + 0.2*E), each factor scaled to 0..1.
U = 1 if due today/overdue, else max(0, 1 - days_left/30). I = importance/5. E = min(effort,20)/20."""

def score(days_left, importance, effort):
    if importance not in range(1, 6):
        raise ValueError("Importance must be 1-5.")
    if effort < 0:
        raise ValueError("Effort cannot be negative.")
    u = 1.0 if days_left <= 0 else max(0.0, 1 - days_left / 30)
    return round(100 * (0.5 * u + 0.3 * importance / 5 + 0.2 * min(effort, 20) / 20), 1)