# Software Requirements Specification: StudyFlow
Course CSC3109, SZABIST Larkana. Instructor: Abdul Muqtadar. Team: [Name, ID] x 3

## 1. Scope
Local multi-user application that helps a student plan, prioritize, schedule and monitor academic work.
Out of scope: deployment, CD, third-party APIs, AI/ML, mobile app, commercial polish.

## 2. Stakeholders and roles
Student (only application role; owns their data), instructor (evaluator), development team. No administrator role.

## 3. Assumptions and constraints
Single computer, SQLite, Python/Streamlit; availability repeats weekly; dates are local; effort is in hours.

## 4. Functional requirements and acceptance criteria
| ID | Requirement | Accepted when |
|---|---|---|
| FR-01 | Course and task CRUD | Records can be added, listed, edited, deleted |
| FR-02 | Priority from U, I, E | Open tasks listed by score |
| FR-03 | Day/week workload | Load, capacity and overload shown |
| FR-04 | Conflict detection | Overdue, overload, clusters, low time, dependency risk reported |
| FR-05 | Schedule | Capacity never exceeded; unplaced tasks listed |
| FR-06 | Dependencies | Self/circular rejected; early completion blocked |
| FR-07 | Analytics | Values computed from stored tasks |
| FR-08 | Register/login | Unique username, bcrypt hash |
| FR-09 | JWT | HS256; sub, role, iat, exp; bad tokens rejected |
| FR-10 | Streamlit views | Login, Dashboard, Courses, Tasks, Schedule |
| FR-11 | Logout/expiry | State cleared on logout; 60 minute expiry then login again |

## 5. Non-functional requirements
NFR-01 usability (plain labels); 02 maintainability (layers); 03 modularity (one module per rule set); 04 reliability (validation); 05 integrity (constraints, status rules); 06 portability (README); 07 traceability (STS); 08 privacy (owner filtering).

## 6. Security and data isolation
Every service call validates the JWT and limits access to the token's user. Passwords are never stored in plain text.

## 7. User stories
As a student I want to register and log in; record courses and tasks; see what to do first; know when I am overloaded; get a schedule; and track progress, so that I meet deadlines without others seeing my data.
