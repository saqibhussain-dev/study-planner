from datetime import date, timedelta
from html import escape
import altair as alt
import streamlit as st
from planner import analytics, auth, db, priority, scheduler, service, workload

st.set_page_config(page_title="StudyFlow", layout="wide")

@st.cache_resource
def get_db():
    return db.connect()

con = get_db()

st.markdown("""<style>
.hero{background:#0F6E6A;color:#fff;padding:28px 32px;border-radius:18px;margin-bottom:18px}
.hero h1{color:#fff;margin:0;padding:0;font-size:2rem}.hero p{margin:6px 0 0}
[data-testid="stMetric"]{border:1px solid #0F6E6A55;border-radius:14px;padding:14px}
.row{display:flex;justify-content:space-between;gap:12px;border-left:7px solid;padding:10px 16px;
margin:7px 0;border-radius:8px;background:#88888818}
</style>""", unsafe_allow_html=True)

LOGOUT_AFTER_COMPLETE = 20  # seconds

def shorten_session():
    uid = auth.verify(st.session_state.token)
    st.session_state.token = auth.issue_token(uid, ttl=LOGOUT_AFTER_COMPLETE)

def hero(title, text):
    st.markdown(f'<div class="hero"><h1>{escape(title)}</h1><p>{escape(text)}</p></div>', unsafe_allow_html=True)

def row(color, left, right):
    st.markdown(f'<div class="row" style="border-color:{color}"><span>{escape(left)}</span>'
                f'<b>{escape(right)}</b></div>', unsafe_allow_html=True)

def attempt(fn, *args, **kw):
    try:
        fn(*args, **kw)
    except (ValueError, service.Forbidden, auth.AuthError) as e:
        st.error(str(e))
    else:
        st.rerun()

def login_page():
    hero("StudyFlow", "Know what to study first, and whether your week is realistic.")
    mode = st.radio("Account", ["Log in", "Register"], horizontal=True)
    with st.form("auth"):
        user = st.text_input("Username")
        pw = st.text_input("Password", type="password")
        if st.form_submit_button(mode):
            try:
                if mode == "Register":
                    auth.register(con, user, pw)
                st.session_state.token = auth.login(con, user, pw)
                st.rerun()
            except (ValueError, auth.AuthError) as e:
                st.error(str(e))

def dashboard(token):
    ts, today = service.tasks(con, token), date.today()
    avail, _ = service.settings(con, token)
    p = analytics.progress(ts, today)
    ranked = sorted(((priority.score((date.fromisoformat(t["due"]) - today).days, t["importance"], t["effort"]), t)
                     for t in ts if t["status"] != "Completed"), key=lambda x: -x[0])
    if ranked:
        top = ranked[0][1]
        hero(f"Start with: {top['title']}", f"Due {top['due']}, about {workload.remaining(top):g} hours left")
    else:
        hero("Nothing pending", "Add a task to see what to do first.")
    names = ["Completed", "Pending", "Overdue", "Hours left", "Done"]
    values = [p["completed"], p["pending"], p["overdue"], f"{p['remaining_hours']:g}", f"{p['percent']}%"]
    for col, name, val in zip(st.columns(5), names, values):
        col.metric(name, val)
    st.progress(p["percent"] / 100)

    if st.session_state.pop("party", False):
        st.balloons()
    if ranked:
        with st.expander("Quick update: I studied something", expanded=True):
            by_id = {t["id"]: t for _, t in ranked}
            tid = st.selectbox("Task", list(by_id), format_func=lambda i: by_id[i]["title"])
            hours = st.number_input("Hours studied", 0.0, 24.0, 1.0, 0.5)
            finished = st.checkbox("I finished this task", key=f"fin{tid}")
            if st.button("Save progress"):
                t = by_id[tid]
                try:
                    service.save_task(con, token, t["course_id"], t["title"], t["due"], t["importance"], t["effort"],
                                      "Completed" if finished else "In Progress", t["done_hours"] + hours,
                                      service.edges(con, token).get(tid, set()), tid)
                except ValueError as e:
                    st.error(str(e))
                else:
                    st.session_state.party = finished
                    if finished:
                        shorten_session()
                    st.rerun()

    focus, load, courses, alerts = st.tabs(["Priorities", "Workload", "Course progress", "Warnings"])
    with focus:
        for score, t in ranked[:10]:
            color = "#D64545" if score >= 65 else "#E09B2D" if score >= 45 else "#2E8B57"
            row(color, f"{t['title']}  (due {t['due']})", f"Priority {score}")
        if len(ranked) > 10:
            with st.expander(f"Show {len(ranked) - 10} more"):
                st.dataframe([{"Task": t["title"], "Due": t["due"], "Priority": sc} for sc, t in ranked[10:]],
                             hide_index=True)
    with load:
        start = st.date_input("From", today)
        days = 1 if st.radio("Period", ["Day", "Week"], index=1, horizontal=True) == "Day" else 7
        w = workload.summary(ts, avail, start, start + timedelta(days - 1))
        (st.warning if w["overloaded"] else st.success)(f"{w['load']:g}h due, {w['capacity']:g}h available")
        data = []
        for i in range(days):
            d = start + timedelta(i)
            one = workload.summary(ts, avail, d, d)
            data += [{"Day": d.isoformat(), "Type": "Due", "Hours": one["load"]},
                     {"Day": d.isoformat(), "Type": "Available", "Hours": one["capacity"]}]
        st.altair_chart(alt.Chart(alt.Data(values=data)).mark_bar().encode(
            x="Day:N", xOffset="Type:N", y="Hours:Q",
            color=alt.Color("Type:N", scale=alt.Scale(domain=["Available", "Due"], range=["#9BBFBD", "#0F6E6A"]))))
    with courses:
        for code in sorted({t["course"] for t in ts}):
            c = analytics.progress([t for t in ts if t["course"] == code], today)
            st.progress(c["percent"] / 100, text=f"{code}: {c['completed']} done, {c['pending']} pending")
    with alerts:
        found = workload.conflicts(ts, service.edges(con, token), avail, today)
        for msg in found:
            row("#D64545" if msg.startswith("Overdue") else "#E09B2D", msg, "")
        if not found:
            st.success("No problems found.")

def courses_page(token):
    cs = service.courses(con, token)
    hero("Courses", "Add, edit or remove your courses.")
    st.dataframe([{"Code": c["code"], "Name": c["name"]} for c in cs], hide_index=True)
    pick = st.selectbox("Add or edit", [None] + cs, format_func=lambda c: c["code"] if c else "New course")
    key = pick["id"] if pick else 0
    code = st.text_input("Code", pick["code"] if pick else "", key=f"code{key}")
    name = st.text_input("Name", pick["name"] if pick else "", key=f"name{key}")
    if st.button("Save course"):
        attempt(service.save_course, con, token, code, name, pick["id"] if pick else None)
    if pick and st.button("Delete course and its tasks"):
        attempt(service.delete, con, token, "courses", pick["id"])

def tasks_page(token):
    cs, ts, graph = service.courses(con, token), service.tasks(con, token), service.edges(con, token)
    hero("Tasks", "Deadlines, effort, importance and prerequisites.")
    if not cs:
        st.info("Add a course first.")
        return
    st.dataframe([{k: t[k] for k in ("course", "title", "due", "importance", "effort", "done_hours", "status")}
                  for t in ts], hide_index=True)
    label = {t["id"]: f"{t['course']}: {t['title']}" for t in ts}
    tid = st.selectbox("Add or edit", [None] + list(label), format_func=lambda i: label.get(i, "New task"))
    t = next((x for x in ts if x["id"] == tid), None)
    with st.form(f"task{tid}"):
        ids = [c["id"] for c in cs]
        course = st.selectbox("Course", ids, index=ids.index(t["course_id"]) if t else 0,
                              format_func=lambda i: next(c["code"] for c in cs if c["id"] == i))
        title = st.text_input("Title", t["title"] if t else "")
        due = st.date_input("Due date", date.fromisoformat(t["due"]) if t else date.today() + timedelta(7))
        imp = st.slider("Importance", 1, 5, t["importance"] if t else 3)
        effort = st.number_input("Estimated hours", 0.5, 500.0, float(t["effort"]) if t else 2.0, 0.5)
        done = st.number_input("Hours already done", 0.0, 500.0, float(t["done_hours"]) if t else 0.0, 0.5)
        status = st.selectbox("Status", service.STATUSES, index=service.STATUSES.index(t["status"]) if t else 0)
        pre = st.multiselect("Prerequisites", [i for i in label if i != tid],
                             default=list(graph.get(tid, [])), format_func=label.get)
        if st.form_submit_button("Save task"):
            def save():
                service.save_task(con, token, course, title, due, imp, effort, status, done, pre, tid)
                if status == "Completed" and (not t or t["status"] != "Completed"):
                    shorten_session()
            attempt(save)
    if t and st.button("Delete task"):
        attempt(service.delete, con, token, "tasks", tid)

def planner_page(token):
    avail, session = service.settings(con, token)
    hero("Study schedule", "Set your free hours and get a day by day plan.")
    with st.form("avail"):
        cols = st.columns(7)
        new = {i: cols[i].number_input(d, 0.0, 24.0, float(avail.get(i, 0)), 0.5)
               for i, d in enumerate(["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"])}
        sess = st.number_input("Session length (hours)", 0.25, 8.0, float(session), 0.25)
        if st.form_submit_button("Save availability"):
            attempt(service.save_settings, con, token, new, sess)
    plan, missed = scheduler.generate(service.tasks(con, token), service.edges(con, token), avail, date.today(), session)
    st.subheader("What if I study more?")
    extra = st.slider("Extra hours per day (preview only, nothing is saved)", 0.0, 4.0, 0.0, 0.5)
    more = {d: min(24.0, avail.get(d, 0) + extra) for d in range(7)}
    _, after = scheduler.generate(service.tasks(con, token), service.edges(con, token), more, date.today(), session)
    a, b = st.columns(2)
    a.metric("Tasks that do not fit now", len(missed))
    b.metric(f"With {extra:g} extra hours", len(after), len(after) - len(missed), delta_color="inverse")
    if plan:
        text = "Date,Task,Hours\n" + "".join(
            f'{r["date"]},"{r["task"].replace(chr(34), chr(39))}",{r["hours"]}\n' for r in plan)
        st.download_button("Download my schedule (CSV)", text, "schedule.csv", "text/csv")
    days = sorted({r["date"] for r in plan})
    for day in days[:7]:
        items = [r for r in plan if r["date"] == day]
        st.subheader(f"{date.fromisoformat(day):%A, %d %b}")
        for r in items:
            row("#0F6E6A", r["task"], f"{r['hours']:g} h")
    if len(days) > 7:
        with st.expander("Full plan"):
            st.dataframe([{k: r[k] for k in ("date", "task", "hours")} for r in plan], hide_index=True)
    if missed:
        st.subheader("Could not be scheduled")
        st.dataframe(missed, hide_index=True)

token = st.session_state.get("token")
try:
    if token:
        auth.verify(token)
except auth.AuthError as e:
    st.session_state.clear()
    st.warning(str(e))
    token = None

if not token:
    login_page()
else:
    @st.fragment(run_every=2)
    def watch():  # checks the token every 2 seconds, so logout needs no click
        try:
            auth.verify(st.session_state.get("token"))
        except auth.AuthError:
            st.rerun()
    watch()
    pages = {"Dashboard": dashboard, "Courses": courses_page, "Tasks": tasks_page, "Schedule": planner_page}
    st.sidebar.title("StudyFlow")
    choice = st.sidebar.radio("Go to", list(pages))
    if st.sidebar.button("Log out"):
        st.session_state.clear()
        st.rerun()
    pages[choice](token)