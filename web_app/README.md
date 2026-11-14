# Browser adapter

The canonical browser runtime is `src/tuck_in_terrors_sim/web.py` with bundled assets in `src/tuck_in_terrors_sim/assets/`. Launch from the project root with `python3 main.py serve`; `python3 web_app/app.py` remains a compatibility launcher.

This local HTTP service uses Python's standard library and the same engine/experiment store as the CLI. The old Flask templates and static scripts are retained only as historical material; current routes do not serve them. See [quick start](../WEB_QUICK_START.md), [rules](../docs/RULES.md), and [status](../docs/IMPLEMENTATION_STATUS.md).
