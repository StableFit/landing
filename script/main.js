(() => {
  const DEFAULT_LANG = "ua";
  const SUPPORTED_LANGS = ["ua", "en", "pl"];
  const LANGUAGE_STORAGE_KEY = "stablefit-language";
  const HTML_LANG_BY_DICT = { ua: "uk", en: "en", pl: "pl" };
  const LOCALE_PREFIX_BY_DICT = { en: "en", pl: "pl" };

  const scriptEl = document.currentScript || document.querySelector('script[src*="main.js"]');
  const scriptUrl = scriptEl ? new URL(scriptEl.src, window.location.href) : new URL(window.location.href);
  const siteBaseUrl = new URL("../", scriptUrl);

  const languageButtons = Array.from(document.querySelectorAll(".localisation-item[data-lang]"));
  const htmlNode = document.documentElement;

  const dictionaries = {};
  let lastAppliedDictionary = null;
  let currentLanguage = DEFAULT_LANG;

  function getNestedValue(object, keyPath) {
    return keyPath.split(".").reduce((acc, key) => (acc && key in acc ? acc[key] : undefined), object);
  }

  async function loadDictionary(lang) {
    if (dictionaries[lang]) return dictionaries[lang];

    const response = await fetch(new URL(`locales/${lang}.json`, siteBaseUrl));
    if (!response.ok) {
      throw new Error(`Failed to load locale ${lang}`);
    }

    const data = await response.json();
    dictionaries[lang] = data;
    return data;
  }

  function paintActiveLanguage(lang) {
    languageButtons.forEach((button) => {
      const isActive = button.dataset.lang === lang;
      button.classList.toggle("is-active", isActive);
    });
    document.querySelectorAll(".lang-switch").forEach((root) => {
      const active = root.querySelector(`.localisation-item[data-lang="${lang}"]`);
      const label = root.querySelector(".lang-switch-label");
      if (active && label) label.textContent = active.textContent.trim();
    });
  }

  function closeLangSwitches(except) {
    document.querySelectorAll(".lang-switch.is-open").forEach((root) => {
      if (root === except) return;
      root.classList.remove("is-open");
      const toggle = root.querySelector(".lang-switch-toggle");
      if (toggle) toggle.setAttribute("aria-expanded", "false");
    });
  }

  function initLangDropdowns() {
    document.querySelectorAll(".header-desktop .localisation-langs, .footerlocalisation .localisation-langs").forEach((list) => {
      if (list.closest(".lang-switch")) return;

      const switchEl = document.createElement("div");
      switchEl.className = "lang-switch";

      const toggle = document.createElement("button");
      toggle.type = "button";
      toggle.className = "lang-switch-toggle";
      toggle.setAttribute("aria-expanded", "false");
      toggle.setAttribute("aria-haspopup", "true");
      toggle.setAttribute("data-i18n-aria", "aria.langMenu");

      const label = document.createElement("span");
      label.className = "lang-switch-label";
      const active = list.querySelector(".localisation-item.is-active");
      label.textContent = active ? active.textContent.trim() : "UA";
      toggle.appendChild(label);

      list.parentNode.insertBefore(switchEl, list);
      switchEl.appendChild(toggle);
      switchEl.appendChild(list);

      toggle.addEventListener("click", (event) => {
        event.stopPropagation();
        const willOpen = !switchEl.classList.contains("is-open");
        closeLangSwitches(willOpen ? switchEl : null);
        switchEl.classList.toggle("is-open", willOpen);
        toggle.setAttribute("aria-expanded", willOpen ? "true" : "false");
      });
    });

    if (initLangDropdowns.bound) return;
    initLangDropdowns.bound = true;
    document.addEventListener("click", () => closeLangSwitches());
    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape") closeLangSwitches();
    });
  }

  function stripLocalePrefix(pathname) {
    const path = pathname.replace(/\/index\.html$/i, "") || "/";
    const match = path.match(/^\/(en|pl)(\/.*)?$/);
    if (match) return match[2] || "/";
    return path;
  }

  function getDictLangFromPath(pathname) {
    const path = pathname.replace(/\/index\.html$/i, "") || "/";
    const match = path.match(/^\/(en|pl)(\/|$)/);
    return match ? match[1] : DEFAULT_LANG;
  }

  function isLocalizedPath(pathname) {
    const stripped = stripLocalePrefix(pathname);
    if (stripped === "/" || stripped === "") return true;
    return /^\/(for-clients|support|privacy-policy|terms-and-conditions|coach|blog(\/[\w-]+)?)\/?$/i.test(stripped);
  }

  function withLocalePrefix(pathname, dictLang) {
    const raw = pathname || "/";
    const path = raw.startsWith("/") ? raw : `/${raw}`;
    const stripped = stripLocalePrefix(path);
    const normalized = stripped === "" ? "/" : stripped;
    if (!isLocalizedPath(normalized)) return path;
    const prefix = LOCALE_PREFIX_BY_DICT[dictLang];
    if (!prefix) return normalized;
    if (normalized === "/") return `/${prefix}/`;
    return `/${prefix}${normalized}`;
  }

  function localeSwitchHref(targetDictLang) {
    // Deep-link pages (/join/…, /app/…, /c/…, /i/…, /get) have no /en/ or /pl/
    // copies: switch with ?lang= and keep the rest of the URL.
    if (!isLocalizedPath(window.location.pathname)) {
      const url = new URL(window.location.href);
      url.searchParams.set("lang", targetDictLang);
      return url.pathname + url.search + url.hash;
    }
    const path = stripLocalePrefix(window.location.pathname);
    const normalized = path === "/" || path.endsWith("/") ? path : `${path}/`;
    return withLocalePrefix(normalized, targetDictLang) + window.location.hash;
  }

  function relocalizeInternalLinks(dictLang) {
    document.querySelectorAll("a[href]").forEach((anchor) => {
      if (anchor.classList.contains("localisation-item")) return;
      const href = anchor.getAttribute("href");
      if (!href || /^(https?:|mailto:|tel:|#)/i.test(href)) return;
      let url;
      try {
        url = new URL(href, window.location.origin);
      } catch {
        return;
      }
      if (url.origin !== window.location.origin) return;
      if (!isLocalizedPath(url.pathname)) return;
      const nextPath = withLocalePrefix(url.pathname, dictLang);
      const nextHref = nextPath + url.search + url.hash;
      const currentPath = url.pathname.replace(/\/index\.html$/i, "") || "/";
      const expectedPath = withLocalePrefix(stripLocalePrefix(url.pathname), dictLang);
      if (currentPath === expectedPath || currentPath === expectedPath.replace(/\/$/, "")) return;
      if (nextHref !== href) anchor.setAttribute("href", nextHref);
    });
  }

  function syncLanguageSwitchHrefs() {
    languageButtons.forEach((button) => {
      const lang = button.dataset.lang;
      if (!lang || button.tagName !== "A") return;
      button.setAttribute("href", localeSwitchHref(lang));
    });
  }

  function paintActiveLandingNav() {
    const path = stripLocalePrefix(window.location.pathname);
    const segments = path.split("/").filter(Boolean);
    const lastSegment = segments[segments.length - 1] || "";

    const isCoach =
      path === "" ||
      path === "/" ||
      /\/coach\/?$/i.test(path) ||
      /\/coach\.html$/i.test(path) ||
      /coach\.html$/i.test(window.location.pathname) ||
      lastSegment === "coach";

    const isClient =
      /\/for-clients\/?$/i.test(path) ||
      /\/for-clients\.html$/i.test(path) ||
      /for-clients\.html$/i.test(window.location.pathname) ||
      lastSegment === "for-clients" ||
      /\/client\/?$/i.test(path) ||
      /\/client\.html$/i.test(path) ||
      /client\.html$/i.test(window.location.pathname) ||
      lastSegment === "client";

    const isSupport = /\/support\/?$/i.test(path) || lastSegment === "support";
    const isBlog = /\/blog(\/|$)/i.test(path);

    document.querySelectorAll(".landing-link[data-landing]").forEach((link) => {
      if (link.closest("footer")) {
        link.classList.remove("is-active");
        return;
      }

      const landing = link.dataset.landing;
      const isActive =
        (landing === "coach" && isCoach) ||
        (landing === "client" && isClient) ||
        (landing === "support" && isSupport) ||
        (landing === "blog" && isBlog);
      link.classList.toggle("is-active", isActive);
    });
  }

  function setI18nTextContent(node, text) {
    if (typeof text !== "string") return;
    if (!text.includes("\n")) {
      node.textContent = text;
      return;
    }
    node.textContent = "";
    const parts = text.split("\n");
    parts.forEach((part, index) => {
      node.appendChild(document.createTextNode(part));
      if (index < parts.length - 1) {
        node.appendChild(document.createElement("br"));
      }
    });
  }

  function applyTranslations(dictionary) {
    const translatableNodes = Array.from(document.querySelectorAll("[data-i18n]"));
    translatableNodes.forEach((node) => {
      const key = node.dataset.i18n;
      if (!key) return;

      const translatedText = getNestedValue(dictionary, key);
      if (typeof translatedText !== "string") return;

      if (node.tagName === "TITLE") {
        node.textContent = translatedText;
        return;
      }

      setI18nTextContent(node, translatedText);
    });

    document.querySelectorAll("[data-i18n-aria]").forEach((node) => {
      const key = node.dataset.i18nAria;
      if (!key) return;
      const translatedText = getNestedValue(dictionary, key);
      if (typeof translatedText !== "string") return;
      node.setAttribute("aria-label", translatedText);
    });

    document.querySelectorAll("[data-i18n-alt]").forEach((node) => {
      const key = node.dataset.i18nAlt;
      if (!key) return;
      const translatedText = getNestedValue(dictionary, key);
      if (typeof translatedText !== "string") return;
      node.setAttribute("alt", translatedText);
    });

    document.querySelectorAll("[data-i18n-src]").forEach((node) => {
      const key = node.dataset.i18nSrc;
      if (!key) return;
      const translatedText = getNestedValue(dictionary, key);
      if (typeof translatedText !== "string") return;
      node.setAttribute("src", translatedText);
    });

    document.querySelectorAll("[data-i18n-href]").forEach((node) => {
      const key = node.dataset.i18nHref;
      if (!key) return;
      const translatedText = getNestedValue(dictionary, key);
      if (typeof translatedText !== "string") return;
      node.setAttribute("href", translatedText);
    });

    document.querySelectorAll("[data-i18n-content]").forEach((node) => {
      const key = node.dataset.i18nContent;
      if (!key) return;
      const translatedText = getNestedValue(dictionary, key);
      if (typeof translatedText !== "string") return;
      node.setAttribute("content", translatedText);
    });

    document.querySelectorAll("[data-i18n-html]").forEach((node) => {
      const key = node.dataset.i18nHtml;
      if (!key) return;
      const translatedHtml = getNestedValue(dictionary, key);
      if (typeof translatedHtml !== "string") return;
      node.innerHTML = translatedHtml;
    });
  }

  async function setLanguage(lang) {
    const normalizedLang = SUPPORTED_LANGS.includes(lang) ? lang : DEFAULT_LANG;

    try {
      const dictionary = await loadDictionary(normalizedLang);
      if (lastAppliedDictionary !== dictionary) {
        lastAppliedDictionary = dictionary;
        applyTranslations(dictionary);
      }
      paintActiveLanguage(normalizedLang);
      paintActiveLandingNav();
      relocalizeInternalLinks(normalizedLang);
      syncLanguageSwitchHrefs();
      htmlNode.setAttribute("lang", HTML_LANG_BY_DICT[normalizedLang] || "uk");
      htmlNode.setAttribute("data-sf-lang", normalizedLang);
      document.dispatchEvent(new CustomEvent("sf:language", { detail: normalizedLang }));
      currentLanguage = normalizedLang;
      localStorage.setItem(LANGUAGE_STORAGE_KEY, normalizedLang);
    } catch (error) {
      console.error(error);
    }
  }

  // Deep-link pages: ?lang= (ua | uk | en | pl), else the language picked
  // before on the site, else the browser (uk / ru -> ua, pl -> pl, else en).
  // script/deeplink.js reads the same value from <html data-sf-lang>.
  function detectDeepLinkLanguage() {
    const q = (new URLSearchParams(window.location.search).get("lang") || "").toLowerCase();
    if (q === "uk") return "ua";
    if (SUPPORTED_LANGS.includes(q)) return q;
    try {
      const stored = localStorage.getItem(LANGUAGE_STORAGE_KEY);
      if (SUPPORTED_LANGS.includes(stored)) return stored;
    } catch (_) { /* storage blocked */ }
    const nav = ((navigator.languages && navigator.languages[0]) || navigator.language || "uk").toLowerCase();
    if (/^(uk|ru)/.test(nav)) return "ua";
    if (/^pl/.test(nav)) return "pl";
    return "en";
  }

  function detectInitialLanguage() {
    if (!isLocalizedPath(window.location.pathname)) return detectDeepLinkLanguage();
    return getDictLangFromPath(window.location.pathname);
  }


  function setFSliderAccordionIndex(root, activeIndex) {
    const items = root.querySelectorAll(".f-slider-accordion-item");
    items.forEach((other, i) => {
      const t = other.querySelector(".f-slider-accordion-trigger");
      const isActive = i === activeIndex;
      other.classList.toggle("is-open", isActive);
      if (t) t.setAttribute("aria-expanded", isActive ? "true" : "false");
    });
  }

  function initFSliderAccordion() {
    document.querySelectorAll("[data-f-slider-accordion]").forEach((root) => {
      if (root.dataset.sfAccordionBound === "1") return;
      root.dataset.sfAccordionBound = "1";

      const items = root.querySelectorAll(".f-slider-accordion-item");
      items.forEach((item, itemIndex) => {
        const trigger = item.querySelector(".f-slider-accordion-trigger");
        if (!trigger) return;

        trigger.addEventListener("click", () => {
          const opening = !item.classList.contains("is-open");
          if (opening) {
            setFSliderAccordionIndex(root, itemIndex);
          } else {
            item.classList.remove("is-open");
            trigger.setAttribute("aria-expanded", "false");
          }
        });
      });

      setFSliderAccordionIndex(root, 0);
    });
  }

  function initFSliderScrollSync() {
    const row = document.querySelector(".f-slider-item[data-f-slider-scroll-sync]");
    if (!row) return () => {};

    const accordion = row.querySelector("[data-f-slider-accordion]");
    const leftContent = row.querySelector(".content-left");
    const contentRight = row.querySelector(".content-right");
    const wraps = row.querySelectorAll(".content-right-image-wrp");
    const accordionItems = accordion ? accordion.querySelectorAll(".f-slider-accordion-item") : [];
    if (!accordion || !leftContent || !contentRight || wraps.length === 0) return () => {};

    const mq = window.matchMedia("(max-width: 1023px)");
    let lastSyncedIndex = -1;
    let desktopTicking = false;
    let carouselTicking = false;
    let ignoreScrollSync = false;

    function getLeftColumnViewportCenterY() {
      const r = leftContent.getBoundingClientRect();
      const top = Math.max(0, r.top);
      const bottom = Math.min(window.innerHeight, r.bottom);
      if (bottom <= top) return window.innerHeight * 0.45;
      return (top + bottom) / 2;
    }

    function computeActiveSlideIndex() {
      let bestIdx = 0;
      let bestVis = -1;
      wraps.forEach((wrap, i) => {
        const r = wrap.getBoundingClientRect();
        const vis = visibleHeightInViewport(r);
        if (vis > bestVis || (vis === bestVis && i > bestIdx)) {
          bestVis = vis;
          bestIdx = i;
        }
      });
      if (bestVis <= 0) {
        const bandMid = getLeftColumnViewportCenterY();
        let bestDist = Infinity;
        wraps.forEach((wrap, i) => {
          const r = wrap.getBoundingClientRect();
          const cy = (r.top + r.bottom) / 2;
          const d = Math.abs(cy - bandMid);
          if (d < bestDist) {
            bestDist = d;
            bestIdx = i;
          }
        });
      }
      return bestIdx;
    }

    function scrollToImageForIndex(index) {
      const wrap = wraps[index];
      if (!wrap || index < 0 || index >= wraps.length) return;

      const refY = getLeftColumnViewportCenterY();
      const r = wrap.getBoundingClientRect();
      const cy = r.top + r.height / 2;
      const delta = cy - refY;
      if (Math.abs(delta) < 3) return;

      lastSyncedIndex = index;
      ignoreScrollSync = true;
      window.scrollBy({ top: delta, behavior: "smooth" });

      const unlock = () => {
        ignoreScrollSync = false;
      };
      window.addEventListener("scrollend", unlock, { once: true });
      setTimeout(unlock, 750);
    }

    function scrollCarouselToIndex(index) {
      const wrap = wraps[index];
      if (!wrap) return;
      ignoreScrollSync = true;
      lastSyncedIndex = index;
      contentRight.scrollTo({ left: wrap.offsetLeft, behavior: "smooth" });
      const unlock = () => {
        ignoreScrollSync = false;
      };
      setTimeout(unlock, 500);
    }

    function getCarouselActiveIndex() {
      const cr = contentRight.getBoundingClientRect();
      const mid = cr.left + cr.width / 2;
      let bestIdx = 0;
      let bestDist = Infinity;
      wraps.forEach((wrap, i) => {
        const r = wrap.getBoundingClientRect();
        const c = r.left + r.width / 2;
        const d = Math.abs(c - mid);
        if (d < bestDist) {
          bestDist = d;
          bestIdx = i;
        }
      });
      return bestIdx;
    }

    function visibleHeightInViewport(rect) {
      const vh = window.innerHeight;
      return Math.max(0, Math.min(rect.bottom, vh) - Math.max(rect.top, 0));
    }

    function syncFromScrollDesktop() {
      desktopTicking = false;
      if (ignoreScrollSync || mq.matches) return;

      const rowRect = row.getBoundingClientRect();
      if (rowRect.bottom < 0 || rowRect.top > window.innerHeight) return;

      let bestIdx = computeActiveSlideIndex();

      const r0 = wraps[0].getBoundingClientRect();
      const h0 = r0.height > 0 ? visibleHeightInViewport(r0) / r0.height : 0;
      if (h0 > 0.52) {
        bestIdx = 0;
      }

      if (bestIdx === lastSyncedIndex) return;
      lastSyncedIndex = bestIdx;
      setFSliderAccordionIndex(accordion, bestIdx);
    }

    function syncFromCarouselScroll() {
      carouselTicking = false;
      if (ignoreScrollSync || !mq.matches) return;

      const idx = getCarouselActiveIndex();
      if (idx === lastSyncedIndex) return;
      lastSyncedIndex = idx;
      setFSliderAccordionIndex(accordion, idx);
    }

    function requestDesktopSync() {
      if (mq.matches) return;
      if (desktopTicking) return;
      desktopTicking = true;
      requestAnimationFrame(syncFromScrollDesktop);
    }

    function requestCarouselSync() {
      if (!mq.matches) return;
      if (carouselTicking) return;
      carouselTicking = true;
      requestAnimationFrame(syncFromCarouselScroll);
    }

    function onWindowScroll() {
      if (!mq.matches) requestDesktopSync();
    }

    function runInitialSync() {
      lastSyncedIndex = -1;
      if (mq.matches) syncFromCarouselScroll();
      else syncFromScrollDesktop();
    }

    const accordionClickHandlers = [];
    accordionItems.forEach((item, itemIndex) => {
      const trigger = item.querySelector(".f-slider-accordion-trigger");
      if (!trigger) return;
      const onTriggerClick = () => {
        queueMicrotask(() => {
          if (!item.classList.contains("is-open")) return;
          if (itemIndex >= wraps.length) return;
          if (mq.matches) {
            scrollCarouselToIndex(itemIndex);
          } else {
            scrollToImageForIndex(itemIndex);
          }
        });
      };
      trigger.addEventListener("click", onTriggerClick);
      accordionClickHandlers.push([trigger, onTriggerClick]);
    });

    let resizeObserver;
    if (typeof ResizeObserver !== "undefined") {
      resizeObserver = new ResizeObserver(() => {
        requestDesktopSync();
        requestCarouselSync();
      });
      resizeObserver.observe(row);
    }

    let slideIntersectionObserver;
    if (typeof IntersectionObserver !== "undefined") {
      const onIntersect = () => {
        if (ignoreScrollSync || mq.matches) return;
        requestDesktopSync();
      };
      slideIntersectionObserver = new IntersectionObserver(onIntersect, {
        root: null,
        threshold: [0, 0.05, 0.1, 0.15, 0.2, 0.25, 0.3, 0.35, 0.4, 0.45, 0.5, 0.55, 0.6, 0.65, 0.7, 0.75, 0.8, 0.85, 0.9, 0.95, 1],
        rootMargin: "-38% 0px -38% 0px",
      });
      wraps.forEach((wrap) => slideIntersectionObserver.observe(wrap));
    }

    function onScrollEndLike() {
      if (!mq.matches) requestDesktopSync();
      else requestCarouselSync();
    }

    window.addEventListener("scroll", onWindowScroll, { passive: true });
    window.addEventListener("scrollend", onScrollEndLike);
    window.addEventListener("resize", runInitialSync);
    contentRight.addEventListener("scroll", requestCarouselSync, { passive: true });
    mq.addEventListener("change", runInitialSync);

    requestAnimationFrame(() => {
      runInitialSync();
    });
    window.addEventListener("load", runInitialSync, { once: true });

    return () => {
      if (resizeObserver) resizeObserver.disconnect();
      if (slideIntersectionObserver) slideIntersectionObserver.disconnect();
      window.removeEventListener("scroll", onWindowScroll);
      window.removeEventListener("scrollend", onScrollEndLike);
      window.removeEventListener("resize", runInitialSync);
      contentRight.removeEventListener("scroll", requestCarouselSync);
      mq.removeEventListener("change", runInitialSync);
      accordionClickHandlers.forEach(([trigger, handler]) => {
        trigger.removeEventListener("click", handler);
      });
    };
  }

  function initScrollToDownloadApp() {
    const target = document.getElementById("download-app");
    if (!target) return () => {};

    const handlers = [];
    document.querySelectorAll("a.download-button, a.try-button").forEach((link) => {
      const onClick = (event) => {
        event.preventDefault();
        target.scrollIntoView({ behavior: "smooth", block: "start" });
      };
      link.addEventListener("click", onClick);
      handlers.push([link, onClick]);
    });

    return () => {
      handlers.forEach(([link, onClick]) => link.removeEventListener("click", onClick));
    };
  }

  function initMobileNav() {
    const burger = document.querySelector(".header-burger");
    const drawer = document.querySelector(".header-drawer");
    const closeBtn = document.querySelector(".header-drawer-close");
    if (!burger || !drawer) return;

    function open() {
      document.body.classList.add("nav-open");
      burger.setAttribute("aria-expanded", "true");
      drawer.setAttribute("aria-hidden", "false");
    }

    function closeNav() {
      document.body.classList.remove("nav-open");
      burger.setAttribute("aria-expanded", "false");
      drawer.setAttribute("aria-hidden", "true");
    }

    function toggle() {
      if (document.body.classList.contains("nav-open")) closeNav();
      else open();
    }

    burger.addEventListener("click", toggle);
    closeBtn?.addEventListener("click", closeNav);

    document.addEventListener("keydown", (event) => {
      if (event.key === "Escape" && document.body.classList.contains("nav-open")) closeNav();
    });

    drawer.querySelectorAll("a[href]").forEach((anchor) => {
      anchor.addEventListener("click", () => {
        closeNav();
      });
    });

    drawer.querySelectorAll(".localisation-item[data-lang]").forEach((btn) => {
      btn.addEventListener("click", () => {
        closeNav();
      });
    });
  }

  function initTestimonialsMarquee() {
    const tracks = Array.from(document.querySelectorAll(".testimonials-marquee-track"));
    if (!tracks.length) return () => {};

    tracks.forEach((track) => {
      if (track.dataset.infinitePrepared === "true") return;
      const marquee = track.closest(".testimonials-marquee");
      const originalCards = Array.from(track.children);
      if (!originalCards.length) return;

      const group = document.createElement("div");
      group.className = "testimonials-marquee-group";
      originalCards.forEach((card) => group.appendChild(card));
      track.appendChild(group);

      const marqueeWidth = marquee?.clientWidth ?? 0;
      if (marqueeWidth > 0) {
        const baseCards = Array.from(group.children);
        let safety = 0;
        while (group.scrollWidth < marqueeWidth && safety < 50) {
          baseCards.forEach((card) => {
            const clone = card.cloneNode(true);
            clone.setAttribute("aria-hidden", "true");
            group.appendChild(clone);
          });
          safety += 1;
        }
      }

      const groupClone = group.cloneNode(true);
      groupClone.setAttribute("aria-hidden", "true");
      track.appendChild(groupClone);

      track.dataset.infinitePrepared = "true";
    });

    return () => {};
  }

  function initStaggerReveal() {
    if (window.matchMedia("(prefers-reduced-motion: reduce)").matches) {
      return () => {};
    }

    const parentSections = Array.from(document.querySelectorAll("main > section")).slice(0, 2);
    if (!parentSections.length) return () => {};

    const revealSelectorFirstSection = [
      ".section-name",
      ".section-title",
      ".gradient-title",
      ".gradient_cl-title",
      ".section-description",
      ".content-text",
      ".card",
      ".features-cart",
      ".f-slider-mobile-item",
      ".progress-cart",
      ".how-to-start-card",
      ".automatisation-card",
      ".testimonial-card",
      ".pricing-card",
      ".download-app-card",
      ".try-button",
      ".download-button",
      ".hero-cta-alt",
      ".hero-note",
      ".image-wrp",
      ".content-right-image-wrp img",
      ".progress-cart-image img",
      ".automatisation-card-image img",
      ".how-to-start-card img",
      ".download-app-card img",
    ].join(", ");

    const revealSelectorSecondSectionTitlesOnly = [
      ".section-name",
      ".section-title",
      ".gradient-title",
      ".gradient_cl-title",
      ".section-description",
    ].join(", ");

    const observer = new IntersectionObserver(
      (entries) => {
        entries.forEach((entry) => {
          if (!entry.isIntersecting) return;
          const parent = entry.target;
          parent.classList.add("is-visible");
          observer.unobserve(parent);
        });
      },
      {
        threshold: 0,
        rootMargin: "0px 0px 35% 0px",
      }
    );

    parentSections.forEach((section, sectionIndex) => {
      section.classList.add("stagger-parent");
      const selector =
        sectionIndex === 0 ? revealSelectorFirstSection : revealSelectorSecondSectionTitlesOnly;
      const rawItems = Array.from(section.querySelectorAll(selector));
      const seen = new Set();
      const items = rawItems.filter((item) => {
        if (seen.has(item)) return false;
        if (sectionIndex === 0) {
          const inScrollSync = item.closest("[data-f-slider-scroll-sync]");
          const inMobileStack = item.closest(".f-slider-mobile-layout");
          if (inScrollSync && !inMobileStack) return false;
        }
        seen.add(item);
        return true;
      });

      items.forEach((item, index) => {
        item.classList.add("stagger-item");
        item.style.setProperty("--i", String(index));
      });

      if (sectionIndex === 0 && section.classList.contains("hero")) {
        const heroTitle = section.querySelector(".section-title");
        const heroImageWrp = section.querySelector(".image-wrp");
        if (heroTitle && heroImageWrp) {
          const titleIdx = items.indexOf(heroTitle);
          if (titleIdx >= 0) {
            heroImageWrp.style.setProperty("--i", String(titleIdx));
          }
        }
      }

      observer.observe(section);
    });

    return () => observer.disconnect();
  }

  let teardownMainModules = () => {};

  function initMainModules() {
    teardownMainModules();

    const cleanups = [];
    initFSliderAccordion();

    const cleanupScrollSync = initFSliderScrollSync();
    if (typeof cleanupScrollSync === "function") cleanups.push(cleanupScrollSync);

    const cleanupScrollToDownload = initScrollToDownloadApp();
    if (typeof cleanupScrollToDownload === "function") cleanups.push(cleanupScrollToDownload);

    initTestimonialsMarquee();
    const cleanupStagger = initStaggerReveal();
    if (typeof cleanupStagger === "function") cleanups.push(cleanupStagger);

    teardownMainModules = () => {
      cleanups.forEach((fn) => {
        try {
          fn();
        } catch {
        }
      });
    };
  }

  function getLandingFromPath(pathname) {
    const path = stripLocalePrefix(pathname);
    if (/\/for-clients\/?$/i.test(path)) return "client";
    if (path === "" || path === "/" || /\/coach\/?$/i.test(path)) return "coach";
    return null;
  }

  function syncBodyPageClass(doc) {
    const body = document.body;
    const incoming = doc.body;
    if (!incoming) return;
    body.classList.toggle("page-client", incoming.classList.contains("page-client"));
    body.classList.toggle("page-coach", incoming.classList.contains("page-coach"));
    body.classList.remove("nav-open");
  }

  function syncHeaderDownloadButtonTheme(doc) {
    const incoming = doc.body;
    if (!incoming) return;
    const isClientTheme = incoming.classList.contains("page-client");
    document.querySelectorAll("header .download-button").forEach((button) => {
      button.classList.toggle("btn-cl", isClientTheme);
      button.classList.toggle("btn", !isClientTheme);
    });
  }

  async function swapLandingMain(url, { push = true } = {}) {
    const response = await fetch(url, { credentials: "same-origin" });
    if (!response.ok) throw new Error(`Failed to load ${url}`);
    const html = await response.text();
    const doc = new DOMParser().parseFromString(html, "text/html");
    const nextMain = doc.querySelector("main");
    const currentMain = document.querySelector("main");
    if (!nextMain || !currentMain) throw new Error("Main not found");

    currentMain.replaceWith(nextMain);
    syncBodyPageClass(doc);
    syncHeaderDownloadButtonTheme(doc);
    if (doc.title) document.title = doc.title;

    if (push) {
      window.history.pushState({ sfLandingSwap: true }, "", url);
    }

    if (lastAppliedDictionary) applyTranslations(lastAppliedDictionary);
    paintActiveLandingNav();
    relocalizeInternalLinks(currentLanguage);
    syncLanguageSwitchHrefs();
    initMainModules();
    window.scrollTo({ top: 0, left: 0, behavior: "auto" });
  }

  function initLandingInstantNavigation() {
    let isNavigating = false;

    document.addEventListener("click", async (event) => {
      const link = event.target.closest("a.landing-link[data-landing]");
      if (!link || link.closest("footer")) return;

      const landing = link.dataset.landing;
      if (landing !== "coach" && landing !== "client") return;
      if (event.metaKey || event.ctrlKey || event.shiftKey || event.altKey) return;
      if (link.target && link.target !== "_self") return;
      if (isNavigating) return;

      const href = link.getAttribute("href");
      if (!href) return;
      const nextUrl = new URL(href, window.location.href);
      const currentLanding = getLandingFromPath(window.location.pathname);
      const nextLanding = getLandingFromPath(nextUrl.pathname);
      if (!nextLanding || currentLanding === nextLanding) return;

      event.preventDefault();
      isNavigating = true;
      try {
        await swapLandingMain(nextUrl.href, { push: true });
      } catch {
        window.location.href = nextUrl.href;
      } finally {
        isNavigating = false;
      }
    });

    window.addEventListener("popstate", async () => {
      const landing = getLandingFromPath(window.location.pathname);
      if (!landing) return;
      try {
        await swapLandingMain(window.location.href, { push: false });
      } catch {
      }
    });
  }

  function bootLandingInteractions() {
    initLangDropdowns();
    initMainModules();
    initLandingInstantNavigation();

    languageButtons.forEach((button) => {
      button.addEventListener("click", (event) => {
        const lang = button.dataset.lang;
        if (!lang || lang === currentLanguage) {
          event.preventDefault();
          return;
        }
        if (button.tagName === "A") return;
        event.preventDefault();
        window.location.href = localeSwitchHref(lang);
      });
    });

    initMobileNav();

    setLanguage(currentLanguage)
      .then(() => {
        initTestimonialsMarquee();
      })
      .catch(() => {
        initTestimonialsMarquee();
      });
  }

  currentLanguage = detectInitialLanguage();
  htmlNode.setAttribute("data-sf-lang", currentLanguage);
  bootLandingInteractions();
})();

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
  window.sfTrack = track; // used by script/modules.js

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
    document.querySelectorAll("main > section").forEach((s) => io.observe(s));
  }

  document.addEventListener("click", (event) => {
    const faq = event.target.closest && event.target.closest(".faq .f-slider-accordion-trigger");
    if (faq && faq.getAttribute("aria-expanded") !== "true") {
      const q = faq.querySelector(".faq-q");
      track("faq_open", { q: q ? q.getAttribute("data-i18n") : faq.id });
    }
    const switcher = event.target.closest && event.target.closest(".localisation-item");
    if (switcher) track("lang_switch", { to: switcher.textContent.trim().toLowerCase() });
  }, true);
})();
