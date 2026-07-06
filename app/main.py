from fastapi import FastAPI, Request
from fastapi.responses import HTMLResponse, StreamingResponse, JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from pydantic import BaseModel
from io import BytesIO
from typing import List, Optional

from app.pdf_builder import generate_single_page_resume

app = FastAPI(title="One-Page Resume Builder")

app.mount("/static", StaticFiles(directory="app/static"), name="static")
templates = Jinja2Templates(directory="app/templates")


class Experience(BaseModel):
    title: str = ""
    company: str = ""
    dates: str = ""
    bullets: List[str] = []


class Project(BaseModel):
    name: str = ""
    bullets: List[str] = []


class Education(BaseModel):
    degree: str = ""
    school: str = ""
    dates: str = ""


class ResumeRequest(BaseModel):
    name: str
    email: Optional[str] = ""
    phone: Optional[str] = ""
    linkedin: Optional[str] = ""
    location: Optional[str] = ""
    summary: Optional[str] = ""
    experience: List[Experience] = []
    projects: List[Project] = []
    education: List[Education] = []
    skills: List[str] = []


@app.get("/", response_class=HTMLResponse)
async def index(request: Request):
    return templates.TemplateResponse("index.html", {"request": request})


@app.post("/api/generate")
async def generate_resume(payload: ResumeRequest):
    data = payload.model_dump()
    pdf_bytes, font_size, fit_ok = generate_single_page_resume(data)

    headers = {
        "Content-Disposition": f'attachment; filename="{data["name"].replace(" ", "_") or "resume"}.pdf"',
        "X-Font-Size-Used": str(font_size),
        "X-Fit-Single-Page": str(fit_ok),
    }
    return StreamingResponse(BytesIO(pdf_bytes), media_type="application/pdf", headers=headers)


@app.get("/health")
async def health():
    return JSONResponse({"status": "ok"})
