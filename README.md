# One-Page Resume Builder

A small full-stack tool that generates a guaranteed single-page, ATS-friendly
PDF resume from form input. The core idea: **binary search over font size**
to find the largest font that still fits everything on one page — so the
page is never mostly empty, and content is never dropped or truncated to
make it fit.

## Stack
- **Backend:** FastAPI + ReportLab (PDF generation)
- **Frontend:** vanilla HTML/CSS/JS (no framework, kept intentionally simple)
- **Deploy target:** Render (free tier)

## How the font-fit algorithm works
`app/pdf_builder.py` renders the resume with ReportLab's `SimpleDocTemplate`
at a given font size, counts the resulting pages via an `onPage` callback,
and binary-searches between a minimum (6pt) and maximum (13pt) font size for
the largest size where page count is still 1. No content is ever removed —
if even the minimum font size doesn't fit on one page, the tool still
returns the best attempt rather than silently dropping bullets.

## Run locally

```bash
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Then open http://localhost:8000 — click "Load example data" to see it work,
or fill in your own details and click "Generate PDF".

## API

`POST /api/generate` — accepts JSON matching the `ResumeRequest` schema in
`app/main.py` (name, contact info, summary, experience, projects, education,
skills). Returns a PDF file. Response headers include:
- `X-Font-Size-Used`: the font size (pt) the binary search settled on
- `X-Fit-Single-Page`: whether it actually fit on one page

## Deploy to Render (free tier)

1. Push this repo to GitHub (see below).
2. Go to https://render.com → New → Web Service → connect your GitHub repo.
3. Render will auto-detect `render.yaml`. If not, set manually:
   - Build command: `pip install -r requirements.txt`
   - Start command: `uvicorn app.main:app --host 0.0.0.0 --port $PORT`
4. Deploy. Free tier spins down when idle — first request after inactivity
   takes ~30-50s to wake up, that's expected.

## Push to GitHub

```bash
cd resume-builder
git init
git add .
git commit -m "Initial commit: one-page resume builder"
git branch -M main
git remote add origin https://github.com/<your-username>/resume-builder.git
git push -u origin main
```

## Project structure

```
resume-builder/
├── app/
│   ├── main.py          # FastAPI routes
│   ├── pdf_builder.py   # binary-search font-fit PDF generation
│   ├── templates/
│   │   └── index.html   # form UI
│   └── static/
│       ├── style.css
│       └── app.js       # dynamic form fields, fetch + download logic
├── requirements.txt
├── render.yaml
├── Procfile
└── BUILD_WRITEUP.md     # how this was built with AI assistance
```
