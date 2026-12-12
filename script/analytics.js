// Loaded by every page: directly by the home page (scripts/build-story.py), via script/main.js elsewhere.
// Analytics, cookie consent and store-link attribution (owner 07.12, docs/marketing/proposals/landing-conversion.md).
// PostHog runs with in-memory persistence (no cookies) until the visitor accepts; then cookies + localStorage.
(() => {
  const POSTHOG_KEY = "phc_sZtqs2JCRajXoqN6ggJv7XouJLbMnVNm57F74cAV7U8S"; // public project token, same project as the apps
  const POSTHOG_HOST = "https://eu.i.posthog.com";
  // App Store Connect > Apps > App Analytics > Campaigns > provider token. Empty = App Store links stay untagged.
  const APPSTORE_PROVIDER_TOKEN = "";
  const CONSENT_KEY = "sf-consent"; // "yes" | "no" - the visitor's own choice, strictly necessary to remember it
  const LIVE = location.hostname === "stable-fit.com" || /[?&]ph_debug=1/.test(location.search);

  const lang = { uk: "ua", en: "en", pl: "pl" }[document.documentElement.lang] || "ua";
  const os = document.documentElement.classList.contains("os-ios") ? "ios"
    : document.documentElement.classList.contains("os-android") ? "android" : "other";

  let consent = null;
  try { consent = localStorage.getItem(CONSENT_KEY); } catch (e) {}

  // Official posthog-js snippet contract: array.js inits from window.posthog._i and replays queued calls,
  // then replaces window.posthog with the real instance - so always call through ph(), never keep a reference.
  const stub = (window.posthog = window.posthog || []);
  ["capture", "register", "set_config"].forEach((m) => {
    stub[m] = (...args) => stub.push([m, ...args]);
  });
  const ph = () => window.posthog;
  if (LIVE) {
    stub._i = [[POSTHOG_KEY, {
      api_host: POSTHOG_HOST,
      persistence: consent === "yes" ? "localStorage+cookie" : "memory",
      person_profiles: "identified_only",
      autocapture: false,
      capture_pageview: true,
      capture_pageleave: true,
      disable_session_recording: true,
      capture_dead_clicks: false,
      enable_heatmaps: false,
      disable_surveys: true,
    }]];
    stub.__SV = 1;
    const s = document.createElement("script");
    s.async = true;
    s.crossOrigin = "anonymous";
    s.src = "https://eu-assets.i.posthog.com/static/array.js";
    document.head.appendChild(s);
    ph().register({ site_lang: lang, site_os: os });
  }
  const track = (event, props) => { if (LIVE) ph().capture(event, props); };
  window.sfTrack = track; // used by script/story.js

  // Cookie banner: only until the visitor chooses.
  const COPY = {
    ua: ["Ми використовуємо cookie PostHog, щоб розуміти, що на сайті працює. Без згоди рахуємо лише анонімні відвідування без cookie.", "Прийняти", "Відхилити", "Детальніше", "/privacy-policy/#analytics"],
    en: ["We use PostHog cookies to see what works on the site. Without consent we only count anonymous visits, no cookies.", "Accept", "Decline", "Details", "/en/privacy-policy/#analytics"],
    pl: ["Używamy plików cookie PostHog, żeby wiedzieć, co działa na stronie. Bez zgody liczymy tylko anonimowe wizyty, bez cookie.", "Akceptuję", "Odrzucam", "Szczegóły", "/pl/privacy-policy/#analytics"],
  }[lang];
  if (consent !== "yes" && consent !== "no") {
    const bar = document.createElement("div");
    bar.className = "consent-bar";
    bar.setAttribute("role", "region");
    bar.setAttribute("aria-label", "Cookie");
    const text = document.createElement("p");
    text.className = "consent-bar-text";
    text.textContent = COPY[0] + " ";
    const more = document.createElement("a");
    more.href = COPY[4];
    more.textContent = COPY[3];
    text.appendChild(more);
    const actions = document.createElement("div");
    actions.className = "consent-bar-actions";
    const choose = (value) => {
      try { localStorage.setItem(CONSENT_KEY, value); } catch (e) {}
      if (LIVE && value === "yes") ph().set_config({ persistence: "localStorage+cookie" });
      track("cookie_consent", { choice: value });
      bar.remove();
    };
    [[COPY[2], "no", "consent-bar-btn"], [COPY[1], "yes", "consent-bar-btn consent-bar-btn--primary"]].forEach(([label, value, cls]) => {
      const b = document.createElement("button");
      b.type = "button";
      b.className = cls;
      b.textContent = label;
      b.addEventListener("click", () => choose(value));
      actions.appendChild(b);
    });
    bar.append(text, actions);
    document.body.appendChild(bar);
  }

  // Store links: tag with place + language + incoming UTM, then report the click.
  const incoming = new URLSearchParams(location.search);
  const utm = (k, fallback) => incoming.get(k) || fallback;
  const placeOf = (a) => a.dataset.place
    || (a.closest("footer") ? "footer" : (a.closest("section") || {}).classList?.[0] || "other");

  document.addEventListener("click", (event) => {
    const a = event.target.closest && event.target.closest('a[href*="apps.apple.com"], a[href*="play.google.com"]');
    if (!a) return;
    const store = a.href.includes("apps.apple.com") ? "ios" : "android";
    const place = placeOf(a);
    const source = utm("utm_source", "stable-fit.com");
    const url = new URL(a.href);
    if (store === "android") {
      const ref = new URLSearchParams({
        utm_source: source,
        utm_medium: utm("utm_medium", "landing"),
        utm_campaign: utm("utm_campaign", "organic"),
        utm_content: `${place}_${lang}`,
      });
      url.searchParams.set("referrer", ref.toString());
    } else if (APPSTORE_PROVIDER_TOKEN) {
      url.searchParams.set("pt", APPSTORE_PROVIDER_TOKEN);
      url.searchParams.set("ct", `${source}_${place}_${lang}`.slice(0, 40)); // Apple caps ct at 40 chars
      url.searchParams.set("mt", "8");
    }
    a.href = url.toString();
    track("cta_store_click", { store, place, lang, os });
  }, true);

  // Funnel depth: scroll 25/50/75/100, sections seen, FAQ opened, language switched.
  const sent = new Set();
  const onScroll = () => {
    const max = document.documentElement.scrollHeight - innerHeight;
    if (max <= 0) return;
    const pct = (scrollY / max) * 100;
    [25, 50, 75, 100].forEach((p) => {
      if (pct >= p - 1 && !sent.has(p)) { sent.add(p); track("scroll_depth", { percent: p }); }
    });
  };
  addEventListener("scroll", onScroll, { passive: true });

  if ("IntersectionObserver" in window) {
    const io = new IntersectionObserver((entries) => entries.forEach((e) => {
      if (!e.isIntersecting) return;
      io.unobserve(e.target);
      track("section_view", { section: e.target.classList[0] });
    }), { threshold: 0.4 });
    document.querySelectorAll("main > section, main section[data-chapter]").forEach((s) => io.observe(s));
  }

  document.addEventListener("click", (event) => {
    const faq = event.target.closest && event.target.closest(".faq .f-slider-accordion-trigger");
    if (faq && faq.getAttribute("aria-expanded") !== "true") {
      const q = faq.querySelector(".faq-q");
      track("faq_open", { q: q ? q.getAttribute("data-i18n") : faq.id });
    }
    const switcher = event.target.closest && event.target.closest(".localisation-item, .lang a");
    if (switcher) track("lang_switch", { to: switcher.textContent.trim().toLowerCase() });
  }, true);
})();
