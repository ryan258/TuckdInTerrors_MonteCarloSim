# Local browser quick start

Run `python3 main.py serve` from the project and open http://127.0.0.1:8765. No Flask installation is needed. If the port is occupied, use `--port 8766` and open that port. On Windows use `py` in place of `python3`.

Choose an objective → Quick · 20 → Run experiment → Inspect replay. Then Use as baseline → add one numerical change → Run experiment. Saved experiments remain in `results/workbench.sqlite3`; restart the server and Resume interrupted jobs. Ctrl+C stops the server. Keep one server per database.

See [README](README.md) for command-line use, exports and recovery; [rules](docs/RULES.md) for interpretations; [status](docs/IMPLEMENTATION_STATUS.md) for evidence and remaining work. The former Flask UI and its routes are historical. `python3 web_app/app.py` is only a compatibility launcher for the current workbench.
