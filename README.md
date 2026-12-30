# StudyFlow: Academic Workload Planner
Python 3.10+. In the VS Code terminal (folder `study-planner`):

    python -m venv .venv
    .venv\Scripts\activate          # Mac/Linux: source .venv/bin/activate
    pip install -r requirements.txt
    python main.py

Demo (local only): `ali` or `sara`, password `Demo@123`. Tests: `pytest -v`.
If PowerShell blocks activate: `Set-ExecutionPolicy -Scope Process RemoteSigned`.
Optional: set `JWT_SECRET` (32+ characters); otherwise a random one is made at each server start.
Reset demo data: stop the app, delete `planner.db`, run `python seed.py`.
