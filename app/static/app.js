/* AI Act Navigator front end: plain JS, no build step. */
(() => {
  "use strict";

  const MIN_CHARS = 30, MAX_CHARS = 2000, MAX_BYTES = 20 * 1024, MAX_WORDS = 2000;
  const CLIENT_TIMEOUT_MS = 75000;

  // ---- interface texts (the UI follows the language chosen for the description) ----
  const T = {
    en: {
      skip: "Skip to content", barNote: "Regulation (EU) 2024/1689",
      h1: "Check an AI system against the AI Act",
      lead: "Describe the system and get an assessment of prohibited practices, high-risk categories and transparency duties, each finding cited to the regulation text.",
      langLegend: "Language of your description",
      langHint: "This choice sets the articles, the prompt and the language of the answer.",
      modeLegend: "How to provide it", modeTyped: "Type it in", modeUpload: "Upload a .txt file",
      descLabel: "Description of the AI system", examplesLabel: "Try an example",
      dropTitle: "Drop a .txt file here", chooseFile: "Choose file",
      fileHelp: "Plain text, UTF-8, up to 20 KB or about 2,000 words.",
      removeFile: "Choose another file", previewLabel: "Text that will be assessed",
      assess: "Assess", cancel: "Cancel", retry: "Try again",
      privacy: "Do not enter confidential or personal data. Your description is sent to third-party AI providers, some outside the EU. This site does not store it.",
      scopeH: "What it checks", scope1: "Prohibited practices", scope1r: "Article 5",
      scope2: "High-risk categories", scope2r: "Annex III, Article 6(2) and (3)",
      scope3: "Transparency duties", scope3r: "Article 50",
      scopeOut: "Not covered: the Annex I product-safety route, requirements for high-risk systems, general-purpose AI models, penalties, application dates and national law.",
      footSource: (v) => `Source: Regulation (EU) 2024/1689, consolidated text as of ${v}.`,
      footNote: "Informational only, not legal advice.",
      charsCount: (n) => `${n} characters`,
      tooShort: `Please describe the system in at least ${MIN_CHARS} characters.`,
      tooLong: `The description is too long (at most ${MAX_CHARS} characters).`,
      badType: "Only .txt files are accepted.", emptyFile: "The file is empty.",
      tooBig: "The file is too large (at most 20 KB).", tooManyWords: "The file has too many words (at most 2,000).",
      notUtf8: "The file is not valid UTF-8 text.", fileTooShort: `The file text is too short (at least ${MIN_CHARS} characters).`,
      loading: "Analysing against Articles 5, 6, 50 and Annex III…",
      cancelled: "The assessment was cancelled. Your input is kept.",
      unexpected: "Something went wrong. Your input is kept.", requestId: (id) => `Request id: ${id}`,
      network: "The server could not be reached. Your input is kept.",
      timeout: "The assessment took too long. Your input is kept.",
      resultLabel: "Assessment result", verdictLabel: "Verdict",
      verdict: { PROHIBITED: "Prohibited practice", HIGH_RISK: "High-risk", TRANSPARENCY_ONLY: "Transparency obligations only", NO_FINDING_IN_SCOPE: "No finding in scope", UNCLEAR: "Unclear" },
      areas: { prohibited: ["Prohibited practices", "Article 5"], high_risk: ["High-risk", "Annex III, Article 6(2) and (3)"], transparency: ["Transparency", "Article 50"] },
      status: { applies: "Applies", may_apply: "May apply", does_not_apply: "Does not apply" },
      noCites: "No provision cited.", showText: "Show provision text", hideText: "Hide provision text",
      missingH: "Missing information", backup: "This answer came from a backup model because the main model was unavailable.",
      disclaimer: (v) => `This is informational and not legal advice. It is based on the text of Regulation (EU) 2024/1689 consolidated as of ${v}.`,
      another: "Assess another system", edit: "Edit description",
      done: (v) => `Assessment ready. Verdict: ${v}.`, working: "Assessment in progress.",
      examples: [
        "A hospital uses an AI model to rank patients in the emergency department by urgency, based on their symptoms.",
        "A mobile game has an AI character that chats with players and never tells them it is not a person.",
        "A police department uses AI to predict which people will commit a crime, based only on their personality profile.",
        "An insurer uses a model to set life insurance premiums from customers' health data."
      ]
    },
    hu: {
      skip: "Ugrás a tartalomra", barNote: "(EU) 2024/1689 rendelet",
      h1: "MI-rendszer vizsgálata az MI-rendelet alapján",
      lead: "Írja le a rendszert, és kapjon értékelést a tiltott gyakorlatokról, a nagy kockázatú kategóriákról és az átláthatósági kötelezettségekről, minden megállapítás a rendelet szövegére hivatkozva.",
      langLegend: "A leírás nyelve",
      langHint: "Ez a választás határozza meg a felhasznált cikkeket, az utasítást és a válasz nyelvét.",
      modeLegend: "Megadás módja", modeTyped: "Beírom", modeUpload: ".txt fájl feltöltése",
      descLabel: "Az MI-rendszer leírása", examplesLabel: "Példák",
      dropTitle: "Húzzon ide egy .txt fájlt", chooseFile: "Fájl kiválasztása",
      fileHelp: "Egyszerű szöveg, UTF-8, legfeljebb 20 KB vagy körülbelül 2000 szó.",
      removeFile: "Másik fájl választása", previewLabel: "Az értékelendő szöveg",
      assess: "Értékelés", cancel: "Mégse", retry: "Újra",
      privacy: "Ne adjon meg bizalmas vagy személyes adatot. A leírást harmadik fél MI-szolgáltatóihoz küldjük, amelyek egy része az EU-n kívül működik. Az oldal nem tárolja.",
      scopeH: "Mit vizsgál", scope1: "Tiltott gyakorlatok", scope1r: "5. cikk",
      scope2: "Nagy kockázatú kategóriák", scope2r: "III. melléklet, 6. cikk (2) és (3) bekezdés",
      scope3: "Átláthatósági kötelezettségek", scope3r: "50. cikk",
      scopeOut: "Nem része: az I. melléklet szerinti termékbiztonsági út, a nagy kockázatú rendszerek követelményei, az általános célú MI-modellek, a szankciók, az alkalmazási időpontok és a nemzeti jog.",
      footSource: (v) => `Forrás: az (EU) 2024/1689 rendelet egységes szerkezetű szövege, ${v}-i állapot.`,
      footNote: "Kizárólag tájékoztató jellegű, nem jogi tanács.",
      charsCount: (n) => `${n} karakter`,
      tooShort: `Kérjük, legalább ${MIN_CHARS} karakterben írja le a rendszert.`,
      tooLong: `A leírás túl hosszú (legfeljebb ${MAX_CHARS} karakter).`,
      badType: "Csak .txt fájl fogadható el.", emptyFile: "A fájl üres.",
      tooBig: "A fájl túl nagy (legfeljebb 20 KB).", tooManyWords: "A fájlban túl sok a szó (legfeljebb 2000).",
      notUtf8: "A fájl nem érvényes UTF-8 szöveg.", fileTooShort: `A fájl szövege túl rövid (legalább ${MIN_CHARS} karakter).`,
      loading: "Elemzés az 5., 6., 50. cikk és a III. melléklet alapján…",
      cancelled: "Az értékelést megszakította. A bevitt adat megmaradt.",
      unexpected: "Hiba történt. A bevitt adat megmaradt.", requestId: (id) => `Kérésazonosító: ${id}`,
      network: "A szerver nem érhető el. A bevitt adat megmaradt.",
      timeout: "Az értékelés túl sokáig tartott. A bevitt adat megmaradt.",
      resultLabel: "Az értékelés eredménye", verdictLabel: "Összegzés",
      verdict: { PROHIBITED: "Tiltott gyakorlat", HIGH_RISK: "Nagy kockázatú", TRANSPARENCY_ONLY: "Csak átláthatósági kötelezettségek", NO_FINDING_IN_SCOPE: "Nincs releváns megállapítás", UNCLEAR: "Nem egyértelmű" },
      areas: { prohibited: ["Tiltott gyakorlatok", "5. cikk"], high_risk: ["Nagy kockázat", "III. melléklet, 6. cikk (2) és (3) bekezdés"], transparency: ["Átláthatóság", "50. cikk"] },
      status: { applies: "Alkalmazandó", may_apply: "Alkalmazandó lehet", does_not_apply: "Nem alkalmazandó" },
      noCites: "Nincs hivatkozott rendelkezés.", showText: "A rendelkezés szövegének mutatása", hideText: "A rendelkezés szövegének elrejtése",
      missingH: "Hiányzó információ", backup: "Ezt a választ tartalék modell adta, mert a fő modell nem volt elérhető.",
      disclaimer: (v) => `Ez tájékoztató jellegű, és nem jogi tanács. Az (EU) 2024/1689 rendelet ${v}-i egységes szerkezetű szövegén alapul.`,
      another: "Másik rendszer értékelése", edit: "Leírás szerkesztése",
      done: (v) => `Az értékelés elkészült. Összegzés: ${v}.`, working: "Az értékelés folyamatban van.",
      examples: [
        "Egy kórház MI-modellel sorolja fel sürgősségi osztályán a betegeket a tüneteik alapján sürgősségi sorrendbe.",
        "Egy mobiljátékban egy MI-karakter cseveg a játékosokkal, és sosem mondja meg, hogy nem ember.",
        "Egy rendőrség MI-vel jelzi előre, hogy kik követnek el bűncselekményt, kizárólag a személyiségprofiljuk alapján.",
        "Egy biztosító modellel állapítja meg az életbiztosítási díjakat az ügyfelek egészségügyi adatai alapján."
      ]
    }
  };

  // ---- state -----------------------------------------------------------------------
  const $ = (id) => document.getElementById(id);
  const state = { lang: "en", mode: "typed", file: null, fileText: "", fileError: "", busy: false,
                  controller: null, corpusVersion: "2026-07-27", lastResult: null };

  const el = {
    form: $("form"), desc: $("description"), count: $("count"), counter: $("counter"),
    panelTyped: $("panel-typed"), panelUpload: $("panel-upload"),
    examples: $("examples"), file: $("file"), dropzone: $("dropzone"), preview: $("preview"),
    previewText: $("preview-text"), fileName: $("file-name"), fileLen: $("file-len"),
    remove: $("remove-file"), msg: $("field-msg"), assess: $("assess"), cancel: $("cancel"),
    progress: $("progress"), progressText: $("progress-text"), error: $("error"),
    errorText: $("error-text"), errorId: $("error-id"), retry: $("retry"),
    viewInput: $("view-input"), viewResult: $("view-result"), live: $("live"),
    version: $("corpus-version"), footSource: $("foot-source"), footNote: $("foot-note"),
  };
  const t = () => T[state.lang];

  function h(tag, attrs = {}, ...kids) {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (v === false || v == null) continue;
      if (k === "class") n.className = v; else if (k === "text") n.textContent = v; else n.setAttribute(k, v === true ? "" : v);
    }
    for (const kid of kids.flat()) if (kid != null) n.append(kid);
    return n;
  }
  function svg(markup) {            // trusted, static icon markup only
    const d = document.createElement("div"); d.innerHTML = markup; return d.firstElementChild;
  }

  // ---- icons: shape carries meaning, colour never does ------------------------------
  const ICON = {
    PROHIBITED: '<svg viewBox="0 0 56 56" fill="none" stroke="currentColor" stroke-width="4" aria-hidden="true"><circle cx="28" cy="28" r="22"/><path d="M12 44 44 12"/></svg>',
    HIGH_RISK: '<svg viewBox="0 0 56 56" fill="none" stroke="currentColor" stroke-width="4" stroke-linejoin="round" aria-hidden="true"><path d="M28 6 52 49H4Z"/><path d="M28 21v14M28 41v2"/></svg>',
    TRANSPARENCY_ONLY: '<svg viewBox="0 0 56 56" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" aria-hidden="true"><circle cx="28" cy="28" r="22"/><path d="M28 25v15M28 16v1"/></svg>',
    NO_FINDING_IN_SCOPE: '<svg viewBox="0 0 56 56" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" aria-hidden="true"><circle cx="28" cy="28" r="22"/><path d="M18 28h20"/></svg>',
    UNCLEAR: '<svg viewBox="0 0 56 56" fill="none" stroke="currentColor" stroke-width="4" stroke-linecap="round" stroke-dasharray="1 0" aria-hidden="true"><circle cx="28" cy="28" r="22" stroke-dasharray="6 5"/><path d="M22 22a6 6 0 1 1 9 5c-2 1-3 2-3 5M28 39v1"/></svg>'
  };
  const STATUS_ICON = {
    applies: '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="1.5" y="1.5" width="21" height="21" rx="4" fill="currentColor"/><path d="M12 6.5v7M12 17v.5" stroke="var(--color-paper)" stroke-width="2.4" stroke-linecap="round" fill="none"/></svg>',
    may_apply: '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="1.5" y="1.5" width="21" height="21" rx="4" fill="none" stroke="currentColor" stroke-width="2" stroke-dasharray="4 3"/><path d="M9.5 9.5a2.6 2.6 0 1 1 3.6 2.4c-.8.4-1.1 1-1.1 1.8M12 17v.5" stroke="currentColor" stroke-width="2" stroke-linecap="round" fill="none"/></svg>',
    does_not_apply: '<svg viewBox="0 0 24 24" aria-hidden="true"><rect x="1.5" y="1.5" width="21" height="21" rx="4" fill="none" stroke="currentColor" stroke-width="1.5"/><path d="M7.5 12h9" stroke="currentColor" stroke-width="2" stroke-linecap="round"/></svg>'
  };
  const CHEVRON = '<svg viewBox="0 0 16 16" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="m3 6 5 5 5-5"/></svg>';

  // ---- i18n -------------------------------------------------------------------------
  function applyLang() {
    const L = t();
    document.documentElement.lang = state.lang;
    document.querySelectorAll("[data-i18n]").forEach((n) => {
      const v = L[n.dataset.i18n];
      if (typeof v === "string") n.textContent = v;
    });
    // the footer sentence is a template around the version node
    const [before, after] = L.footSource("\u0000").split("\u0000");
    el.footSource.replaceChildren(document.createTextNode(before), el.version, document.createTextNode(after));
    el.version.textContent = state.corpusVersion;
    el.footNote.textContent = L.footNote;
    document.title = state.lang === "hu" ? "MI-rendelet navigátor" : "AI Act Navigator";
    el.examples.replaceChildren(...L.examples.map((ex) => {
      const b = h("button", { type: "button", class: "example", text: ex });
      b.addEventListener("click", () => { el.desc.value = ex; onInput(); el.desc.focus(); });
      return h("li", {}, b);
    }));
    if (state.file) showFile();
    refresh();
  }

  // ---- validation -------------------------------------------------------------------
  function typedValidity() {
    const n = el.desc.value.trim().length;
    if (n === 0) return { ok: false, msg: "" };
    if (n < MIN_CHARS) return { ok: false, msg: t().tooShort };
    if (n > MAX_CHARS) return { ok: false, msg: t().tooLong };
    return { ok: true, msg: "" };
  }
  function currentValidity() {
    if (state.mode === "typed") return typedValidity();
    if (state.fileError) return { ok: false, msg: state.fileError };
    return { ok: !!state.file, msg: "" };
  }

  function showMessage(text) {
    el.msg.hidden = !text;
    el.msg.textContent = text || "";
    const typedInvalid = state.mode === "typed" && !!text;
    el.desc.setAttribute("aria-invalid", typedInvalid ? "true" : "false");
  }

  function refresh() {
    const v = currentValidity();
    const n = el.desc.value.length;
    el.count.textContent = String(n);
    el.counter.dataset.over = String(n > MAX_CHARS);
    showMessage(state.busy ? "" : v.msg);
    el.assess.disabled = state.busy || !v.ok;
    el.assess.setAttribute("aria-busy", String(state.busy));
    el.cancel.hidden = !state.busy;
    el.progress.hidden = !state.busy;
    el.progressText.textContent = state.busy ? t().loading : "";
    el.form.querySelectorAll("input, textarea, .example, #remove-file").forEach((c) => { c.disabled = state.busy; });
  }

  function onInput() { hideError(); refresh(); }

  // ---- file handling ----------------------------------------------------------------
  async function loadFile(file) {
    hideError();
    state.file = null; state.fileText = ""; state.fileError = "";
    if (!file) return refresh();
    const L = t();
    const fail = (m) => { state.fileError = m; clearFileView(); refresh(); };
    if (!/\.txt$/i.test(file.name)) return fail(L.badType);
    if (file.size === 0) return fail(L.emptyFile);
    if (file.size > MAX_BYTES) return fail(L.tooBig);
    let text;
    try { text = new TextDecoder("utf-8", { fatal: true }).decode(await file.arrayBuffer()); }
    catch { return fail(L.notUtf8); }
    text = text.replace(/^﻿/, "");
    if (!text.trim()) return fail(L.emptyFile);
    if (text.trim().split(/\s+/).length > MAX_WORDS) return fail(L.tooManyWords);
    state.file = file; state.fileText = text;
    if (text.trim().length < MIN_CHARS) state.fileError = L.fileTooShort;
    showFile();
    refresh();
  }
  function showFile() {
    if (!state.file) return;
    el.dropzone.hidden = true; el.preview.hidden = false;
    el.fileName.textContent = state.file.name;
    el.fileLen.textContent = t().charsCount(state.fileText.length);
    el.previewText.value = state.fileText;
  }
  function clearFileView() {
    el.dropzone.hidden = false; el.preview.hidden = true; el.previewText.value = "";
    el.file.value = "";
  }
  function removeFile() {
    state.file = null; state.fileText = ""; state.fileError = "";
    clearFileView(); refresh(); el.file.focus();
  }

  // ---- mode and language -----------------------------------------------------------
  function setMode(mode, push = true) {
    state.mode = mode;
    el.panelTyped.hidden = mode !== "typed";
    el.panelUpload.hidden = mode !== "upload";
    document.querySelector(`input[name="mode"][value="${mode}"]`).checked = true;
    if (push) syncUrl();
    refresh();
  }
  function setLang(lang, push = true) {
    state.lang = lang;
    document.querySelector(`input[name="language"][value="${lang}"]`).checked = true;
    if (push) syncUrl();
    applyLang();
  }
  function syncUrl() {
    try {
      const u = new URL(location.href);
      u.searchParams.set("lang", state.lang); u.searchParams.set("mode", state.mode);
      history.replaceState(null, "", u);
    } catch { /* ignore */ }
  }

  // ---- errors ----------------------------------------------------------------------
  function hideError() { el.error.hidden = true; el.errorId.hidden = true; el.retry.hidden = true; }
  function showError(text, { requestId, retry } = {}) {
    el.errorText.textContent = text;
    el.errorId.hidden = !requestId;
    if (requestId) el.errorId.textContent = t().requestId(requestId);
    el.retry.hidden = !retry;
    el.error.hidden = false;
    el.live.textContent = text;
  }

  // ---- request ---------------------------------------------------------------------
  async function submit(ev) {
    ev && ev.preventDefault();
    if (state.busy || !currentValidity().ok) return;
    hideError();
    state.busy = true; refresh();
    el.live.textContent = t().working;
    const ctrl = new AbortController();
    state.controller = ctrl;
    let timedOut = false;
    const timer = setTimeout(() => { timedOut = true; ctrl.abort(); }, CLIENT_TIMEOUT_MS);
    try {
      let res;
      if (state.mode === "typed") {
        res = await fetch("/api/assess", { method: "POST", signal: ctrl.signal,
          headers: { "Content-Type": "application/json" },
          body: JSON.stringify({ description: el.desc.value.trim(), language: state.lang }) });
      } else {
        const fd = new FormData();
        fd.append("language", state.lang);
        fd.append("file", state.file, state.file.name);
        res = await fetch("/api/assess", { method: "POST", body: fd, signal: ctrl.signal });
      }
      let body = null;
      try { body = await res.json(); } catch { /* non JSON */ }
      if (!res.ok) {
        const err = (body && body.error) || {};
        const retry = res.status === 503 || res.status >= 500;
        showError(err.message || t().unexpected, { requestId: err.request_id || res.headers.get("X-Request-ID"), retry });
      } else {
        state.lastResult = body;
        showResult(body);
      }
    } catch (e) {
      if (e.name === "AbortError") showError(timedOut ? t().timeout : t().cancelled, { retry: timedOut });
      else showError(t().network, { retry: true });
    } finally {
      clearTimeout(timer);
      state.busy = false; state.controller = null; refresh();
    }
  }

  // ---- result ----------------------------------------------------------------------
  function provisionNode(c) {
    const text = c.text;
    const q = c.quote ? text.indexOf(c.quote) : -1;
    const p = h("p", { class: "provision" });
    if (q >= 0) p.append(text.slice(0, q), h("mark", { text: c.quote }), text.slice(q + c.quote.length));
    else p.append(text);
    return p;
  }

  function citationList(cites, secName) {
    if (!cites.length) return h("p", { class: "hint", text: t().noCites });
    return h("ul", { class: "cites" }, cites.map((c, i) => {
      const pid = `prov-${secName}-${i}`;
      const btn = h("button", { type: "button", class: "cite-btn", "aria-expanded": "false", "aria-controls": pid },
        h("span", { text: c.label }), svg(CHEVRON));
      const panel = provisionNode(c); panel.id = pid; panel.hidden = true;
      panel.setAttribute("lang", state.lang);
      btn.addEventListener("click", () => {
        const open = btn.getAttribute("aria-expanded") === "true";
        btn.setAttribute("aria-expanded", String(!open)); panel.hidden = open;
        btn.title = open ? t().showText : t().hideText;
      });
      btn.title = t().showText;
      return h("li", {}, btn, panel);
    }));
  }

  function showResult(r) {
    const L = t();
    const label = L.verdict[r.verdict];
    const verdict = h("div", { class: `verdict verdict--${r.verdict.toLowerCase()}` },
      svg(ICON[r.verdict]),
      h("div", { class: "verdict-body" },
        h("p", { class: "verdict-label", text: L.verdictLabel }),
        h("h2", { id: "verdict-heading", tabindex: "-1", text: label }),
        h("p", { class: "verdict-summary", text: r.summary })));

    const ledger = h("ol", { class: "ledger", "aria-label": L.resultLabel },
      ["prohibited", "high_risk", "transparency"].map((name) => {
        const s = r.sections[name]; const [title, ref] = L.areas[name];
        return h("li", { class: "finding" },
          h("div", { class: "f-area" }, h("h3", { text: title }), h("p", { class: "f-ref", text: ref })),
          h("div", { class: `status status--${s.status}` }, svg(STATUS_ICON[s.status]), h("span", { text: L.status[s.status] })),
          h("div", { class: "f-body" }, h("p", { text: s.reasoning }), citationList(s.citations, name)));
      }));

    const parts = [verdict];
    if (r.meta && r.meta.fallback) parts.push(h("p", { class: "backup", text: L.backup }));
    parts.push(ledger);
    if (r.missing_information.length) {
      parts.push(h("section", { class: "missing", "aria-labelledby": "missing-h" },
        h("h3", { id: "missing-h", text: L.missingH }),
        h("ul", {}, r.missing_information.map((m) => h("li", { text: m })))));
    }
    parts.push(h("p", { class: "disclaimer", text: L.disclaimer(state.corpusVersion) }));
    const again = h("button", { type: "button", class: "btn btn--primary", text: L.another });
    const edit = h("button", { type: "button", class: "btn btn--quiet", text: L.edit });
    again.addEventListener("click", () => backToForm(true));
    edit.addEventListener("click", () => backToForm(false));
    parts.push(h("div", { class: "actions" }, again, edit));
    if (r.request_id) parts.push(h("p", { class: "request-note", text: L.requestId(r.request_id) }));

    el.viewResult.setAttribute("aria-label", L.resultLabel);
    el.viewResult.replaceChildren(...parts);
    el.viewInput.hidden = true; el.viewResult.hidden = false;
    window.scrollTo({ top: 0 });
    const heading = $("verdict-heading");
    heading.focus({ preventScroll: true });
    el.live.textContent = L.done(label);
  }

  function backToForm(reset) {
    if (reset) {
      el.desc.value = ""; removeFileSilently();
    }
    el.viewResult.hidden = true; el.viewInput.hidden = false;
    hideError(); refresh();
    window.scrollTo({ top: 0 });
    (state.mode === "typed" ? el.desc : el.file).focus();
  }
  function removeFileSilently() { state.file = null; state.fileText = ""; state.fileError = ""; clearFileView(); }

  // ---- wiring ----------------------------------------------------------------------
  el.desc.addEventListener("input", onInput);
  el.form.addEventListener("submit", submit);
  el.cancel.addEventListener("click", () => state.controller && state.controller.abort());
  el.retry.addEventListener("click", () => submit());
  el.remove.addEventListener("click", removeFile);
  el.file.addEventListener("change", () => loadFile(el.file.files[0]));
  document.querySelectorAll('input[name="language"]').forEach((r) => r.addEventListener("change", () => setLang(r.value)));
  document.querySelectorAll('input[name="mode"]').forEach((r) => r.addEventListener("change", () => setMode(r.value)));

  ["dragenter", "dragover"].forEach((ev) => el.dropzone.addEventListener(ev, (e) => { e.preventDefault(); el.dropzone.dataset.drag = "true"; }));
  ["dragleave", "drop"].forEach((ev) => el.dropzone.addEventListener(ev, (e) => { e.preventDefault(); el.dropzone.dataset.drag = "false"; }));
  el.dropzone.addEventListener("drop", (e) => { const f = e.dataTransfer && e.dataTransfer.files[0]; if (f) loadFile(f); });

  // init: language from the URL, else the browser; mode from the URL
  (function init() {
    const q = new URLSearchParams(location.search);
    const lang = ["en", "hu"].includes(q.get("lang")) ? q.get("lang") : (navigator.language || "").toLowerCase().startsWith("hu") ? "hu" : "en";
    const mode = q.get("mode") === "upload" ? "upload" : "typed";
    setLang(lang, false);
    setMode(mode, false);
    fetch("/api/health").then((r) => r.json()).then((j) => {
      state.corpusVersion = j.corpus_version; el.version.textContent = j.corpus_version;
    }).catch(() => {});
  })();
})();
