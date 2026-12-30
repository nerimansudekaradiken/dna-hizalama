// Sayfanın davranışı: bölümler arası geçiş, formlar ve sonuçların gösterilmesi.

import { align, analyze, getHistory } from "./api.js";
import { MatrixView, element } from "./matrix-view.js";
import { alignmentColumns, removeGaps } from "./matrix.js";

const VIEWS = ["hizalama", "analiz", "gecmis"];
const SLOW_RESPONSE_MS = 4000;

const byId = (id) => document.getElementById(id);
const alignForm = byId("align-form");
const analyzeForm = byId("analyze-form");
const matrixView = new MatrixView(byId("matrix"), byId("explanation"));

// --- Bölümler ---

function showCurrentView() {
  const hash = location.hash.slice(1);
  const current = VIEWS.includes(hash) ? hash : VIEWS[0];
  for (const name of VIEWS) {
    byId(`view-${name}`).hidden = name !== current;
    const link = document.querySelector(`nav a[href="#${name}"]`);
    if (name === current) link.setAttribute("aria-current", "page");
    else link.removeAttribute("aria-current");
  }
  if (current === "gecmis") loadHistory();
}

// --- Formlar ---

/** İstek sürerken düğmeyi kapatır, hatayı formun içinde gösterir. */
async function submit(form, send, show) {
  const button = form.querySelector("button[type=submit]");
  const status = form.querySelector(".status");
  if (button.disabled) return;

  button.disabled = true;
  status.className = "status";
  status.textContent = "Hesaplanıyor…";
  const slowTimer = setTimeout(() => {
    status.textContent = "Sunucu uykudan uyanıyor olabilir; bu 30-60 saniye sürebilir.";
  }, SLOW_RESPONSE_MS);

  try {
    show(await send());
    status.textContent = "";
  } catch (error) {
    status.className = "status error";
    status.textContent = error.message;
    form.nextElementSibling.hidden = true;
  } finally {
    clearTimeout(slowTimer);
    button.disabled = false;
  }
}

function readAlignForm() {
  const { seq1, seq2, match, mismatch, gap } = alignForm.elements;
  return {
    seq1: seq1.value,
    seq2: seq2.value,
    match: Number(match.value),
    mismatch: Number(mismatch.value),
    gap: Number(gap.value),
  };
}

function submitAlign() {
  const input = readAlignForm();
  return submit(alignForm, () => align(input), (result) => showAlignment(input, result));
}

function submitAnalyze() {
  const sequence = analyzeForm.elements.sequence.value;
  return submit(analyzeForm, () => analyze(sequence), showAnalysis);
}

// --- Sonuçlar ---

function showAlignment(scores, result) {
  byId("score").textContent = result.score;
  byId("identity").textContent = formatPercent(result.identity_percent);
  byId("aligned-text").textContent =
    `1. dizi: ${result.aligned1}. 2. dizi: ${result.aligned2}.`;

  const symbols = { match: "|", mismatch: "·", gap: " " };
  byId("alignment").replaceChildren(
    ...alignmentColumns(result.aligned1, result.aligned2).map(({ top, bottom, kind }) => {
      const column = element("span", `pair ${kind}`);
      column.append(
        element("span", "", top),
        element("span", "symbol", symbols[kind]),
        element("span", "", bottom),
      );
      return column;
    }),
  );
  byId("align-result").hidden = false;
  // Görünen alanın boyutu ölçüldüğü için matris, bölüm açıldıktan sonra çizilir.
  matrixView.show({
    matrix: result.matrix,
    path: result.path,
    seq1: removeGaps(result.aligned1),
    seq2: removeGaps(result.aligned2),
    scores,
  });
}

function showAnalysis(result) {
  byId("length").textContent = `${result.length} baz`;
  byId("gc").textContent = formatPercent(result.gc_percent);
  byId("reverse-complement").textContent = result.reverse_complement;
  byId("protein").textContent = result.protein || "Çeviri için en az 3 baz gerekir.";
  byId("analyze-result").hidden = false;
}

function formatPercent(value) {
  return `%${value.toLocaleString("tr-TR", { maximumFractionDigits: 2 })}`;
}

// --- Geçmiş ---

async function loadHistory() {
  const status = byId("history-status");
  const list = byId("history-list");
  status.className = "status";
  status.textContent = "Yükleniyor…";
  try {
    const items = await getHistory();
    list.replaceChildren(...items.map(createHistoryItem));
    status.textContent = items.length
      ? ""
      : "Henüz kayıt yok. Bir hizalama veya dizi analizi yaptığınızda burada görünür.";
  } catch (error) {
    list.replaceChildren();
    status.className = "status error";
    status.textContent = error.message;
  }
}

function createHistoryItem({ kind, input, result, created_at: createdAt }) {
  const isAlign = kind === "align";
  const summary = isAlign
    ? `Skor ${result.score}, benzerlik ${formatPercent(result.identity_percent)}`
    : `${result.length} baz, GC oranı ${formatPercent(result.gc_percent)}`;
  const time = element("time", "", new Date(createdAt).toLocaleString("tr-TR", {
    dateStyle: "medium",
    timeStyle: "short",
  }));
  time.dateTime = createdAt;

  const button = element("button", "secondary", isAlign ? "Yeniden hizala" : "Yeniden analiz et");
  button.type = "button";
  button.addEventListener("click", () => reopen(isAlign, input));

  const details = element("div", "history-details");
  const sequences = isAlign ? [input.seq1, input.seq2] : [input.sequence];
  details.append(
    element("h3", "", isAlign ? "Hizalama" : "Dizi analizi"),
    ...sequences.map((sequence) => element("p", "history-sequence", sequence)),
    element("p", "history-summary", summary),
    time,
  );
  const item = element("li");
  item.append(details, button);
  return item;
}

/** Kaydın girdilerini forma yazar ve yeniden hesaplar; matris geçmişte saklanmaz. */
function reopen(isAlign, input) {
  const form = isAlign ? alignForm : analyzeForm;
  for (const [name, value] of Object.entries(input)) form.elements[name].value = value;
  location.hash = isAlign ? "hizalama" : "analiz";
  showCurrentView();
  if (isAlign) submitAlign();
  else submitAnalyze();
}

// --- Başlangıç ---

alignForm.addEventListener("submit", (event) => {
  event.preventDefault();
  submitAlign();
});
// Hatalı puan kapalı bölümde kalırsa tarayıcı uyarıyı gösteremez; bölüm açılır.
byId("score-settings").addEventListener("invalid", () => {
  byId("score-settings").open = true;
}, true);
analyzeForm.addEventListener("submit", (event) => {
  event.preventDefault();
  submitAnalyze();
});
window.addEventListener("hashchange", showCurrentView);
showCurrentView();
