"""FastAPI app. The compiled graph is created once at startup (lifespan)."""
import logging
from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI, HTTPException, Request
from fastapi.responses import HTMLResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel, Field

from ..graph import workflow_mermaid
from ..service import open_planner, resume_plan, start_plan
from ..tracing import setup_tracing

logging.basicConfig(level=logging.INFO)
log = logging.getLogger(__name__)
HERE = Path(__file__).parent
templates = Jinja2Templates(directory=HERE / "templates")


@asynccontextmanager
async def lifespan(app: FastAPI):
    setup_tracing()
    async with open_planner() as planner:
        app.state.planner = planner
        yield


app = FastAPI(title="Travel Planning Assistant", lifespan=lifespan)
app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")


class TravelRequest(BaseModel):
    message: str = Field(min_length=1, max_length=4000)
    thread_id: str | None = None


class ApprovalRequest(BaseModel):
    thread_id: str
    approved: bool
    feedback: str = ""


@app.get("/", response_class=HTMLResponse)
async def home(request: Request):
    return templates.TemplateResponse(request, "index.html")


@app.post("/api/travel")
async def travel(req: TravelRequest, request: Request):
    try:
        return await start_plan(request.app.state.planner, req.message, req.thread_id)
    except Exception as exc:
        log.exception("start_plan failed")
        raise HTTPException(500, "Planning failed; see server logs.") from exc


@app.post("/api/travel/approve")
async def approve(req: ApprovalRequest, request: Request):
    try:
        return await resume_plan(request.app.state.planner, req.thread_id, req.approved, req.feedback)
    except Exception as exc:
        log.exception("resume_plan failed")
        raise HTTPException(500, "Resume failed; see server logs.") from exc


@app.get("/api/graph")
async def graph_diagram():
    return {"mermaid": workflow_mermaid()}


@app.get("/health")
async def health():
    return {"status": "ok"}
