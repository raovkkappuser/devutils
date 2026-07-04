"""
Shared Flask web UI framework.
Every tool calls run_ui() to get a browser-based config + run interface.
"""
from __future__ import annotations
import os
import subprocess
import tempfile
import threading
import webbrowser
from pathlib import Path
from typing import Any

import yaml
from flask import Flask, Response, render_template, request, stream_with_context

TEMPLATES = Path(__file__).parent / "templates"


def run_ui(
    title: str,
    script: Path,
    config_path: Path,
    fields: list[dict[str, Any]],
    port: int = 5000,
) -> None:
    """
    Start a Flask tool UI.

    Args:
        title:       Display name shown in the browser tab and header.
        script:      Absolute path to the tool's main .py script.
        config_path: Absolute path to the tool's config.yml.
        fields:      List of field descriptors driving the config form.
        port:        Port to bind. Overridden by DTH_PORT env var.
    """
    port = int(os.environ.get("DTH_PORT", port))
    suppress_browser = os.environ.get("DTH_LAUNCHER") == "1"

    app = Flask(__name__, template_folder=str(TEMPLATES))
    _stop_event = threading.Event()

    @app.route("/")
    def index():
        config = _load_config(config_path)
        return render_template(
            "tool.html",
            title=title,
            fields=fields,
            config=config,
            port=port,
        )

    @app.route("/run", methods=["POST"])
    def run():
        data = request.get_json(force=True)
        config = _merge_config(config_path, data)

        def generate():
            with tempfile.NamedTemporaryFile(
                mode="w", suffix=".yml", delete=False, encoding="utf-8"
            ) as tmp:
                yaml.dump(config, tmp, default_flow_style=False)
                tmp_path = tmp.name
            try:
                proc = subprocess.Popen(
                    [_python(), str(script), tmp_path],
                    stdout=subprocess.PIPE,
                    stderr=subprocess.STDOUT,
                    text=True,
                    env={**os.environ, "PYTHONUNBUFFERED": "1"},
                )
                for line in proc.stdout:
                    yield line
                proc.wait()
                yield f"\n[exit code {proc.returncode}]\n"
            finally:
                Path(tmp_path).unlink(missing_ok=True)

        return Response(stream_with_context(generate()), mimetype="text/plain")

    @app.route("/shutdown", methods=["POST"])
    def shutdown():
        _stop_event.set()
        return "Shutting down..."

    @app.route("/health")
    def health():
        return {"status": "ok", "tool": title, "port": port}

    if not suppress_browser:
        threading.Timer(0.8, lambda: webbrowser.open(f"http://127.0.0.1:{port}")).start()

    server_thread = threading.Thread(
        target=lambda: app.run(host="127.0.0.1", port=port, debug=False, use_reloader=False),
        daemon=True,
    )
    server_thread.start()
    _stop_event.wait()


def _load_config(path: Path) -> dict:
    if path.exists():
        with open(path, encoding="utf-8") as f:
            return yaml.safe_load(f) or {}
    return {}


def _merge_config(path: Path, form_data: dict) -> dict:
    config = _load_config(path)
    for dotted_key, value in form_data.items():
        keys = dotted_key.split(".")
        node = config
        for k in keys[:-1]:
            node = node.setdefault(k, {})
        node[keys[-1]] = value
    return config


def _python() -> str:
    venv = Path(__file__).resolve().parents[2] / ".venv"
    candidate = venv / ("Scripts/python.exe" if os.name == "nt" else "bin/python")
    return str(candidate) if candidate.exists() else "python"
