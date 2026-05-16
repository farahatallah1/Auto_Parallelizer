from __future__ import annotations

import argparse

from flask import Flask, jsonify, render_template, request

from .analyzer import analyze_source
from .runner import RunnerError, run_source
from .scenarios import scenario_payload


app = Flask(__name__)


@app.get("/")
def index():
    return render_template("index.html")


@app.get("/api/scenarios")
def api_scenarios():
    return jsonify({"scenarios": scenario_payload()})


@app.post("/api/analyze")
def api_analyze():
    data = request.get_json(silent=True) or {}
    source = str(data.get("source", ""))
    return jsonify(analyze_source(source).to_dict())


@app.post("/api/run")
def api_run():
    data = request.get_json(silent=True) or {}
    source = str(data.get("source", ""))
    args = data.get("args", [])
    if not isinstance(args, list):
        args = []
    try:
        return jsonify(run_source(source, [str(item) for item in args]))
    except RunnerError as exc:
        return jsonify({"status": "error", "message": str(exc)}), 400


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--host", default="127.0.0.1")
    parser.add_argument("--port", default=6060, type=int)
    parsed = parser.parse_args()
    app.run(host=parsed.host, port=parsed.port, debug=False)


if __name__ == "__main__":
    main()
