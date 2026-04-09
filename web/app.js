const statusEl = document.querySelector("#status");
const statusChipEl = document.querySelector("#status-chip");
const metricFilesEl = document.querySelector("#metric-files");
const metricChunksEl = document.querySelector("#metric-chunks");
const composerContextEl = document.querySelector("#composer-context");
const messagesEl = document.querySelector("#messages");
const formEl = document.querySelector("#chat-form");
const questionEl = document.querySelector("#question");

const COPY = {
  notBuilt: "\u672a\u5efa\u5e93",
  samples: "\u6837\u4f8b\u77e5\u8bc6\u5e93",
  docs: "\u672c\u5730\u6587\u6863\u5e93",
  requestFailed: "\u8bf7\u6c42\u5931\u8d25",
  promptReady: "\u53ef\u5148\u91cd\u5efa\u77e5\u8bc6\u5e93\uff0c\u518d\u63d0\u51fa\u5177\u4f53\u95ee\u9898\u3002",
  contextReady: (files, chunks) =>
    `\u5f53\u524d\u5df2\u7d22\u5f15 ${files} \u4e2a\u6587\u4ef6\uff0c\u751f\u6210 ${chunks} \u4e2a chunk\u3002`,
  building: "\u6b63\u5728\u91cd\u5efa\u77e5\u8bc6\u5e93\uff0c\u8bf7\u7a0d\u5019\u2026\u2026",
  buildDone: "\u5efa\u5e93\u5b8c\u6210\uff0c\u53ef\u4ee5\u5f00\u59cb\u63d0\u95ee\u3002",
  buildSkipped: (count) => `\u5efa\u5e93\u5b8c\u6210\uff0c\u8df3\u8fc7 ${count} \u4e2a\u4e0d\u652f\u6301\u7684\u6587\u4ef6\u3002`,
  buildFailed: "\u5efa\u5e93\u5931\u8d25\uff0c\u8bf7\u68c0\u67e5\u670d\u52a1\u72b6\u6001\u540e\u91cd\u8bd5\u3002",
  assistant: "\u7cfb\u7edf\u56de\u7b54",
  user: "\u4f60\u7684\u95ee\u9898",
  noEvidenceTitle: "\u672a\u627e\u5230\u8db3\u591f\u8bc1\u636e",
  noEvidenceBody:
    "\u5f53\u524d\u56de\u7b54\u6ca1\u6709\u9644\u5e26\u53ef\u5f15\u7528\u7247\u6bb5\uff0c\u53ef\u80fd\u662f\u77e5\u8bc6\u5e93\u672a\u547d\u4e2d\u6216\u8bc1\u636e\u4e0d\u8db3\u3002",
  showSources: "\u67e5\u770b\u5168\u90e8\u6765\u6e90",
  hideSources: "\u6536\u8d77\u6765\u6e90",
  asking: "\u6b63\u5728\u68c0\u7d22\u6587\u672c\u5e76\u7ec4\u7ec7\u56de\u7b54\u2026\u2026",
  askDone: "\u56de\u7b54\u5df2\u751f\u6210\u3002\u53ef\u7ee7\u7eed\u8ffd\u95ee\uff0c\u6216\u6839\u636e\u5f15\u7528\u7247\u6bb5\u56de\u770b\u539f\u6587\u3002",
  askFailed: "\u672c\u6b21\u8bf7\u6c42\u672a\u6210\u529f\uff0c\u53ef\u8c03\u6574\u95ee\u9898\u540e\u91cd\u8bd5\u3002",
  networkFailed: "\u7f51\u7edc\u5f02\u5e38\uff0c\u672a\u80fd\u5b8c\u6210\u672c\u6b21\u95ee\u7b54\u3002",
  networkMessage: "\u7f51\u7edc\u8bf7\u6c42\u5931\u8d25\uff0c\u8bf7\u68c0\u67e5\u670d\u52a1\u662f\u5426\u4ecd\u5728\u8fd0\u884c\u3002",
  emptyStatus: "\u5c1a\u672a\u5efa\u7acb\u77e5\u8bc6\u5e93\u3002",
  restoredStatus: (files, chunks) =>
    `\u5df2\u68c0\u6d4b\u5230\u73b0\u6709\u7d22\u5f15\uff1a${files} \u4e2a\u6587\u4ef6\uff0c${chunks} \u4e2a chunk\u3002`,
  restoredMode: "\u5df2\u6709\u7d22\u5f15",
};

let lastBuild = {
  indexedFiles: null,
  chunkCount: null,
  modeLabel: COPY.notBuilt,
};

function updateKnowledgeMetrics({ indexedFiles, chunkCount, modeLabel, statusText }) {
  lastBuild = { indexedFiles, chunkCount, modeLabel };
  metricFilesEl.textContent = indexedFiles ?? "-";
  metricChunksEl.textContent = chunkCount ?? "-";
  statusChipEl.textContent = modeLabel;
  statusEl.textContent = statusText;
  composerContextEl.textContent =
    indexedFiles && chunkCount ? COPY.contextReady(indexedFiles, chunkCount) : COPY.promptReady;
}

function escapeHtml(text) {
  return String(text)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#39;");
}

function renderEvidence(citations) {
  if (!citations.length) {
    return `
      <section class="evidence-block">
        <div class="evidence-card">
          <strong>${COPY.noEvidenceTitle}</strong>
          <p>${COPY.noEvidenceBody}</p>
        </div>
      </section>
    `;
  }

  const preview = citations.slice(0, 2);
  const hidden = citations.slice(2);
  const previewHtml = preview
    .map(
      (item) => `
        <article class="evidence-card">
          <strong>${escapeHtml(item.filename)}</strong>
          <p>${escapeHtml(item.excerpt)}</p>
        </article>
      `,
    )
    .join("");

  if (!hidden.length) {
    return `<section class="evidence-block"><div class="evidence-grid">${previewHtml}</div></section>`;
  }

  const hiddenHtml = hidden
    .map(
      (item) => `
        <article class="evidence-card">
          <strong>${escapeHtml(item.filename)}</strong>
          <p>${escapeHtml(item.excerpt)}</p>
        </article>
      `,
    )
    .join("");

  const detailId = `evidence-${crypto.randomUUID()}`;
  return `
    <section class="evidence-block">
      <div class="evidence-grid">${previewHtml}</div>
      <button class="evidence-toggle" type="button" data-target="${detailId}">${COPY.showSources}</button>
      <div id="${detailId}" class="evidence-grid is-hidden">${hiddenHtml}</div>
    </section>
  `;
}

function appendMessage(role, body, citations = []) {
  const wrapper = document.createElement("article");
  wrapper.className = `message ${role}`;
  const roleLabel = role === "user" ? COPY.user : COPY.assistant;
  wrapper.innerHTML = `
    <div class="message-meta">${roleLabel}</div>
    <div class="message-body">${escapeHtml(body)}</div>
    ${role === "assistant" ? renderEvidence(citations) : ""}
  `;
  messagesEl.appendChild(wrapper);
  wrapper.scrollIntoView({ block: "end", behavior: "smooth" });
}

async function loadInitialStatus() {
  try {
    const response = await fetch("/api/health/status");
    const data = await response.json();
    if (!response.ok || !data.ready) {
      updateKnowledgeMetrics({
        indexedFiles: 0,
        chunkCount: 0,
        modeLabel: COPY.notBuilt,
        statusText: COPY.emptyStatus,
      });
      return;
    }

    updateKnowledgeMetrics({
      indexedFiles: data.indexed_files,
      chunkCount: data.chunk_count,
      modeLabel: COPY.restoredMode,
      statusText: COPY.restoredStatus(data.indexed_files, data.chunk_count),
    });
  } catch {
    updateKnowledgeMetrics({
      indexedFiles: lastBuild.indexedFiles,
      chunkCount: lastBuild.chunkCount,
      modeLabel: COPY.requestFailed,
      statusText: COPY.buildFailed,
    });
  }
}

async function ingest(useSamples) {
  const modeLabel = useSamples ? COPY.samples : COPY.docs;
  updateKnowledgeMetrics({
    indexedFiles: lastBuild.indexedFiles,
    chunkCount: lastBuild.chunkCount,
    modeLabel,
    statusText: COPY.building,
  });

  try {
    const response = await fetch("/api/ingest", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ use_samples: useSamples }),
    });
    const data = await response.json();
    updateKnowledgeMetrics({
      indexedFiles: data.indexed_files,
      chunkCount: data.chunk_count,
      modeLabel,
      statusText: data.skipped_files.length > 0 ? COPY.buildSkipped(data.skipped_files.length) : COPY.buildDone,
    });
  } catch {
    updateKnowledgeMetrics({
      indexedFiles: lastBuild.indexedFiles,
      chunkCount: lastBuild.chunkCount,
      modeLabel: COPY.requestFailed,
      statusText: COPY.buildFailed,
    });
  }
}

async function askQuestion(question) {
  appendMessage("user", question);
  composerContextEl.textContent = COPY.asking;

  try {
    const response = await fetch("/api/chat", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ question }),
    });
    const data = await response.json();

    if (!response.ok) {
      appendMessage("assistant", data.detail || COPY.askFailed, []);
      composerContextEl.textContent = COPY.askFailed;
      return;
    }

    appendMessage("assistant", data.answer, data.citations || []);
    composerContextEl.textContent = COPY.askDone;
  } catch {
    appendMessage("assistant", COPY.networkMessage, []);
    composerContextEl.textContent = COPY.networkFailed;
  }
}

messagesEl.addEventListener("click", (event) => {
  const button = event.target.closest(".evidence-toggle");
  if (!button) {
    return;
  }
  const detail = document.getElementById(button.dataset.target);
  if (!detail) {
    return;
  }
  const isHidden = detail.classList.toggle("is-hidden");
  button.textContent = isHidden ? COPY.showSources : COPY.hideSources;
});

document.querySelector("#use-samples").addEventListener("click", () => ingest(true));
document.querySelector("#use-docs").addEventListener("click", () => ingest(false));

formEl.addEventListener("submit", async (event) => {
  event.preventDefault();
  const question = questionEl.value.trim();
  if (!question) {
    return;
  }
  questionEl.value = "";
  await askQuestion(question);
});

loadInitialStatus();
