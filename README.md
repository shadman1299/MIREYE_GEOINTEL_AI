# Resilience Hub Planner

A focused Mireye take-home prototype for emergency-management teams. It screens a prospective cooling or emergency-support hub and turns cited physical-world data into an explainable preliminary recommendation.

## Why this use case

During a heat wave, wildfire-smoke event, flood, or power outage, a city needs facilities that people can reach and operate safely. Choosing them is a physical-world decision: access, terrain, flood and wildfire exposure, existing buildings, and electricity infrastructure all matter. A map alone cannot provide provenance-tagged values across those layers. This tool uses Mireye `/v1/fetch`, retains each returned source, and applies transparent—not AI-invented—screening rules.

This deliberately differs from data-center siting and school-bus routing. It is a decision-support screen, not an emergency certification or a replacement for local validation.

## Run locally

1. Create and activate a Python 3.11+ virtual environment.
2. Install dependencies: `pip install -r requirements.txt`
3. Copy `.env.example` to `.env` and set `MIREYE_API_TOKEN`.
4. Start the app: `uvicorn app.main:app --reload`
5. Open `http://127.0.0.1:8000`.

## What the prototype does

- Accepts a US coordinate and a site label.
- Calls Mireye `/v1/fetch` for terrain, FEMA flood, wildfire frequency, access, electricity, building, water, and land-cover signals.
- Calculates a transparent preliminary score; each adjustment has a clear rationale in `app/scoring.py`.
- Shows returned evidence with its source, source URL, and confidence where Mireye supplies them.
- Clearly labels limitations and avoids presenting a score as a safety approval.

## Before the interview

Run at least three contrasting US sites with a valid token and save screenshots. The implementation uses Mireye's public field catalog as of July 2026 and tolerates either a top-level response or a nested `fields` response; inspect results again before a final demo in case the catalog changes.

## Likely limitations to discuss

- The tool cannot assess shelter capacity, ADA access, generators, staff availability, or community demand from a coordinate alone.
- Suitability is context-specific; risk data needs local emergency-management review.
- Missing or low-confidence field values should lower confidence in the recommendation, not be treated as a positive signal.
