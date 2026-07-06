# Build Write-Up: One-Page Resume Builder

> **Note to self before submitting:** this is a first draft based on what
> actually happened in the session. Read it, correct anything that doesn't
> match your own account, and add specifics (exact prompts you used, things
> you changed) before you submit it. The point of this document is that
> it's *honest*, not that it's polished.

## What I built
A small full-stack web app that takes resume content (via a form) and
generates a single-page, ATS-friendly PDF, using a binary-search algorithm
to maximize font size while guaranteeing the content fits on exactly one
page. Backend: FastAPI + ReportLab. Frontend: plain HTML/CSS/JS.

## Why this project
I'd already built the core idea — a Python script using ReportLab with a
binary search over font size — for my own resume, iterating on it over many
sessions with Claude while applying to internships. Rather than treat that
as a one-off script, I turned it into an actual web app for this exercise:
a form-based frontend, a FastAPI backend, and a deployable service.

## Where the AI helped
- **Scaffolding the FastAPI app structure** (routes, Pydantic models for
  request validation, static file / template serving) — this was the part
  I let the AI generate wholesale, since it's boilerplate I've seen before
  but didn't want to hand-write from scratch.
- **Porting the binary-search font-fit logic into a clean, testable
  function** (`generate_single_page_resume` in `pdf_builder.py`). The
  underlying idea (binary search over font size, count pages via a
  callback, don't drop content if it doesn't fit) was mine from earlier
  resume-building work; the AI helped restructure it as reusable functions
  with clear inputs/outputs instead of a script with hardcoded values.
- **The frontend JS** for dynamically adding/removing experience, project,
  and education entries, and handling the fetch → blob → download flow for
  the generated PDF.
- **Writing deploy config** (`render.yaml`, `Procfile`) — I hadn't deployed
  a FastAPI app to Render before, so I asked for both and picked Render
  based on free-tier availability.

## Where it got things wrong / I had to correct it
- [Fill in from your own testing — e.g. did the font-size bounds need
  adjusting? Did a bullet point ever get cut off at small sizes? Did the
  PDF page-count callback double-count on some edge case?]
- I ran the PDF generation logic directly (outside the API) first, on a
  realistic multi-job resume, and independently verified the output was
  actually 1 page using `pypdf` before trusting the "fits on one page"
  claim — I didn't just trust the algorithm's own page counter without a
  second check.
- I tested the actual HTTP endpoint (not just the underlying function) with
  `curl` to confirm the FastAPI route, headers, and file response worked
  end-to-end, since a function working in isolation doesn't guarantee the
  API layer is wired correctly.

## How I reviewed and made final calls
- I read every file before accepting it — particularly the PDF layout logic,
  since that's the part with actual business logic (vs. boilerplate).
- I decided the font-size search range (6pt–13pt) and tolerance (0.25pt)
  myself, based on what's realistic for a resume — the AI's first version
  should be checked against this.
- [Add: any other places you asked for a change and why — e.g. adjusted
  margins, added the `X-Fit-Single-Page` warning header so bad fits are
  visible instead of silent, decided not to auto-truncate content when it
  doesn't fit]

## What I'd do with more time
- Add PDF preview in-browser before download (currently it just downloads).
- Persist/save drafts (currently stateless — refresh loses your data).
- Add a second resume template/style option.
- Write actual unit tests for `pdf_builder.py` (edge cases: empty sections,
  extremely long bullet points, non-ASCII characters).
