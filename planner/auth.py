import os, secrets, time
import bcrypt, jwt

SECRET = os.environ.get("JWT_SECRET") or secrets.token_hex(32)
TTL = 1000

class AuthError(Exception):
    pass

def register(con, username, password):
    username = username.strip()
    if not (3 <= len(username) <= 30) or not username.isalnum():
        raise ValueError("Username: 3-30 letters or digits.")
    if not (8 <= len(password.encode()) <= 72):
        raise ValueError("Password: 8-72 characters.")
    if con.execute("SELECT 1 FROM users WHERE username=?", (username,)).fetchone():
        raise ValueError("Username already exists.")
    hashed = bcrypt.hashpw(password.encode(), bcrypt.gensalt()).decode()
    with con:
        uid = con.execute("INSERT INTO users(username,password_hash) VALUES(?,?)", (username, hashed)).lastrowid
        con.executemany("INSERT INTO availability VALUES(?,?,?)", [(uid, d, 3) for d in range(7)])
    return uid

def issue_token(uid, role="student", now=None, ttl=TTL):
    now = int(now or time.time())
    return jwt.encode({"sub": str(uid), "role": role, "iat": now, "exp": now + ttl}, SECRET, algorithm="HS256")

def login(con, username, password):
    row = con.execute("SELECT * FROM users WHERE username=?", (username.strip(),)).fetchone()
    pw = password.encode()
    if not row or len(pw) > 72 or not bcrypt.checkpw(pw, row["password_hash"].encode()):
        raise AuthError("Wrong username or password.")
    return issue_token(row["id"], row["role"])

def verify(token):
    try:
        claims = jwt.decode(token or "", SECRET, algorithms=["HS256"],
                            options={"require": ["sub", "iat", "exp"]})
        return int(claims["sub"])
    except (jwt.PyJWTError, ValueError):
        raise AuthError("Session invalid or expired. Please log in again.")
