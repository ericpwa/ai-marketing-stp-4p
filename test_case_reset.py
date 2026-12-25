"""No Key required: only the public workspace sidebar is exercised."""
from copy import deepcopy
import json
from pathlib import Path
from unittest.mock import patch

from streamlit.testing.v1 import AppTest


def field(app, label):
    return next(w for w in app.text_input if w.label == label)


def click(app, label):
    next(w for w in app.button if label in w.label).click().run()
    assert not app.exception


def test_reset_keeps_history_and_workspace():
    with patch("socket.socket.connect", side_effect=AssertionError) as network:
        app = AppTest.from_file(str(Path(__file__).with_name("app.py")), default_timeout=10).run()
        assert not app.exception
        original = field(app, "案例/產品名稱").value
        field(app, "組別工作區代號").input("DD-WORK").run()
        field(app, "案例/產品名稱").input("DD-CASE").run()
        assert app.session_state.case["name"] == "DD-CASE"
        kept = {k: deepcopy(app.session_state[k]) for k in ("ratings", "criteria", "sources", "claims", "revision")}
        click(app, "清空")
        app.run()
        assert field(app, "案例/產品名稱").value == app.session_state.case["name"] == ""
        assert field(app, "組別工作區代號").value == "DD-WORK"
        assert not app.session_state.persona["name"] and not app.session_state.segments
        assert not app.session_state.target_decision["human_confirmed"]
        assert not app.session_state.positioning["human_confirmed"]
        assert all(app.session_state[k] == v for k, v in kept.items())
        click(app, "載入協作台")
        assert field(app, "案例/產品名稱").value == original
        assert app.session_state.persona["name"]
        network.assert_not_called()


def test_restore_once_then_clear():
    with patch("socket.socket.connect", side_effect=AssertionError) as network:
        app = AppTest.from_file(str(Path(__file__).with_name("app.py")), default_timeout=10).run()
        snapshot = {"case": dict(app.session_state.case, name="DD-RESTORE")}
        app.file_uploader[0].upload("DD.json", json.dumps(snapshot).encode(), "application/json").run()
        assert not app.exception
        assert field(app, "案例/產品名稱").value == "DD-RESTORE"
        click(app, "清空")
        app.run()
        assert not app.exception and not field(app, "案例/產品名稱").value
        assert not app.session_state.case["name"]
        network.assert_not_called()
