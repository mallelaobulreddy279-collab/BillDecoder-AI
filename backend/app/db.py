import os, sqlite3, hashlib, secrets, time
PATH = os.getenv("DB_PATH", os.path.join(os.path.dirname(__file__), "..", "billdecoder.db"))

def q(sql, args=()):
    con = sqlite3.connect(PATH)
    con.row_factory = sqlite3.Row
    try:
        with con:
            cur = con.execute(sql, args)
            return cur.lastrowid if sql.startswith("INSERT") else [dict(r) for r in cur.fetchall()]
    finally:
        con.close()

q("CREATE TABLE IF NOT EXISTS users(id INTEGER PRIMARY KEY, email TEXT UNIQUE, salt BLOB, pw BLOB)")
q("CREATE TABLE IF NOT EXISTS sessions(token TEXT PRIMARY KEY, user_id INTEGER, expires REAL)")
q("CREATE TABLE IF NOT EXISTS bills(id INTEGER PRIMARY KEY, user_id INTEGER, data TEXT, created TEXT DEFAULT CURRENT_TIMESTAMP)")

def hash_pw(pw, salt):
    return hashlib.scrypt(pw.encode(), salt=salt, n=16384, r=8, p=1)

def digest(token):
    return hashlib.sha256(token.encode()).hexdigest()

def new_session(uid):
    token = secrets.token_urlsafe(32)
    q("INSERT INTO sessions VALUES(?,?,?)", (digest(token), uid, time.time() + 86400))
    return token
