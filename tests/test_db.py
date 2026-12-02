import db


def test_init_creates_default_admin():
    db.init_db()
    assert db.authenticate_user("admin", "admin123") is not None


def test_init_is_idempotent():
    db.init_db()
    db.init_db()
    conn = db.get_connection()
    count = conn.execute("SELECT COUNT(*) FROM users WHERE username='admin'").fetchone()[0]
    conn.close()
    assert count == 1


def test_wrong_password_rejected():
    db.init_db()
    assert db.authenticate_user("admin", "nope") is None


def test_register_user_and_duplicate():
    db.init_db()
    ok, _ = db.register_user("amit_hr", "secret")
    assert ok
    assert db.authenticate_user("amit_hr", "secret") is not None
    ok, msg = db.register_user("amit_hr", "other")
    assert not ok and "already exists" in msg


def test_password_is_hashed():
    db.init_db()
    conn = db.get_connection()
    stored = conn.execute("SELECT password FROM users WHERE username='admin'").fetchone()[0]
    conn.close()
    assert stored != "admin123"
    assert stored == db.hash_password("admin123")


def test_employee_crud():
    db.init_db()
    assert db.get_all_employees().empty

    ok, _ = db.add_employee("EMP-1", "Priya Sharma", "priya@company.in",
                            "Engineering", "Engineer", 85000.0, "2024-01-15")
    assert ok
    ok, msg = db.add_employee("EMP-1", "Dup", "d@company.in", "Sales", "Rep", 1.0, "2024-01-15")
    assert not ok and "already exists" in msg

    df = db.get_all_employees()
    assert len(df) == 1 and df.iloc[0]["name"] == "Priya Sharma"

    db.update_employee("EMP-1", "Finance", "Analyst", 90000.0)
    row = db.get_all_employees().iloc[0]
    assert (row["department"], row["role"], row["salary"]) == ("Finance", "Analyst", 90000.0)

    db.delete_employee("EMP-1")
    assert db.get_all_employees().empty


def test_db_path_env_var(tmp_path, monkeypatch):
    target = tmp_path / "custom.db"
    monkeypatch.setenv("NEXUS_DB_PATH", str(target))
    db.init_db()
    assert target.exists()
