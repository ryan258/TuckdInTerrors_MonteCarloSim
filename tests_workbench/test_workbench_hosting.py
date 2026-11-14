"""A second app must not recover or serve a live workbench database."""

import pytest

from tuck_in_terrors_sim import web


def test_busy_workspace_stops_before_recovery_or_listener_creation(tmp_path, monkeypatch):
    database = tmp_path / "workbench.sqlite3"

    def forbidden(*args, **kwargs):
        raise AssertionError("A busy workspace must not initialize or recover its store")

    with web.workbench_lock(database):
        monkeypatch.setattr(web, "ExperimentStore", forbidden)
        with pytest.raises(RuntimeError, match="already open"):
            web.serve(database, port=0)


def test_standalone_shutdown_releases_the_same_workspace_lock(tmp_path, monkeypatch):
    database = tmp_path / "workbench.sqlite3"
    closed = []

    class LocalServer:
        server_port = 0

        def __init__(self, address, store, catalog):
            self.store = store

        def serve_forever(self):
            with pytest.raises(RuntimeError, match="already open"):
                with web.workbench_lock(database):
                    pass
            raise KeyboardInterrupt

        def server_close(self):
            closed.append(True)

    monkeypatch.setattr(web, "WorkbenchServer", LocalServer)
    web.serve(database, port=0)
    with web.workbench_lock(database):
        assert closed == [True]
