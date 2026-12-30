# Software Design Specification
## Architecture (layered)
```mermaid
flowchart TD
UI[app.py Streamlit] --> S[service.py authorization and tasks] --> DB[(SQLite, db.py)]
UI --> A[auth.py] --> DB
UI --> B[priority, workload, scheduler, analytics]
S --> D[dependencies.py]
```
Data access is SQL inside service.py and auth.py, with owner filtering. Business rules are pure functions, testable without a database.

## Use cases
```mermaid
flowchart LR
S((Student)) --> R[Register / Login]
S --> T[Manage courses and tasks]
S --> W[View priority, workload, conflicts]
S --> G[Generate schedule]
S --> O[Logout]
```
## Class / module diagram
```mermaid
classDiagram
class User {id; username; password_hash; role; session_hours}
class Course {id; code; name}
class Task {id; title; due; importance; effort; done_hours; status}
User "1" --> "*" Course
Course "1" --> "*" Task
Task "*" --> "*" Task : depends on
```
## ER model
```mermaid
erDiagram
users ||--o{ courses : owns
users ||--o{ tasks : owns
users ||--o{ availability : sets
courses ||--o{ tasks : contains
tasks ||--o{ deps : has
```
## Authentication and authorization sequence
```mermaid
sequenceDiagram
Student->>UI: username, password
UI->>Auth: login
Auth->>DB: fetch hash
Auth-->>UI: signed JWT (60 min)
UI->>Service: request with JWT
Service->>Auth: verify signature and expiry
Service->>DB: query where user_id = sub
Service-->>UI: own data or Forbidden
```
## Algorithms
- Priority: 100 x (0.5U + 0.3 I/5 + 0.2 min(E,20)/20); U = max(0, 1 - days/30), 1 if due or overdue. Urgency weighs most. Larger tasks rank slightly higher because they must start earlier.
- Cycle check: depth-first search from the new prerequisite; reaching the task means a cycle.
- Schedule: greedy, 60-day horizon, ordered by effective deadline then priority; prerequisites first; chunks limited by session length, remaining effort and capacity. Overdue tasks may still be planned. It is a heuristic and may not be optimal.
- Workload: remaining effort of tasks due in the period against summed weekday availability.

## Design decisions
SQLite needs no server. Streamlit calls services directly, so no separate API. The token is kept only in session state, so a browser refresh requires a new login.
