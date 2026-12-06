"""Flask app: serves the dashboard and the assessment API.

Run:  python app.py   ->  http://127.0.0.1:5000
"""
import json
import os
import sqlite3
from datetime import datetime, timezone

from flask import Flask, jsonify, request, send_file, send_from_directory

from engine import DIMENSIONS, PAINS, TECHNOLOGIES, ValidationError, assess, ask_advisor
from engine.report import build_pdf

BASE = os.path.dirname(os.path.abspath(__file__))
DB_PATH = os.path.join(BASE, "data", "assessments.sqlite3")

def init_db():
    os.makedirs(os.path.dirname(DB_PATH), exist_ok=True)
    with sqlite3.connect(DB_PATH) as con:
        con.execute("CREATE TABLE IF NOT EXISTS assessments (id INTEGER PRIMARY KEY AUTOINCREMENT, created_at TEXT NOT NULL, company_name TEXT, tier TEXT, overall_score REAL NOT NULL, payload_json TEXT NOT NULL, result_json TEXT NOT NULL)")

init_db()
app = Flask(__name__, static_folder="static", static_url_path="/static")


@app.get("/")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/api/questionnaire")
def questionnaire():
    return jsonify({
        "dimensions": [{k: d[k] for k in ("id", "name", "toe", "weight", "questions")} for d in DIMENSIONS],
        "pains": PAINS,
        "technologies": [{"id": t["id"], "name": t["name"]} for t in TECHNOLOGIES],
    })


@app.post("/api/assessments/save")
def save_assessment():
    payload = request.get_json(silent=True) or {}
    try:
        result = assess(payload)
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400
    company = result.get("company") or {}
    with sqlite3.connect(DB_PATH) as con:
        cur = con.execute("INSERT INTO assessments(created_at, company_name, tier, overall_score, payload_json, result_json) VALUES(?,?,?,?,?,?)", (datetime.now(timezone.utc).isoformat(), company.get("name", ""), company.get("tier", ""), result["overall"]["score"], json.dumps(payload), json.dumps(result)))
        record_id = cur.lastrowid
    return jsonify({"saved": True, "id": record_id, "overall": result["overall"]}), 201


@app.get("/api/assessments")
def list_assessments():
    with sqlite3.connect(DB_PATH) as con:
        con.row_factory = sqlite3.Row
        rows = con.execute("SELECT id, created_at, company_name, tier, overall_score FROM assessments ORDER BY id DESC LIMIT 100").fetchall()
    return jsonify([dict(r) for r in rows])


@app.get("/api/samples")
def samples():
    with open(os.path.join(BASE, "data", "samples.json"), encoding="utf-8") as f:
        return jsonify(json.load(f))


@app.post("/api/assess")
def api_assess():
    try:
        return jsonify(assess(request.get_json(silent=True)))
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400


@app.post("/api/report")
def api_report():
    try:
        result = assess(request.get_json(silent=True))
    except ValidationError as e:
        return jsonify({"error": str(e)}), 400
    return send_file(build_pdf(result), mimetype="application/pdf", as_attachment=True,
                     download_name="msme-digital-health-report.pdf")


@app.post("/api/chat")
def api_chat():
    data = request.get_json(silent=True) or {}
    message = (data.get("message") or "").strip()
    if not message:
        return jsonify({"error": "Message is required."}), 400
    context = data.get("context")
    reply = ask_advisor(message, context=context)
    return jsonify({"reply": reply})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
