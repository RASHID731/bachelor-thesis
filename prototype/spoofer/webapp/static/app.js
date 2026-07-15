"use strict";

// ---- element helpers --------------------------------------------------------
const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => Array.from(document.querySelectorAll(sel));

const els = {
  conn: $("#conn"), connDot: $("#connDot"), connText: $("#connText"),
  scanBtn: $("#scanBtn"), targetSel: $("#targetSel"), targetMeta: $("#targetMeta"),
  log: $("#log"), clearLog: $("#clearLog"),
  singleMeta: $("#singleMeta"),
  coordProg: $("#coordProg"), coordFill: $("#coordFill"), coordMeta: $("#coordMeta"),
  verifyMeta: $("#verifyMeta"), verifyTable: $("#verifyTable"),
};

let busy = false;

const CAT_LABELS = {
  deadbeef: "Spoofed booking (CMD_WR_BOOKING)",
  legacy: "Legacy real dispenser",
  other: "Other / unknown",
  short: "Short / garbled",
};

// ---- console log ------------------------------------------------------------
function logLine(msg, cls = "info", tstamp) {
  const line = document.createElement("span");
  line.className = "l";
  const t = document.createElement("span");
  t.className = "t";
  // Strip milliseconds: backend sends "HH:MM:SS.mmm"; show only "HH:MM:SS".
  t.textContent = (tstamp || new Date().toLocaleTimeString("en-GB")).split(".")[0];
  const m = document.createElement("span");
  m.className = cls;
  m.textContent = msg;
  line.append(t, m);
  els.log.appendChild(line);
  els.log.scrollTop = els.log.scrollHeight;
}

// ---- busy / button state ----------------------------------------------------
function setBusy(state) {
  busy = state;
  els.scanBtn.disabled = state;
  $$(".btn.run").forEach((b) => (b.disabled = state));
  $$(".btn.stop").forEach((b) => (b.disabled = !state));
  els.connDot.classList.toggle("busy", state);
}

// ---- target -----------------------------------------------------------------
function currentTarget() {
  return els.targetSel.value || "";
}

async function scan() {
  setBusy(true);
  els.scanBtn.textContent = "Scanning…";
  try {
    const r = await fetch("/api/scan", {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ scan_s: 8.0 }),
    });
    if (!r.ok) { logLine(`scan failed: ${(await r.json()).detail || r.status}`, "err"); return; }
    const { badges } = await r.json();
    els.targetSel.innerHTML = "";
    if (!badges.length) {
      els.targetSel.innerHTML = '<option value="">— none found, retry —</option>';
      els.targetSel.disabled = true;
      els.targetMeta.textContent = "";
      return;
    }
    badges.forEach((b, i) => {
      const o = document.createElement("option");
      o.value = b.addr;
      o.textContent = `${b.addr.slice(0, 8)}…  ·  ${b.rssi} dBm  ·  ${b.mfg.slice(0, 12) || "—"}`;
      o.dataset.rssi = b.rssi;
      o.dataset.mfg = b.mfg;
      if (i === 0) o.selected = true;
      els.targetSel.appendChild(o);
    });
    els.targetSel.disabled = false;
    updateTargetMeta();
  } catch (e) {
    logLine(`scan error: ${e}`, "err");
  } finally {
    els.scanBtn.textContent = "Scan";
    setBusy(false);
  }
}

function updateTargetMeta() {
  const opt = els.targetSel.selectedOptions[0];
  els.targetMeta.textContent = opt && opt.value
    ? `mfg ${opt.dataset.mfg || "—"}` : "";
}

// ---- start actions ----------------------------------------------------------
async function startJob(act) {
  const target = currentTarget();
  if (!target) { logLine("Pick a target first (Scan).", "warn"); return; }

  let url, body;
  if (act === "single") {
    url = "/api/attack/single";
    body = { target };
    els.singleMeta.textContent = "sending…";
  } else if (act === "coordinated") {
    url = "/api/attack/coordinated";
    body = { target, count: +$("#coordCount").value, gap: +$("#coordGap").value };
    resetProgress("coord");
  } else if (act === "verify") {
    url = "/api/verify";
    body = { target, max: +$("#verifyMax").value };
    els.verifyTable.hidden = true;
    els.verifyMeta.textContent = "draining…";
  } else if (act === "reset") {
    if (!confirm("Reset the badge's on-screen counter to 0? " +
                 "(Leaves the record queue untouched.)")) return;
    url = "/api/reset";
    body = { target };
    els.verifyTable.hidden = true;
    els.verifyMeta.textContent = "resetting counter…";
  }

  try {
    const r = await fetch(url, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify(body),
    });
    if (r.status === 409) { logLine("Busy — a job is already running.", "warn"); return; }
    if (!r.ok) { logLine(`start failed: ${(await r.json()).detail || r.status}`, "err"); return; }
    setBusy(true);
  } catch (e) {
    logLine(`request error: ${e}`, "err");
  }
}

async function stopJob() {
  try {
    await fetch("/api/stop", { method: "POST" });
  } catch (e) { logLine(`stop error: ${e}`, "err"); }
}

function resetProgress(which) {
  const prog = els[which + "Prog"], fill = els[which + "Fill"], meta = els[which + "Meta"];
  prog.hidden = false;
  fill.style.width = "0%";
  meta.textContent = "starting…";
}

// ---- SSE event handling -----------------------------------------------------
function handleEvent(ev) {
  switch (ev.type) {
    case "log":
      logLine(ev.msg, ev.level === "warn" ? "warn" : "info", ev.ts);
      break;
    case "progress":
      renderProgress(ev);
      break;
    case "done":
      renderDone(ev);
      logLine(ev.msg, "ok", ev.ts);
      setBusy(false);
      break;
    case "error":
      logLine(ev.msg, "err", ev.ts);
      setBusy(false);
      break;
    case "stopped":
      logLine(ev.msg, "warn", ev.ts);
      setBusy(false);
      break;
  }
}

function renderProgress(ev) {
  if (ev.label === "single") {
    els.singleMeta.textContent = `${ev.done}/${ev.total} sent · ${ev.acked} acked`;
  } else if (ev.label === "coordinated") {
    els.coordProg.hidden = false;
    els.coordFill.style.width = pct(ev.done, ev.total);
    els.coordMeta.textContent = `${ev.done}/${ev.total} sent · ${ev.acked} acked`;
  } else if (ev.label === "verify") {
    els.verifyMeta.textContent = `drained ${ev.done}… (${ev.msg || ""})`;
  }
}

function pct(done, total) {
  if (!total) return "100%";
  return Math.round((done / total) * 100) + "%";
}

function renderDone(ev) {
  if (ev.kind === "single") {
    els.singleMeta.textContent = `${ev.acked}/${ev.total} acknowledged — Verify to confirm`;
  } else if (ev.kind === "coordinated") {
    els.coordFill.style.width = "100%";
    els.coordMeta.textContent = `${ev.acked}/${ev.total} acknowledged — Verify to count landed`;
  } else if (ev.kind === "verify") {
    renderVerifyTable(ev.tally || {}, ev.examples || {}, ev.drained || 0);
  } else if (ev.kind === "reset") {
    els.verifyTable.hidden = true;
    els.verifyMeta.textContent = "counter reset sent — check the badge display";
  }
}

function renderVerifyTable(tally, examples, drained) {
  const tbody = els.verifyTable.querySelector("tbody");
  tbody.innerHTML = "";
  const cats = Object.keys(tally).sort((a, b) => tally[b] - tally[a]);
  if (!cats.length) {
    els.verifyMeta.textContent = "queue empty — nothing to count.";
    els.verifyTable.hidden = true;
    return;
  }
  for (const cat of cats) {
    const tr = document.createElement("tr");
    tr.className = cat;
    tr.innerHTML =
      `<td>${CAT_LABELS[cat] || cat}</td>` +
      `<td class="count">${tally[cat]}</td>` +
      `<td class="ex">${(examples[cat] || "").slice(0, 47)}</td>`;
    tbody.appendChild(tr);
  }
  const tr = document.createElement("tr");
  tr.className = "total";
  tr.innerHTML = `<td>Total drained</td><td class="count">${drained}</td><td></td>`;
  tbody.appendChild(tr);
  els.verifyTable.hidden = false;
  els.verifyMeta.textContent = `${drained} record(s) drained (queue now empty)`;
}

// ---- SSE connection ---------------------------------------------------------
function connectSSE() {
  const src = new EventSource("/api/events");
  src.onopen = () => {
    els.connDot.classList.remove("dead");
    els.connDot.classList.add("live");
    els.connText.textContent = "connected";
  };
  src.onerror = () => {
    els.connDot.classList.remove("live");
    els.connDot.classList.add("dead");
    els.connText.textContent = "reconnecting…";
  };
  src.onmessage = (e) => {
    try { handleEvent(JSON.parse(e.data)); } catch (_) { /* keepalive comment */ }
  };
}

// ---- wire up ----------------------------------------------------------------
els.scanBtn.addEventListener("click", scan);
els.targetSel.addEventListener("change", updateTargetMeta);
els.clearLog.addEventListener("click", () => (els.log.innerHTML = ""));
$$(".btn.run").forEach((b) => b.addEventListener("click", () => startJob(b.dataset.act)));
$$(".btn.stop").forEach((b) => b.addEventListener("click", stopJob));

(async function init() {
  connectSSE();
  try {
    const s = await (await fetch("/api/status")).json();
    if (s.running) { setBusy(true); logLine(`reconnected — job '${s.kind}' in progress.`, "sys"); }
  } catch (_) {}
})();
