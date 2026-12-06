# Automotive MSME Digital Adoption Decision-Support System

A research-oriented Flask application for digital readiness assessment and technology adoption planning in **Indian automotive component manufacturing MSMEs**. This is a working prototype and research instrument, not a certified audit or procurement recommendation.

## Features
- 21-question, 7-domain TOE-aligned readiness assessment (1-5 scale).
- 12 operational pain points rated 0-5 (zero = not an issue).
- 11 technology alternatives with pain mapping, readiness prerequisites, dependencies and indicative INR lakh cost bands.
- Explainable weighted priority score: 45% operational need, 30% readiness, 15% budget fit, 10% expected impact.
- Immediate / Next Phase / Future roadmap with dependency and budget constraints.
- PDF report, synthetic profiles, optional AI advisor with deterministic fallback.
- Local SQLite storage for saved assessments; records remain on the machine running Flask.
- Research framework, domain comparison matrix, pilot protocol, reference list and CSV field template.

## Quick start
Requires Python 3.10+ (3.11 recommended).

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000. Select a synthetic profile or complete the assessment.

Run tests:
```bash
python -m pytest -q
```

## Project structure
```
app.py                       Flask app and JSON API
engine/data.py               Dimensions, questions, pain points, technology catalogue
engine/scoring.py            Validation, scoring, ranking, dependency-aware roadmap
engine/report.py             PDF report generation
engine/chat.py               Optional Gemini advisor / fallback
static/                      Vanilla JS, HTML, CSS, vendored Chart.js
data/samples.json             Three synthetic company profiles
data/field_pilot_template.csv Field assessment template
data/validation_cases.json    Scenario design
docs/RESEARCH_FRAMEWORK.md    Research rationale, design and limitations
docs/DOMAIN_QUESTIONNAIRE_MATRIX.md Domain review and evidence checklist
docs/VALIDATION_PROTOCOL.md  Synthetic and real-world validation protocol
docs/REFERENCES.md           Research bibliography/source notes
tests/                        Automated tests
```

## API endpoints
- `GET /api/questionnaire` — questionnaire and technology catalogue
- `GET /api/samples` — synthetic profiles
- `POST /api/assess` — calculate an assessment
- `POST /api/report` — generate PDF report
- `POST /api/assessments/save` — assess and save a local SQLite record
- `GET /api/assessments` — list the latest 100 saved assessment summaries
- `POST /api/chat` — advisor response

## Important methodology disclosure
The current implementation is a transparent weighted heuristic. It does **not** implement AHP, TOPSIS, machine learning, or causal prediction. AHP/TOPSIS is a proposed calibration/extension in the research protocol. The 7 dimensions, weights, readiness thresholds, technology mappings, impact values and cost bands are provisional design assumptions that require expert validation and real vendor quotations. The three sample profiles are synthetic and must not be presented as real company data.

## Research pathway
1. Literature review and evidence extraction.
2. Expert content review of domains, questions, mappings and costs.
3. Cognitive pilot and instrument revision.
4. Synthetic scenario and software invariant testing.
5. Feasibility pilot with 5-10 purposively selected automotive component MSMEs (not a representative national sample).
6. Weight calibration, sensitivity analysis and recommendation validation.
7. Larger field study if statistical generalisation is required.

See `docs/` before using the tool for field research.

## Privacy and deployment
SQLite stores assessment payloads and results locally without encryption. Do not expose this prototype to the public internet or store confidential customer/OEM data or personal data without adding authentication, encryption, access controls, backups, retention rules and consent workflows. Set `FLASK_DEBUG=0` and deploy behind a production WSGI server for any controlled pilot.
