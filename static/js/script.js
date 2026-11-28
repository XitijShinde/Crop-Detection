/* Kheti Check front-end: language switching, upload, analysis and results. */
(function () {
  "use strict";

  const I18N = window.KHETI_I18N || {};
  const LANGS = ["en", "hi", "mr"];
  const MAX_BYTES = 10 * 1024 * 1024;
  const ALLOWED = ["jpg", "jpeg", "png", "webp", "bmp"];
  const $ = (id) => document.getElementById(id);

  let lang = "en";
  try { lang = localStorage.getItem("kheti_lang") || "en"; } catch (e) { /* storage unavailable */ }
  if (!LANGS.includes(lang)) lang = "en";

  const t = (key) => (I18N[lang] && I18N[lang][key]) || (I18N.en && I18N.en[key]) || key;

  /* ---------------------------------------------------------- i18n */
  function applyLanguage() {
    document.documentElement.lang = lang;
    document.querySelectorAll("[data-i18n]").forEach((el) => { el.textContent = t(el.dataset.i18n); });
    document.querySelectorAll("[data-l10n]").forEach((el) => {
      try {
        const v = JSON.parse(el.dataset.l10n);
        el.textContent = v[lang] || v.en;
      } catch (e) { /* leave server-rendered text */ }
    });
    const sel = $("langSelect");
    if (sel) sel.value = lang;
    if (lastResult) renderResult(lastResult);
    if (lastErrorCode) showError(lastErrorCode);
  }

  const langSelect = $("langSelect");
  if (langSelect) {
    langSelect.addEventListener("change", () => {
      lang = langSelect.value;
      try { localStorage.setItem("kheti_lang", lang); } catch (e) { /* ignore */ }
      applyLanguage();
    });
  }

  /* ---------------------------------------------------------- header */
  const header = document.querySelector(".site-header");
  window.addEventListener("scroll", () => header && header.classList.toggle("scrolled", window.scrollY > 8), { passive: true });
  const menuBtn = $("menuBtn"), navLinks = $("navLinks");
  if (menuBtn && navLinks) {
    menuBtn.addEventListener("click", () => {
      const open = navLinks.classList.toggle("open");
      menuBtn.setAttribute("aria-expanded", String(open));
    });
    navLinks.querySelectorAll("a").forEach((a) => a.addEventListener("click", () => navLinks.classList.remove("open")));
  }

  /* ---------------------------------------------------------- reveal on scroll */
  const reveals = document.querySelectorAll(".reveal");
  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver((entries) => entries.forEach((e) => {
      if (e.isIntersecting) { e.target.classList.add("visible"); io.unobserve(e.target); }
    }), { threshold: 0.12 });
    reveals.forEach((el) => io.observe(el));
  } else {
    reveals.forEach((el) => el.classList.add("visible"));
  }

  /* ---------------------------------------------------------- upload */
  const form = $("uploadForm");
  let lastResult = null, lastErrorCode = null, currentFile = null, previewUrl = null, busy = false;

  if (form) {
    const input = $("fileInput"), dz = $("dropzone");

    const openPicker = () => { if (!busy) input.click(); };
    $("browseBtn").addEventListener("click", (e) => { e.stopPropagation(); openPicker(); });
    $("replaceBtn").addEventListener("click", (e) => { e.stopPropagation(); openPicker(); });
    $("removeBtn").addEventListener("click", (e) => { e.stopPropagation(); clearFile(); });
    dz.addEventListener("click", () => { if (!currentFile) openPicker(); });
    dz.addEventListener("keydown", (e) => { if ((e.key === "Enter" || e.key === " ") && !currentFile) { e.preventDefault(); openPicker(); } });
    input.addEventListener("change", () => { if (input.files[0]) setFile(input.files[0]); input.value = ""; });

    ["dragenter", "dragover"].forEach((ev) => dz.addEventListener(ev, (e) => { e.preventDefault(); dz.classList.add("dragover"); }));
    ["dragleave", "drop"].forEach((ev) => dz.addEventListener(ev, (e) => { e.preventDefault(); dz.classList.remove("dragover"); }));
    dz.addEventListener("drop", (e) => { const f = e.dataTransfer.files[0]; if (f) setFile(f); });

    form.addEventListener("submit", (e) => { e.preventDefault(); analyse(); });
    $("newBtn").addEventListener("click", resetAll);
  }

  function setFile(file) {
    hideError();
    const ext = (file.name.split(".").pop() || "").toLowerCase();
    if (!ALLOWED.includes(ext)) return showError("err_unsupported_format");
    if (file.size === 0) return showError("err_empty_file");
    if (file.size > MAX_BYTES) return showError("err_file_too_large");
    currentFile = file;
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    previewUrl = URL.createObjectURL(file);
    $("previewImg").src = previewUrl;
    $("fileName").textContent = file.name;
    $("dzEmpty").hidden = true;
    $("dzPreview").hidden = false;
    $("dropzone").classList.add("has-file");
    $("analyzeBtn").disabled = false;
  }

  function clearFile() {
    currentFile = null;
    if (previewUrl) URL.revokeObjectURL(previewUrl);
    previewUrl = null;
    $("previewImg").removeAttribute("src");
    $("dzEmpty").hidden = false;
    $("dzPreview").hidden = true;
    $("dropzone").classList.remove("has-file");
    $("analyzeBtn").disabled = true;
    hideError();
  }

  function showError(code) {
    lastErrorCode = code;
    const box = $("uploadError");
    if (!box) return;
    box.textContent = t(code) === code ? t("err_server") : t(code);
    box.hidden = false;
  }
  function hideError() { lastErrorCode = null; const b = $("uploadError"); if (b) b.hidden = true; }

  async function analyse() {
    if (busy) return;                       // prevent duplicate submissions
    if (!currentFile) return showError("err_no_file");
    busy = true;
    hideError();
    $("analyzeBtn").disabled = true;
    $("uploadPanel").hidden = true;
    $("loadingPanel").hidden = false;
    $("loadingPanel").scrollIntoView({ behavior: "smooth", block: "center" });

    const data = new FormData();
    data.append("image", currentFile, currentFile.name);
    try {
      const ctrl = new AbortController();
      const timer = setTimeout(() => ctrl.abort(), 60000);
      const res = await fetch("/predict", { method: "POST", body: data, signal: ctrl.signal });
      clearTimeout(timer);
      let body = null;
      try { body = await res.json(); } catch (e) { body = null; }
      if (!res.ok || !body || body.status === "error") {
        backToUpload();
        showError((body && body.error_code) || (res.status === 413 ? "err_file_too_large" : "err_server"));
        return;
      }
      lastResult = body;
      renderResult(body);
      $("loadingPanel").hidden = true;
      $("resultPanel").hidden = false;
      $("resultPanel").scrollIntoView({ behavior: "smooth", block: "start" });
    } catch (e) {
      backToUpload();
      showError("err_network");
    } finally {
      busy = false;
    }
  }

  function backToUpload() {
    $("loadingPanel").hidden = true;
    $("uploadPanel").hidden = false;
    $("analyzeBtn").disabled = !currentFile;
  }

  function resetAll() {
    lastResult = null;
    $("resultPanel").hidden = true;
    $("uploadPanel").hidden = false;
    clearFile();
    $("diagnose").scrollIntoView({ behavior: "smooth" });
  }

  /* ---------------------------------------------------------- results */
  function fillList(id, items) {
    const ul = $(id);
    ul.replaceChildren();
    (items || []).forEach((txt) => { const li = document.createElement("li"); li.textContent = txt; ul.appendChild(li); });
    ul.closest(".info-card").hidden = !(items && items.length);
  }

  function renderResult(r) {
    $("resultImg").src = previewUrl || "";
    const ok = r.status === "ok";
    $("resultOk").hidden = !ok;
    $("resultUncertain").hidden = ok;
    $("infoPanel").hidden = !ok;
    if (!ok) {
      $("treatPanel").hidden = true;          // never show treatment for uncertain results
      $("uncertainReason").textContent = r.reason ? t("uncertain_reason_" + r.reason) : "";
      return;
    }
    const info = (r.info && (r.info[lang] || r.info.en)) || { available: false };
    const badge = $("statusBadge");
    badge.className = "status-badge " + (r.healthy ? "healthy" : "disease");
    badge.textContent = t(r.healthy ? "result_healthy_badge" : "result_disease_badge");
    $("resCrop").textContent = info.crop || r.class_name;
    $("resCondition").textContent = info.condition || r.class_name;
    const pct = Math.round(r.confidence * 100);
    $("resConfidence").textContent = pct + "%";
    $("resMeter").style.width = "0";
    requestAnimationFrame(() => { $("resMeter").style.width = pct + "%"; });
    $("resLowReliability").hidden = !r.low_reliability;
    $("resPathogenRow").hidden = !info.pathogen;
    $("resPathogen").textContent = info.pathogen || "";

    const missing = !info.available;
    $("cardMissing").hidden = !missing;
    $("infoMissing").textContent = missing ? info.message || t("kb_missing") : "";
    $("infoDescription").textContent = info.description || "";
    $("infoDescription").closest(".info-card").hidden = missing;
    fillList("infoSymptoms", missing ? [] : info.symptoms);
    fillList("infoCauses", missing ? [] : info.causes);
    fillList("infoPrevention", missing ? [] : info.prevention);
    fillList("infoManagement", missing ? [] : info.management);
    $("cardManagement").hidden = missing || r.healthy;
    const refs = info.references || [];
    $("cardRefs").hidden = !refs.length;
    $("infoRefs").textContent = refs.join(" · ");
    renderTreatment(r);
  }

  /* ---------------------------------------------------------- treatment guide */
  function el(tag, cls, text) {
    const e = document.createElement(tag);
    if (cls) e.className = cls;
    if (text !== undefined && text !== null) e.textContent = text;
    return e;
  }

  function sourceLink(src, page) {
    const p = el("p", "src");
    p.appendChild(document.createTextNode(t("tr_source") + ": "));
    const a = el("a", "", src.title + (page ? ` (${t("tr_page")} ${page})` : ""));
    a.href = src.url; a.target = "_blank"; a.rel = "noopener";
    p.appendChild(a);
    return p;
  }

  function productCard(item) {
    const card = el("article", "product-card" + (item.practice ? " is-practice" : ""));
    const head = el("div", "pc-head");
    head.appendChild(el("span", "pc-type", t(item.practice ? "type_practice" : "type_" + item.type)));
    if (item.product) head.appendChild(el("h4", "pc-name", item.product));
    card.appendChild(head);
    if (item.practice) {
      card.appendChild(el("p", "pc-text", item.text));
    } else {
      card.appendChild(el("p", "pc-label", t("tr_label_claim") + ": " + item.label));
      const dl = el("dl", "pc-facts");
      const add = (k, v) => { if (!v) return; const d = el("div"); d.appendChild(el("dt", "", t(k))); d.appendChild(el("dd", "", v)); dl.appendChild(d); };
      add("col_dose_ha", item.dose_ha);
      add("col_water", item.water_l_ha ? `${item.water_l_ha} ${t("litres")}` : "");
      add("col_per_litre", item.per_litre ? `≈ ${item.per_litre} ${item.unit}` : "");
      add("col_per_pump", item.per_pump ? `≈ ${item.per_pump} ${item.unit}` : "");
      add("col_phi", item.phi_days ? `${item.phi_days} ${t("phi_days")}` : t("phi_not_specified"));
      card.appendChild(dl);
    }
    if (item.note) card.appendChild(el("p", "pc-note", item.note));
    card.appendChild(sourceLink(item.source, item.page));
    return card;
  }

  function fillProducts(listId, reasonId, items, reason) {
    const list = $(listId);
    list.replaceChildren(...(items || []).map(productCard));
    list.hidden = !(items && items.length);
    $(reasonId).hidden = !reason;
    $(reasonId).textContent = reason ? t("reason_" + reason) : "";
  }

  function renderTreatment(r) {
    const panel = $("treatPanel");
    const tr = r.treatment && (r.treatment[lang] || r.treatment.en);
    if (!tr || r.status !== "ok") { panel.hidden = true; return; }
    panel.hidden = false;
    // Healthy leaf: no treatment, only the fertiliser guide.
    $("treatDisease").hidden = !!tr.healthy;
    $("treatSafety").hidden = !!tr.healthy;
    if (!tr.healthy) {
      $("chemNote").hidden = !tr.chemical_note;
      $("chemNote").textContent = tr.chemical_note || "";
      fillProducts("chemList", "chemReason", tr.chemical, tr.chemical_reason);
      fillProducts("orgList", "orgReason", tr.organic, tr.organic_reason);
    }
    const f = tr.fertilizer || { available: false, items: [] };
    const ul = $("fertList");
    ul.replaceChildren(...(f.items || []).map((it) => {
      const li = el("li", "", it.text);
      li.appendChild(sourceLink(it.source));
      return li;
    }));
    ul.hidden = !(f.items && f.items.length);
    const fr = $("fertReason");
    fr.replaceChildren();
    if (!f.available) {
      fr.textContent = f.note || t(f.reason || "fert_unavailable_generic");
      if (f.source && f.source.url) fr.appendChild(sourceLink(f.source));
    }
    fr.hidden = f.available;
  }

  applyLanguage();
})();
