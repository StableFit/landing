// Loaded by every page: directly by the home page (scripts/build-story.py), via script/main.js elsewhere.
// Analytics, cookie consent and store-link attribution (owner 07.12, docs/marketing/proposals/landing-conversion.md).
// PostHog runs with in-memory persistence (no cookies) until the visitor accepts; then cookies + localStorage.
(() => {
  const POSTHOG_KEY = "phc_sZtqs2JCRajXoqN6ggJv7XouJLbMnVNm57F74cAV7U8S"; // public project token, same project as the apps
  const POSTHOG_HOST = "https://eu.i.posthog.com";
  // App Store Connect > Apps > App Analytics > Campaigns > provider token. Empty = App Store links stay untagged.
  const APPSTORE_PROVIDER_TOKEN = "";
  // Ad pixels (owner 13.12: Meta + Google, collect audiences before campaigns). Empty = nothing loads.
  const META_PIXEL_ID = "";           // Meta Events Manager > Data sources > Pixel ID (digits)
  const GOOGLE_TAG_ID = "";           // Google Ads > Tools > Google tag, "AW-XXXXXXXXX"
  const GOOGLE_CONVERSION_LABEL = ""; // Google Ads > Goals > conversion action "store click" > label after the slash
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
  // Ads load only after "Accept" (GDPR): no request to facebook.com / googletagmanager.com before that or after "Decline".
  // Google gets Consent Mode v2 defaults "denied" first, then "granted" - the tag never runs without a recorded choice.
  let adsOn = false;
  const page = location.pathname.replace(/^\/(en|pl|ru)\//, "/");
  const contentPage = /^\/(pricing|vs)(\/|$)/.test(page);
  const loadAds = () => {
    if (adsOn || !LIVE) return;
    adsOn = true;
    if (META_PIXEL_ID) {
      const f = (window.fbq = function () { f.callMethod ? f.callMethod.apply(f, arguments) : f.queue.push(arguments); });
      if (!window._fbq) window._fbq = f;
      f.push = f; f.loaded = true; f.version = "2.0"; f.queue = [];
      const s = document.createElement("script");
      s.async = true;
      s.src = "https://connect.facebook.net/en_US/fbevents.js";
      document.head.appendChild(s);
      fbq("init", META_PIXEL_ID);
      fbq("track", "PageView");
      if (contentPage) fbq("track", "ViewContent", { content_name: page });
    }
    if (GOOGLE_TAG_ID) {
      window.dataLayer = window.dataLayer || [];
      window.gtag = function () { dataLayer.push(arguments); };
      gtag("consent", "default", { ad_storage: "denied", ad_user_data: "denied", ad_personalization: "denied", analytics_storage: "denied" });
      gtag("consent", "update", { ad_storage: "granted", ad_user_data: "granted", ad_personalization: "granted", analytics_storage: "granted" });
      const s = document.createElement("script");
      s.async = true;
      s.src = `https://www.googletagmanager.com/gtag/js?id=${GOOGLE_TAG_ID}`;
      document.head.appendChild(s);
      gtag("js", new Date());
      gtag("config", GOOGLE_TAG_ID); // sends page_view
      if (contentPage) gtag("event", "view_item", { items: [{ item_name: page }] });
    }
  };
  const adsTrack = (event, props) => {
    if (!adsOn) return;
    if (event === "cta_store_click") {
      if (window.fbq) fbq("track", "Lead", { store: props.store, place: props.place });
      if (window.gtag && GOOGLE_CONVERSION_LABEL) gtag("event", "conversion", { send_to: `${GOOGLE_TAG_ID}/${GOOGLE_CONVERSION_LABEL}`, store: props.store, place: props.place });
    }
  };
  if (consent === "yes") loadAds();
  const track = (event, props) => { if (LIVE) ph().capture(event, props); adsTrack(event, props); };
  window.sfTrack = track; // used by script/story.js

  // Cookie banner: only until the visitor chooses.
  const COPY = {
    ua: ["Ми використовуємо cookie PostHog, щоб розуміти, що на сайті працює, і рекламні cookie Meta і Google, щоб показувати рекламу StableFit. Без згоди - лише анонімні відвідування, без cookie і реклами.", "Прийняти", "Відхилити", "Детальніше", "/privacy-policy/#ads"],
    en: ["We use PostHog cookies to see what works on the site, and Meta and Google ad cookies to show StableFit ads. Without consent - only anonymous visits, no cookies or ads.", "Accept", "Decline", "Details", "/en/privacy-policy/#ads"],
    pl: ["Używamy plików cookie PostHog, żeby wiedzieć, co działa na stronie, oraz reklamowych cookie Meta i Google, żeby pokazywać reklamy StableFit. Bez zgody - tylko anonimowe wizyty, bez cookie i reklam.", "Akceptuję", "Odrzucam", "Szczegóły", "/pl/privacy-policy/#ads"],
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
      if (LIVE && value === "yes") { ph().set_config({ persistence: "localStorage+cookie" }); loadAds(); }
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
