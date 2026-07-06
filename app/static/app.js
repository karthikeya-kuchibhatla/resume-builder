const experienceList = document.getElementById("experienceList");
const projectsList = document.getElementById("projectsList");
const educationList = document.getElementById("educationList");
const status = document.getElementById("status");

function addExperience(data = {}) {
  const div = document.createElement("div");
  div.className = "entry experience-entry";
  div.innerHTML = `
    <button type="button" class="removeBtn">remove</button>
    <input class="exp-title" placeholder="Title" value="${data.title || ""}">
    <input class="exp-company" placeholder="Company" value="${data.company || ""}">
    <input class="exp-dates" placeholder="Dates (e.g. Jun 2025 - Present)" value="${data.dates || ""}">
    <div class="bullets"><textarea class="exp-bullets" placeholder="One bullet per line">${(data.bullets || []).join("\n")}</textarea></div>
  `;
  div.querySelector(".removeBtn").onclick = () => div.remove();
  experienceList.appendChild(div);
}

function addProject(data = {}) {
  const div = document.createElement("div");
  div.className = "entry project-entry";
  div.innerHTML = `
    <button type="button" class="removeBtn">remove</button>
    <input class="proj-name" placeholder="Project Name" value="${data.name || ""}">
    <div class="bullets"><textarea class="proj-bullets" placeholder="One bullet per line">${(data.bullets || []).join("\n")}</textarea></div>
  `;
  div.querySelector(".removeBtn").onclick = () => div.remove();
  projectsList.appendChild(div);
}

function addEducation(data = {}) {
  const div = document.createElement("div");
  div.className = "entry education-entry";
  div.innerHTML = `
    <button type="button" class="removeBtn">remove</button>
    <input class="edu-degree" placeholder="Degree" value="${data.degree || ""}">
    <input class="edu-school" placeholder="School" value="${data.school || ""}">
    <input class="edu-dates" placeholder="Dates" value="${data.dates || ""}">
  `;
  div.querySelector(".removeBtn").onclick = () => div.remove();
  educationList.appendChild(div);
}

document.querySelectorAll(".addBtn").forEach((btn) => {
  btn.addEventListener("click", () => {
    const type = btn.dataset.add;
    if (type === "experience") addExperience();
    if (type === "project") addProject();
    if (type === "education") addEducation();
  });
});

document.getElementById("loadExample").addEventListener("click", () => {
  document.querySelector('[name="name"]').value = "Jane Doe";
  document.querySelector('[name="email"]').value = "jane.doe@email.com";
  document.querySelector('[name="phone"]').value = "+1 555 123 4567";
  document.querySelector('[name="linkedin"]').value = "linkedin.com/in/janedoe";
  document.querySelector('[name="location"]').value = "";
  document.querySelector('[name="summary"]').value =
    "Final-year engineering student with experience in data automation and financial analysis. Skilled in Python, scripting, and building internal tooling.";
  document.querySelector('[name="skills"]').value = "Python, SQL, Pandas, ReportLab, FastAPI, Git";

  experienceList.innerHTML = "";
  projectsList.innerHTML = "";
  educationList.innerHTML = "";

  addExperience({
    title: "Software Engineering Intern",
    company: "Example Corp",
    dates: "Jun 2025 - Present",
    bullets: [
      "Built internal automation tooling used by 3 teams, cutting manual report generation time by 70%",
      "Wrote CSV-driven configuration layer replacing hardcoded scripts, reducing onboarding time for new engineers",
    ],
  });
  addProject({
    name: "One-Page Resume Builder",
    bullets: [
      "Implemented binary-search font-size maximization to guarantee single-page PDF output",
      "Built with FastAPI + ReportLab, deployed on Render",
    ],
  });
  addEducation({
    degree: "B.E. Computer Science",
    school: "Example University",
    dates: "2022 - 2026",
  });
});

const gaugeMarker = document.getElementById("gaugeMarker");
const gaugeReadout = document.getElementById("gaugeReadout");
const generateBtn = document.getElementById("generateBtn");
const FONT_MIN = 6;
const FONT_MAX = 13;

function setGauge(fontSize, settled) {
  const pct = Math.max(0, Math.min(1, (fontSize - FONT_MIN) / (FONT_MAX - FONT_MIN)));
  gaugeMarker.style.left = (pct * 100) + "%";
  gaugeMarker.classList.toggle("settled", !!settled);
  gaugeReadout.textContent = settled ? `settled at ${fontSize}pt` : `searching… ${fontSize}pt`;
}

document.getElementById("resumeForm").addEventListener("submit", async (e) => {
  e.preventDefault();
  status.textContent = "Generating...";
  status.className = "";
  generateBtn.disabled = true;
  generateBtn.textContent = "Generating…";
  gaugeMarker.classList.remove("settled");
  gaugeReadout.textContent = "searching…";

  const form = e.target;

  const experience = Array.from(document.querySelectorAll(".experience-entry")).map((el) => ({
    title: el.querySelector(".exp-title").value,
    company: el.querySelector(".exp-company").value,
    dates: el.querySelector(".exp-dates").value,
    bullets: el.querySelector(".exp-bullets").value.split("\n").map(s => s.trim()).filter(Boolean),
  }));

  const projects = Array.from(document.querySelectorAll(".project-entry")).map((el) => ({
    name: el.querySelector(".proj-name").value,
    bullets: el.querySelector(".proj-bullets").value.split("\n").map(s => s.trim()).filter(Boolean),
  }));

  const education = Array.from(document.querySelectorAll(".education-entry")).map((el) => ({
    degree: el.querySelector(".edu-degree").value,
    school: el.querySelector(".edu-school").value,
    dates: el.querySelector(".edu-dates").value,
  }));

  const payload = {
    name: form.name.value,
    email: form.email.value,
    phone: form.phone.value,
    linkedin: form.linkedin.value,
    location: form.location.value,
    summary: form.summary.value,
    experience,
    projects,
    education,
    skills: form.skills.value.split(",").map(s => s.trim()).filter(Boolean),
  };

  try {
    const res = await fetch("/api/generate", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });

    if (!res.ok) {
      const err = await res.text();
      status.textContent = "Error: " + err;
      status.className = "warn";
      return;
    }

    const fontSize = parseFloat(res.headers.get("X-Font-Size-Used"));
    const fitOk = res.headers.get("X-Fit-Single-Page");

    const blob = await res.blob();
    const url = window.URL.createObjectURL(blob);
    const a = document.createElement("a");
    a.href = url;
    a.download = (payload.name.replace(/\s+/g, "_") || "resume") + ".pdf";
    document.body.appendChild(a);
    a.click();
    a.remove();

    setGauge(fontSize, true);

    if (fitOk === "True") {
      status.textContent = `Done — font size settled at ${fontSize}pt, fits one page.`;
      status.className = "ok";
    } else {
      status.textContent = `Warning: content may not fit one page even at minimum font size (${fontSize}pt). Consider trimming bullets.`;
      status.className = "warn";
    }
  } catch (err) {
    status.textContent = "Error: " + err.message;
    status.className = "warn";
  } finally {
    generateBtn.disabled = false;
    generateBtn.textContent = "Generate PDF";
  }
});

// start with one blank entry of each so the form isn't empty
addExperience();
addProject();
addEducation();

// tick marks on the fit gauge (purely visual, matches the 6-13pt scale)
(function drawGaugeTicks() {
  const ruler = document.getElementById("gaugeRuler");
  const marker = document.getElementById("gaugeMarker");
  const TICKS = 15;
  for (let i = 0; i <= TICKS; i++) {
    const tick = document.createElement("div");
    tick.className = "fit-gauge-tick";
    tick.style.left = (i / TICKS * 100) + "%";
    ruler.insertBefore(tick, marker);
  }
})();
