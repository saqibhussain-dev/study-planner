"""Start the whole application:  python main.py"""
import os
import subprocess
import sys

from planner import db
from seed import seed

if __name__ == "__main__":
    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    seed(db.connect())  # adds demo users only if they are missing
    print("Demo login: ali or sara, password Demo@123. Press Ctrl+C to stop.")
    try:
        subprocess.run([sys.executable, "-m", "streamlit", "run", "app.py"])
    except KeyboardInterrupt:
        pass
