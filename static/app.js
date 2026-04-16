/* SyllabAI — frontend JavaScript
 * Handles two pages:
 *   1. Index    — drag-and-drop upload + progress feedback
 *   2. Calendar — FullCalendar + conflict highlighting + event modal
 *
 * Security: all dynamic text is inserted via textContent (never innerHTML)
 * to prevent XSS from LLM-extracted event names.
 */

document.addEventListener("DOMContentLoaded", () => {
  if (document.getElementById("uploadBox")) initUploadPage();
  if (document.getElementById("calendar"))  initCalendarPage();
});


/* ══════════════════════════════════════════════════════════════════════════
   UPLOAD PAGE
══════════════════════════════════════════════════════════════════════════ */

function initUploadPage() {
  const uploadBox       = document.getElementById("uploadBox");
  const fileInput       = document.getElementById("fileInput");
  const fileList        = document.getElementById("fileList");
  const fileItems       = document.getElementById("fileItems");
  const processBtn      = document.getElementById("processBtn");
  const clearBtn        = document.getElementById("clearBtn");
  const progressSection = document.getElementById("progressSection");
  const progressFill    = document.getElementById("progressFill");
  const progressDetail  = document.getElementById("progressDetail");
  const errorSection    = document.getElementById("errorSection");
  const errorMessage    = document.getElementById("errorMessage");
  const retryBtn        = document.getElementById("retryBtn");

  let selectedFiles = [];

  // ── Drag and drop ──────────────────────────────────────────────────────
  uploadBox.addEventListener("click", () => fileInput.click());

  uploadBox.addEventListener("dragover", (e) => {
    e.preventDefault();
    uploadBox.classList.add("drag-over");
  });
  uploadBox.addEventListener("dragleave", () => uploadBox.classList.remove("drag-over"));
  uploadBox.addEventListener("drop", (e) => {
    e.preventDefault();
    uploadBox.classList.remove("drag-over");
    handleFiles([...e.dataTransfer.files]);
  });

  fileInput.addEventListener("change", () => handleFiles([...fileInput.files]));

  function handleFiles(files) {
    const pdfs = files.filter(f => f.name.toLowerCase().endsWith(".pdf"));
    if (!pdfs.length) { alert("Please select PDF files only."); return; }
    selectedFiles = pdfs;
    renderFileList();
  }

  function renderFileList() {
    fileItems.textContent = "";
    selectedFiles.forEach(f => {
      const li     = document.createElement("li");
      li.className = "file-item";

      const icon   = document.createElement("span");
      icon.className = "file-item-icon";
      icon.textContent = "📄";

      const name   = document.createElement("span");
      name.className = "file-item-name";
      name.textContent = f.name;

      const size   = document.createElement("span");
      size.className = "file-item-size";
      size.textContent = formatBytes(f.size);

      li.append(icon, name, size);
      fileItems.appendChild(li);
    });
    show(fileList);
    hide(uploadBox);
  }

  clearBtn.addEventListener("click", () => {
    selectedFiles = [];
    fileInput.value = "";
    hide(fileList);
    show(uploadBox);
  });

  retryBtn.addEventListener("click", () => {
    hide(errorSection);
    show(fileList);
  });

  // ── Process ────────────────────────────────────────────────────────────
  processBtn.addEventListener("click", async () => {
    if (!selectedFiles.length) return;

    hide(fileList);
    show(progressSection);
    animateProgress(progressFill, 30, 1500);

    const formData = new FormData();
    selectedFiles.forEach(f => formData.append("files", f));
    const label = selectedFiles.length > 1 ? "syllabi" : "syllabus";
    progressDetail.textContent = `Parsing ${selectedFiles.length} ${label}…`;

    try {
      animateProgress(progressFill, 70, 2000);
      const res  = await fetch("/upload", { method: "POST", body: formData });
      const data = await res.json();
      animateProgress(progressFill, 100, 400);

      if (data.error) throw new Error(data.error);

      await sleep(500);
      window.location.href = data.redirect;
    } catch (err) {
      hide(progressSection);
      errorMessage.textContent = err.message || "Unexpected error. Please try again.";
      show(errorSection);
    }
  });

  function animateProgress(el, target, duration) {
    const start = parseFloat(el.style.width) || 0;
    const diff  = target - start;
    const steps = Math.ceil(duration / 16);
    let   step  = 0;
    const timer = setInterval(() => {
      step++;
      el.style.width = (start + diff * (step / steps)) + "%";
      if (step >= steps) clearInterval(timer);
    }, 16);
  }
}


/* ══════════════════════════════════════════════════════════════════════════
   CALENDAR PAGE
══════════════════════════════════════════════════════════════════════════ */

function initCalendarPage() {
  // Build sets of dates that fall inside conflict weeks for O(1) lookup
  const conflictDates  = new Set();
  const criticalDates  = new Set();

  (typeof CONFLICTS !== "undefined" ? CONFLICTS : []).forEach(c => {
    eachDayInRange(c.week_start, c.week_end, d => {
      conflictDates.add(d);
      if (c.severity === "critical") criticalDates.add(d);
    });
  });

  const calendarEl = document.getElementById("calendar");

  const calendar = new FullCalendar.Calendar(calendarEl, {
    initialView:  "dayGridMonth",
    headerToolbar: {
      left:   "prev,next today",
      center: "title",
      right:  "dayGridMonth,listMonth",
    },
    height: "100%",
    events: "/api/events",

    dayCellDidMount(info) {
      const d = toDateStr(info.date);
      if (criticalDates.has(d))     info.el.classList.add("fc-day-conflict-critical");
      else if (conflictDates.has(d)) info.el.classList.add("fc-day-conflict");
    },

    eventDidMount(info) {
      if (info.event.extendedProps.weight === "high") {
        info.el.style.boxShadow = "inset -3px 0 0 rgba(0,0,0,.25)";
      }
    },

    eventClick(info) { openModal(info.event); },
  });

  calendar.render();

  // ── Modal (all DOM-built, no innerHTML) ────────────────────────────────
  const overlay = document.getElementById("modalOverlay");
  const content = document.getElementById("modalContent");

  document.getElementById("modalClose").addEventListener("click", closeModal);
  overlay.addEventListener("click", e => { if (e.target === overlay) closeModal(); });

  function openModal(event) {
    content.textContent = "";          // clear previous

    const p = event.extendedProps;

    // Title
    const titleEl  = document.createElement("div");
    titleEl.className = "modal-event-name";
    titleEl.textContent = event.title.split(" [")[0];
    content.appendChild(titleEl);

    // Field rows
    const rows = [
      ["Course", p.course],
      ["Date",   formatDate(event.startStr)],
      ["Type",   capitalize(p.type)],
    ];

    rows.forEach(([label, value]) => {
      const row = document.createElement("div");
      row.className = "modal-row";

      const lbl = document.createElement("span");
      lbl.className = "modal-label";
      lbl.textContent = label;

      const val = document.createElement("span");
      val.className = "modal-value";
      val.textContent = value;

      row.append(lbl, val);
      content.appendChild(row);
    });

    // Weight (colored)
    const weightRow = document.createElement("div");
    weightRow.className = "modal-row";

    const wLbl = document.createElement("span");
    wLbl.className = "modal-label";
    wLbl.textContent = "Weight";

    const wVal = document.createElement("span");
    wVal.className = "modal-value " + (
      p.weight === "high"   ? "modal-weight-high" :
      p.weight === "medium" ? "modal-weight-med"  : "modal-weight-low"
    );
    wVal.textContent = capitalize(p.weight);

    weightRow.append(wLbl, wVal);
    content.appendChild(weightRow);

    // Description
    if (p.description) {
      const desc = document.createElement("div");
      desc.className = "modal-desc";
      desc.textContent = p.description;
      content.appendChild(desc);
    }

    overlay.removeAttribute("hidden");
  }

  function closeModal() { overlay.setAttribute("hidden", ""); }
}


/* ══════════════════════════════════════════════════════════════════════════
   UTILITIES
══════════════════════════════════════════════════════════════════════════ */

function show(el) { el.removeAttribute("hidden"); }
function hide(el) { el.setAttribute("hidden", ""); }
function sleep(ms) { return new Promise(r => setTimeout(r, ms)); }

function formatBytes(bytes) {
  if (bytes < 1024)        return bytes + " B";
  if (bytes < 1024 * 1024) return (bytes / 1024).toFixed(0) + " KB";
  return (bytes / 1024 / 1024).toFixed(1) + " MB";
}

function capitalize(s) {
  return s ? s.charAt(0).toUpperCase() + s.slice(1) : "";
}

function formatDate(iso) {
  if (!iso) return "TBD";
  const d = new Date(iso + "T12:00:00");   // noon avoids UTC midnight TZ shift
  return d.toLocaleDateString("en-US", {
    weekday: "long", year: "numeric", month: "long", day: "numeric"
  });
}

function toDateStr(date) {
  const y = date.getUTCFullYear();
  const m = String(date.getUTCMonth() + 1).padStart(2, "0");
  const d = String(date.getUTCDate()).padStart(2, "0");
  return `${y}-${m}-${d}`;
}

function eachDayInRange(startStr, endStr, cb) {
  const end = new Date(endStr + "T12:00:00");
  let   cur = new Date(startStr + "T12:00:00");
  while (cur <= end) {
    const y = cur.getFullYear();
    const m = String(cur.getMonth() + 1).padStart(2, "0");
    const d = String(cur.getDate()).padStart(2, "0");
    cb(`${y}-${m}-${d}`);
    cur.setDate(cur.getDate() + 1);
  }
}
