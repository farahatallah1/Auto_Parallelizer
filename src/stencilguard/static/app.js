const state = {
  scenarios: [],
  active: null,
  analysis: null
};

const els = {
  scenarioList: document.querySelector("#scenarioList"),
  sourceEditor: document.querySelector("#sourceEditor"),
  generatedCode: document.querySelector("#generatedCode"),
  decisionList: document.querySelector("#decisionList"),
  loopCount: document.querySelector("#loopCount"),
  acceptedCount: document.querySelector("#acceptedCount"),
  statusPill: document.querySelector("#statusPill"),
  baselineTime: document.querySelector("#baselineTime"),
  parallelTime: document.querySelector("#parallelTime"),
  speedupValue: document.querySelector("#speedupValue"),
  logOutput: document.querySelector("#logOutput"),
  analyzeButton: document.querySelector("#analyzeButton"),
  runButton: document.querySelector("#runButton"),
  resetButton: document.querySelector("#resetButton"),
  copyButton: document.querySelector("#copyButton"),
  lineNumbers: document.querySelector("#lineNumbers")
};

function escapeHtml(value) {
  return value.replace(/[&<>"']/g, item => ({
    "&": "&amp;",
    "<": "&lt;",
    ">": "&gt;",
    "\"": "&quot;",
    "'": "&#039;"
  }[item]));
}

function setLog(lines) {
  els.logOutput.textContent = Array.isArray(lines) ? lines.join("\n") : lines;
}

function renderScenarios() {
  els.scenarioList.innerHTML = state.scenarios.map(item => `
    <div class="scenario-btn text-on-surface-variant hover:text-on-surface hover:bg-surface-container-high flex items-center gap-3 px-4 py-3 rounded-md transition-all duration-150 cursor-pointer ${state.active && state.active.id === item.id ? 'text-secondary border-r-2 border-secondary bg-secondary/5' : ''}" data-id="${item.id}">
      <span class="material-symbols-outlined text-[20px]">code</span>
      <div class="flex-1 min-w-0">
        <div class="font-label-caps text-label-caps truncate">${escapeHtml(item.title)}</div>
        <div class="text-[10px] text-on-surface-variant/70 truncate">${escapeHtml(item.pattern)}</div>
      </div>
    </div>
  `).join("");
}

function loadScenario(id) {
  const item = state.scenarios.find(entry => entry.id === id);
  if (!item) return;
  state.active = item;
  state.analysis = null;
  els.sourceEditor.value = item.source;
  els.generatedCode.textContent = "";
  els.decisionList.innerHTML = "";
  els.statusPill.textContent = "idle";
  els.loopCount.textContent = "0";
  els.acceptedCount.textContent = "0";
  resetResults();
  setLog(item.reason);
  renderScenarios();
  updateLineNumbers();
}

function resetResults() {
  els.baselineTime.textContent = "--";
  els.parallelTime.textContent = "--";
  els.speedupValue.textContent = "--";
}

function updateLineNumbers() {
  const lines = (els.sourceEditor.value || '').split('\n').length;
  els.lineNumbers.innerHTML = Array.from({length: Math.max(lines, 20)}, (_, i) => 
    `<span>${i + 1}</span>`
  ).join('');
}

function renderAnalysis(data) {
  state.analysis = data;
  const decisions = data.decisions || [];
  const accepted = decisions.filter(item => item.status === "safe").length;
  els.loopCount.textContent = decisions.length;
  els.acceptedCount.textContent = accepted;
  els.statusPill.textContent = data.status;
  els.generatedCode.textContent = data.transformed_code || "";
  els.decisionList.innerHTML = decisions.map(item => `
    <div class="p-2 rounded border ${item.status === 'safe' ? 'border-secondary/50 bg-secondary/5' : 'border-error/50 bg-error/5'}">
      <div class="text-[10px] font-label-caps ${item.status === 'safe' ? 'text-secondary' : 'text-error'}">${escapeHtml(item.pattern)}</div>
      <div class="text-[10px] text-on-surface-variant">Line ${item.line}</div>
      ${item.pragma ? `<div class="text-[9px] text-on-surface-variant/60 font-code-sm mt-1">${escapeHtml(item.pragma)}</div>` : ''}
    </div>
  `).join("") || `<div class="p-2 rounded border border-error/50 bg-error/5"><div class="text-[10px] text-error">No supported loop pattern found.</div></div>`;
  setLog([...(data.summary || []), ...(data.warnings || [])]);
}

async function analyze() {
  resetResults();
  setLog("Analyzing loop dependences...");
  const response = await fetch("/api/analyze", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({source: els.sourceEditor.value})
  });
  renderAnalysis(await response.json());
}

async function run() {
  resetResults();
  setLog("Compiling baseline and generated OpenMP binaries...");
  const response = await fetch("/api/run", {
    method: "POST",
    headers: {"Content-Type": "application/json"},
    body: JSON.stringify({
      source: els.sourceEditor.value,
      args: state.active ? state.active.args : []
    })
  });
  const data = await response.json();
  if (!response.ok || data.status === "error") {
    setLog(data.message || "Run failed.");
    return;
  }
  renderAnalysis(data.analysis);
  if (data.status === "blocked") {
    setLog(data.logs || ["Blocked by analyzer."]);
    return;
  }
  els.baselineTime.textContent = `${Number(data.baseline.reported_time).toFixed(4)} s`;
  els.parallelTime.textContent = `${Number(data.parallel.reported_time).toFixed(4)} s`;
  els.speedupValue.textContent = `${Number(data.speedup).toFixed(2)}x`;
  setLog([
    ...data.logs,
    "",
    "Baseline output:",
    data.baseline.stdout.trim(),
    "",
    "OpenMP output:",
    data.parallel.stdout.trim()
  ]);
}

async function boot() {
  const response = await fetch("/api/scenarios");
  const data = await response.json();
  state.scenarios = data.scenarios;
  renderScenarios();
  loadScenario(state.scenarios[0].id);
}

els.scenarioList.addEventListener("click", event => {
  const btn = event.target.closest("[data-id]");
  if (btn) loadScenario(btn.dataset.id);
});

els.sourceEditor.addEventListener("input", () => {
  if (els.lineNumbers) updateLineNumbers();
});

els.analyzeButton.addEventListener("click", analyze);
els.runButton.addEventListener("click", run);
els.resetButton.addEventListener("click", () => state.active && loadScenario(state.active.id));
els.copyButton.addEventListener("click", async () => {
  await navigator.clipboard.writeText(els.generatedCode.textContent);
  setLog("Generated OpenMP code copied to clipboard!");
});

boot();
if (els.lineNumbers) updateLineNumbers();
