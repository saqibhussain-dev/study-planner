import pytest
from planner import auth, db, service

@pytest.fixture
def con(tmp_path):
    return db.connect(tmp_path / "test.db")  # isolated; never touches planner.db

@pytest.fixture
def user(con):
    def make(name):
        auth.register(con, name, "Secret123")
        token = auth.login(con, name, "Secret123")
        return token, service.save_course(con, token, "CS1", "Course")
    return make
