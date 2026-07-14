from pathlib import Path

from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles

from app.mireye import MireyeError, fetch_site_data
from app.schemas import AnalysisResponse, SiteRequest
from app.scoring import score_site

BASE_DIR = Path(__file__).resolve().parent
app = FastAPI(title="Resilience Hub Planner", version="0.1.0")
app.mount("/static", StaticFiles(directory=BASE_DIR / "static"), name="static")


@app.get("/", include_in_schema=False)
async def home() -> FileResponse:
    return FileResponse(BASE_DIR / "static" / "index.html")


@app.get("/health")
async def health() -> dict[str, str]:
    return {"status": "ok"}


@app.post("/api/analyze", response_model=AnalysisResponse)
async def analyze_site(request: SiteRequest) -> AnalysisResponse:
    try:
        raw = await fetch_site_data(request.latitude, request.longitude)
    except MireyeError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return score_site(request.site_name, raw)

