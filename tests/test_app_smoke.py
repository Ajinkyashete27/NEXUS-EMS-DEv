"""UI smoke tests using Streamlit's headless AppTest runner."""
import pytest
from pathlib import Path

pytest.importorskip("streamlit")
from streamlit.testing.v1 import AppTest  # noqa: E402

APP = str(Path(__file__).resolve().parent.parent / "ems.py")


def test_login_page_renders():
    at = AppTest.from_file(APP, default_timeout=30).run()
    assert not at.exception
    assert at.session_state["logged_in"] is False


def test_admin_login_shows_dashboard():
    at = AppTest.from_file(APP, default_timeout=30).run()
    at.text_input[0].input("admin")
    at.text_input[1].input("admin123")
    at.button[0].click()
    at.run()
    assert not at.exception
    assert at.session_state["logged_in"] is True
    assert at.session_state["username"] == "admin"
