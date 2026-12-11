(() => {
"use strict";

const $ = (id) => document.getElementById(id);
const API = "";
let charts = {};
let poller = null;
let baseline = null;
let latest = null;

const stationNames = ["Reception", "Registration", "Payment", "Confirmation"];
const stationIds = {
  Reception: "reception",
  Registration: "registration",
  Payment: "payment",
  Confirmation: "confirmation"
};

function number(id, fallback) {
  const value = Number($(id)?.value);
  return Number.isFinite(value) && value > 0 ? value : fallback;
}
function configFromForm() {
  return {
    student_count: Math.max(1, Math.floor(number("studentCount", 50))),
    arrival_interval: number("arrivalInterval", 2),
    reception_employees: Math.floor(number("receptionEmployees", 3)),
    reception_service_time: number("receptionServiceTime", 2),
    registration_employees: Math.floor(number("registrationEmployees", 4)),
    registration_service_time: number("registrationServiceTime", 6),
    payment_employees: Math.floor(number("paymentEmployees", 2)),
    payment_service_time: number("paymentServiceTime", 3),
    confirmation_employees: Math.floor(number("confirmationEmployees", 1)),
    confirmation_service_time: number("confirmationServiceTime", 1),
    enable_events: $("enableEvents")?.checked ?? true,
    rush_students: Math.max(0, Math.floor(Number($("rushStudents")?.value || 5)))
  };
}
async function request(path, options = {}) {
  const response = await fetch(API + path, {
    headers: { "Content-Type": "application/json", ...(options.headers || {}) },
    ...options
  });
  const data = await response.json().catch(() => ({}));
  if (!response.ok) throw new Error(data.detail || data.message || "Request failed");
  return data;
}
function setStatus(value) {
  if ($("simulationStatus")) $("simulationStatus").textContent = value;
  if ($("reportStatus")) $("reportStatus").textContent = value;
  const running = value === "Running";
  if ($("startButton")) $("startButton").disabled = running || value === "Paused";
  if ($("pauseButton")) $("pauseButton").disabled = !running;
}
function makeChart(id, label, values, color, type = "bar") {
  const canvas = $(id);
  if (!canvas || typeof Chart === "undefined") return;
  if (charts[id]) {
    charts[id].data.datasets[0].data = values;
    charts[id].update();
    return;
  }
  charts[id] = new Chart(canvas, {
    type,
    data: {
      labels: stationNames,
      datasets: [{ label, data: values, backgroundColor: color, borderColor: color, borderWidth: 2, borderRadius: 7, tension: .35 }]
    },
    options: {
      responsive: true, maintainAspectRatio: false,
      plugins: { legend: { labels: { color: "#edf3ff" } } },
      scales: {
        x: { ticks: { color: "#9aabc4" }, grid: { color: "rgba(154,171,196,.12)" } },
        y: { beginAtZero: true, ticks: { color: "#9aabc4" }, grid: { color: "rgba(154,171,196,.12)" } }
      }
    }
  });
}
function averageWait(stations) {
  const vals = stationNames.map(n => Number(stations?.[n]?.average_waiting_time || 0));
  return vals.length ? vals.reduce((a,b) => a+b, 0) / vals.length : 0;
}
function renderTable(stations) {
  const body = $("stationPerformanceBody");
  if (!body) return;
  body.innerHTML = stationNames.map(name => {
    const s = stations?.[name] || {};
    return `<tr><td>${name}</td><td>${s.employees ?? 0}</td><td>${s.students_served ?? 0}</td><td>${Number(s.average_waiting_time || 0).toFixed(2)} min</td><td>${s.max_queue_length ?? 0}</td><td>${Number(s.employee_utilization || 0).toFixed(2)}%</td></tr>`;
  }).join("");
}
function recommendations(stations) {
  const list = $("recommendationsList");
  if (!list) return;
  const ranked = stationNames.map(name => ({name, ...(stations?.[name] || {})}))
    .sort((a,b) => Number(b.average_waiting_time || 0) - Number(a.average_waiting_time || 0));
  const busiest = ranked[0];
  if ($("busiestStation")) $("busiestStation").textContent =
    busiest ? `${busiest.name} — average wait ${Number(busiest.average_waiting_time || 0).toFixed(2)} minutes, max queue ${busiest.max_queue_length || 0}` : "No data available";
  const tips = [];
  if (busiest && Number(busiest.average_waiting_time || 0) > 1)
    tips.push(`Consider adding an employee to ${busiest.name} to reduce waiting time.`);
  for (const name of stationNames) {
    const s = stations?.[name] || {};
    if (Number(s.employee_utilization || 0) > 85) tips.push(`${name} employee utilization is high (${s.employee_utilization}%). Consider increasing staffing.`);
    if (Number(s.max_queue_length || 0) >= 5) tips.push(`${name} reached a queue of ${s.max_queue_length}; review its service capacity.`);
  }
  if (!tips.length) tips.push("Current station capacity appears sufficient for this run.");
  list.innerHTML = tips.map(t => `<li>${t}</li>`).join("");
}
function renderComparison(current) {
  const body = $("comparisonTableBody");
  if (!body || !baseline || !current) return;
  const metrics = [
    ["Average waiting time", "average_waiting_time", "lower"],
    ["Maximum queue", "max_queue_length", "lower"],
    ["Employee utilization", "employee_utilization", "lower"]
  ];
  const rows = [];
  for (const station of stationNames) {
    for (const [label, key, direction] of metrics) {
      const before = Number(baseline.stations?.[station]?.[key] || 0);
      const after = Number(current.stations?.[station]?.[key] || 0);
      const improvement = before === 0 ? (after === 0 ? "0%" : "N/A") :
        `${(((before-after)/before)*100).toFixed(1)}%`;
      rows.push(`<tr><td>${station} — ${label}</td><td>${before.toFixed(2)}</td><td>${after.toFixed(2)}</td><td>${improvement}</td></tr>`);
    }
  }
  body.innerHTML = rows.join("");
}
function render(data) {
  latest = data;
  const stations = data.stations || {};
  const totalEmployees = stationNames.reduce((sum, name) => sum + Number(stations[name]?.employees || 0), 0);
  const wait = averageWait(stations);
  const total = Number(data.total_students || 0);
  const completed = Number(data.completed_students || 0);
  const rate = total ? completed / total * 100 : 0;

  if ($("totalStudents")) $("totalStudents").textContent = total;
  if ($("totalEmployees")) $("totalEmployees").textContent = totalEmployees;
  if ($("completedStudents")) $("completedStudents").textContent = completed;
  if ($("averageWaiting")) $("averageWaiting").textContent = wait.toFixed(2);
  if ($("reportTotal")) $("reportTotal").textContent = total;
  if ($("reportCompleted")) $("reportCompleted").textContent = completed;
  if ($("completionRate")) $("completionRate").textContent = rate.toFixed(1) + "%";
  if ($("reportWaiting")) $("reportWaiting").textContent = wait.toFixed(2);
  if ($("reportTime")) $("reportTime").textContent = Number(data.simulation_time || 0).toFixed(2);
  for (const name of stationNames) {
    const id = stationIds[name];
    if ($(id + "Display")) $(id + "Display").textContent = stations[name]?.employees ?? 0;
  }
  setStatus(data.status || "Ready");
  renderTable(stations);
  recommendations(stations);

  makeChart("stationsChart", "Students served", stationNames.map(n => stations[n]?.students_served || 0), "#3978f6");
  makeChart("waitingChart", "Average waiting time (minutes)", stationNames.map(n => stations[n]?.average_waiting_time || 0), "#32c5df");
  makeChart("utilizationChart", "Employee utilization (%)", stationNames.map(n => stations[n]?.employee_utilization || 0), "#28c995");
  if (baseline) renderComparison(data);
}
async function refresh() {
  try {
    const data = await request("/simulation/status");
    render(data);
    if (data.status === "Completed" || data.status === "Error") {
      if (poller) { clearInterval(poller); poller = null; }
    }
  } catch (error) {
    console.error(error);
    if ($("simulationStatus")) $("simulationStatus").textContent = "Connection error";
  }
}
function beginPolling() {
  if (poller) clearInterval(poller);
  refresh();
  poller = setInterval(refresh, 700);
}
function showError(error) {
  alert(error?.message || String(error));
}
$("startButton")?.addEventListener("click", async () => {
  try {
    await request("/simulation/start", {method:"POST", body:JSON.stringify(configFromForm())});
    setStatus("Running");
    beginPolling();
  } catch (e) { showError(e); }
});
$("pauseButton")?.addEventListener("click", async () => {
  try { await request("/simulation/pause", {method:"POST"}); await refresh(); }
  catch (e) { showError(e); }
});
$("resetButton")?.addEventListener("click", async () => {
  try {
    await request("/simulation/reset", {method:"POST"});
    if (poller) { clearInterval(poller); poller = null; }
    baseline = null;
    if ($("baselineStatus")) $("baselineStatus").textContent = "No baseline saved yet.";
    if ($("compareResultsButton")) $("compareResultsButton").disabled = true;
    await refresh();
  } catch (e) { showError(e); }
});
$("saveBaselineButton")?.addEventListener("click", () => {
  if (!latest || latest.status !== "Completed") {
    alert("Complete a simulation before saving its results as a baseline.");
    return;
  }
  baseline = JSON.parse(JSON.stringify(latest));
  if ($("baselineStatus")) $("baselineStatus").textContent = "Baseline saved. Change staffing and run another simulation.";
  if ($("compareResultsButton")) $("compareResultsButton").disabled = false;
});
$("compareResultsButton")?.addEventListener("click", () => {
  if (!baseline || !latest) return;
  renderComparison(latest);
});
$("downloadReportButton")?.addEventListener("click", () => {
  if (!latest) { alert("Run the simulation first."); return; }
  const report = {
    project: "SMART REG - University Registration Simulator",
    generated_at: new Date().toISOString(),
    status: latest.status,
    total_students: latest.total_students,
    completed_students: latest.completed_students,
    completion_rate: latest.total_students ? Number((latest.completed_students/latest.total_students*100).toFixed(2)) : 0,
    simulation_time: latest.simulation_time,
    stations: latest.stations,
    baseline_comparison: baseline ? {baseline: baseline.stations, current: latest.stations} : null
  };
  const blob = new Blob([JSON.stringify(report, null, 2)], {type:"application/json"});
  const url = URL.createObjectURL(blob);
  const a = document.createElement("a");
  a.href = url; a.download = "SMART_REG_Simulation_Report.json"; a.click();
  URL.revokeObjectURL(url);
});
["studentCount","arrivalInterval","receptionEmployees","registrationEmployees","paymentEmployees","confirmationEmployees"].forEach(id => {
  $(id)?.addEventListener("change", () => {
    const c = configFromForm();
    if ($("receptionDisplay")) $("receptionDisplay").textContent = c.reception_employees;
    if ($("registrationDisplay")) $("registrationDisplay").textContent = c.registration_employees;
    if ($("paymentDisplay")) $("paymentDisplay").textContent = c.payment_employees;
    if ($("confirmationDisplay")) $("confirmationDisplay").textContent = c.confirmation_employees;
  });
});
refresh();
})();