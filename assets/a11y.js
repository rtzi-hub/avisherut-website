(function () {
  const qs = (s, el = document) => el.querySelector(s);
  const qsa = (s, el = document) => Array.from(el.querySelectorAll(s));

  // iOS Safari only applies :active press styles when a touch listener exists
  document.addEventListener("touchstart", () => {}, { passive: true });

  // ===== Call bar steps aside while the hero call buttons are fully visible =====
  // The bottom margin is the bar's height, so the toolbar button never lands on them.
  // Without this script the bar simply stays on screen.
  const heroCta = qs(".hero .ctaRow");
  if (heroCta && "IntersectionObserver" in window) {
    new IntersectionObserver(([entry]) => {
      document.documentElement.classList.toggle("ctaInView", entry.intersectionRatio > 0.95);
    }, { rootMargin: "0px 0px -76px 0px", threshold: [0, 0.96] }).observe(heroCta);
  }

  // ===== Mobile menu: native <dialog>, so focus trap, Escape and backdrop are built in =====
  const menuBtn = qs(".menuBtn");
  const menu = qs("#mobileMenu");

  if (menuBtn && menu) {
    menuBtn.addEventListener("click", () => {
      menu.showModal();
      menuBtn.setAttribute("aria-expanded", "true");
    });
    menu.addEventListener("close", () => menuBtn.setAttribute("aria-expanded", "false"));
    menu.addEventListener("click", (e) => {
      if (e.target.closest("a, [data-close-modal]")) menu.close();
    });
    // closedby="any" in the HTML handles backdrop clicks; this covers browsers without it
    if (!("closedBy" in HTMLDialogElement.prototype)) {
      menu.addEventListener("click", (e) => {
        if (e.target === menu) menu.close();
      });
    }
  }

  // ===== WhatsApp lead form =====
  const form = qs("#leadForm");
  const hint = qs("#formHint");

  if (form) {
    const value = (id) => (qs(id)?.value || "").trim();

    form.addEventListener("submit", (e) => {
      e.preventDefault();

      const required = ["#name", "#phone"];
      const missing = required.filter((id) => !value(id));
      required.forEach((id) => qs(id).setAttribute("aria-invalid", String(missing.includes(id))));

      if (missing.length) {
        if (hint) hint.textContent = "נא למלא שם וטלפון לחזרה.";
        qs(missing[0]).focus();
        return;
      }

      const lines = [
        "היי אבי, אשמח לתאם ביקור טכנאי.",
        "שם: " + value("#name"),
        "טלפון לחזרה: " + value("#phone"),
        "יישוב: " + (value("#city") || "(לא צוין)"),
        "מכשיר: " + (value("#device") || "(לא צוין)"),
        "פרטי תקלה: " + (value("#msg") || "(לא צוין)")
      ];

      const url = "https://wa.me/972522230741?text=" + encodeURIComponent(lines.join("\n"));
      // With "noopener", window.open always returns null, so a blocked popup can't be detected.
      // Open without it and cut the opener link by hand.
      const win = window.open(url, "_blank");
      if (win) win.opener = null;
      else window.location.href = url;

      if (hint) hint.textContent = "נפתח וואטסאפ עם הודעה מוכנה. נשאר רק ללחוץ שם על שליחה.";
    });
  }

  // ===== Accessibility toolbar =====
  const fab = qs(".a11yFab");
  const panel = qs("#a11yPanel");
  const DEFAULTS = { fontScale: 1, highContrast: false, highlightLinks: false };

  function loadSettings() {
    try {
      const s = JSON.parse(localStorage.getItem("a11ySettings")) || {};
      return {
        fontScale: typeof s.fontScale === "number" ? s.fontScale : 1,
        highContrast: !!s.highContrast,
        highlightLinks: !!s.highlightLinks
      };
    } catch {
      return { ...DEFAULTS };
    }
  }

  function saveSettings() {
    try {
      localStorage.setItem("a11ySettings", JSON.stringify(settings));
    } catch {
      // Storage blocked: the setting still applies to this page
    }
  }

  function applySettings() {
    document.documentElement.style.setProperty("--fontScale", String(settings.fontScale));
    document.body.classList.toggle("high-contrast", settings.highContrast);
    document.body.classList.toggle("highlight-links", settings.highlightLinks);
    qs("[data-contrast]")?.setAttribute("aria-pressed", String(settings.highContrast));
    qs("[data-links]")?.setAttribute("aria-pressed", String(settings.highlightLinks));
  }

  let settings = loadSettings();
  applySettings();

  if (!fab || !panel) return;

  function openPanel() {
    panel.hidden = false;
    fab.setAttribute("aria-expanded", "true");
    qs("button", panel).focus();
  }

  function closePanel() {
    panel.hidden = true;
    fab.setAttribute("aria-expanded", "false");
    fab.focus();
  }

  fab.addEventListener("click", () => (panel.hidden ? openPanel() : closePanel()));
  document.addEventListener("keydown", (e) => {
    if (e.key === "Escape" && !panel.hidden) closePanel();
  });

  panel.addEventListener("click", (e) => {
    const btn = e.target.closest("button");
    if (!btn) return;
    if ("closeA11y" in btn.dataset) return closePanel();

    const step = (by) => Math.min(1.5, Math.max(0.9, Math.round((settings.fontScale + by) * 100) / 100));
    if (btn.dataset.font === "inc") settings.fontScale = step(0.1);
    else if (btn.dataset.font === "dec") settings.fontScale = step(-0.1);
    else if (btn.dataset.contrast) settings.highContrast = !settings.highContrast;
    else if (btn.dataset.links) settings.highlightLinks = !settings.highlightLinks;
    else if (btn.dataset.reset) settings = { ...DEFAULTS };
    else return;

    saveSettings();
    applySettings();
  });
})();
