import random
from datetime import date, timedelta
from planner import auth, db, service

COURSES = {"ali": ["CSC3109 Software Engineering", "CSC2201 Data Structures", "CSC3102 Databases",
                   "CSC3205 Operating Systems", "MTH2101 Linear Algebra", "ENG2102 Technical Writing"],
           "sara": ["CSC3301 Computer Networks", "CSC3402 Artificial Intelligence", "CSC2105 OOP",
                    "STA2101 Statistics", "MGT1101 Management", "PHY1102 Physics", "CSC3110 Web Engineering"]}
KINDS = ["Assignment 1", "Quiz 1", "Assignment 2", "Quiz 2", "Lab report", "Presentation", "Mid exam prep",
         "Project proposal", "Project build", "Final exam prep", "Reading", "Viva prep"]

def seed(con, today=None):
    today, rnd = today or date.today(), random.Random(7)
    for user, names in COURSES.items():
        if con.execute("SELECT 1 FROM users WHERE username=?", (user,)).fetchone():
            continue
        auth.register(con, user, "Demo@123")
        token = auth.login(con, user, "Demo@123")
        for entry in names:
            code, name = entry.split(" ", 1)
            cid = service.save_course(con, token, code, name)
            made = {}
            for kind in rnd.sample(KINDS, rnd.randint(8, 12)):
                pre = [made["Project proposal"]] if kind == "Project build" and "Project proposal" in made else []
                due = today + timedelta(rnd.randint(-3, 75))
                status = "Completed" if not pre and rnd.random() < 0.2 else "Pending"
                made[kind] = service.save_task(con, token, cid, f"{code} {kind}", due, rnd.randint(1, 5),
                                               rnd.choice([0.5, 1, 1.5, 2, 3]), status, 0, pre)

if __name__ == "__main__":
    seed(db.connect())
    print("Demo data ready: ali / Demo@123, sara / Demo@123")
