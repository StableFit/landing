// Coach landing «День тренера»: chapter steps drive the sticky phones (desktop) or a swipeable row of phones (mobile).
// Built pages: scripts/build-story.py. Screens: assets/story (UA site = app in UA, EN/PL = app in EN).
{
const IMG_UA = {
  digest: "v5_digest", clients: "v4_clients", newclient: "v4_newclient", lib: "v5_lib", newex: "v2_newex",
  builder: "v5_builder", run: "v5_run", workouts: "v2_live", live: "v2_live", overview: "v4_overview",
  survey: "v4_survey", measure: "v4_measure", cfin: "v4_cfin", cnutri: "v4_cnutri",
  finance: "v5_finance", chat: "v4_chat", chatq: "v5_chatq", home: "v5_home",
  crun: "v5_crun", cprog: "v4_cprog", cnut: "v4_cnut", tariff: "v2_tariff",
  cchat: "v4_cchat", cchatq: "17b_client_chat_quotes",
  now: "v3_now", exvideo: "v5_exvideo", crest: "v5_crest", nmeals: "v3_nmeals", nstats: "v3_nstats", cmeals: "v3_cmeals",
  mbody: "v3_mbody", before: "v3_before", myplan: "v3_myplan", stats: "v3_stats", exstats: "v3_exstats", tabata: "v5_tabata", addmenu: "v5_addmenu", addpick: "v5_addpick", addsets: "v5_addsets", addset: "v5_addset", adddone: "v5_adddone",
  chatmedia: "v4_chatmedia", cnorm: "v4_cnorm", mremind: "v4_mremind", premind: "v4_premind", newsurvey: "v4_newsurvey",
};
// EN/PL pages: the app fully in English (owner 07.12); retaken on the current app 12.12 (en5_*); no EN exercise video (UA subtitles)
const IMG_EN = {
  digest: "en_03_coach_notifications", clients: "en5_clients", newclient: "en5_newclient", newsurvey: "en5_newsurvey",
  lib: "en5_lib", newex: "en5_lib", builder: "en5_builder",
  run: "en_08_coach_live_run", workouts: "en_08_coach_live_run", live: "en_08_coach_live_run",
  overview: "en5_overview", survey: "en5_survey", measure: "en5_measure",
  cfin: "en5_cfin", cnutri: "en5_cnutri", finance: "en5_finance", chat: "en5_chat",
  chatq: "en5_chatq", chatmedia: "en5_chatmedia", home: "en_13_client_home", crun: "en_14_client_workout_run", cprog: "en_16a_client_progress",
  cnut: "en_15_client_food_diary", tariff: "en_17_myplan", cchat: "en_18_client_chat", cchatq: "en_18_client_chat",
  invite: "en_04b_invite", scan: "en_15b_client_food_add",
  now: "en_01_coach_clients_live", nmeals: "en5_nmeals", nstats: "en5_nstats", cmeals: "en_15c_cmeals",
  mbody: "en5_mbody", before: "en_16b_before", myplan: "en_17_myplan", join: "en_04c_join",
  stats: "en5_stats", exstats: "en5_exstats", cnorm: "en5_cnorm", mremind: "en5_mremind", premind: "en5_premind",
  tabata: "en5_tabata", addmenu: "en5_addmenu", addpick: "en5_addpick", addsets: "en5_addsets", addset: "en5_addset", adddone: "en5_adddone",
};
let IMG = document.documentElement.lang === "uk" ? IMG_UA : IMG_EN; // EN and PL pages show the English app
const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
const desk = matchMedia("(min-width: 900px)");
const track = (e, p) => window.sfTrack && window.sfTrack(e, p); // script/analytics.js
const A = document.documentElement.dataset.assets || "assets/story/";

const paint = (scr, name) => {
  if (!scr || !name || scr.dataset.cur === name) return;
  scr.dataset.cur = name;
  let el = scr.querySelector(`[data-n="${name}"]`);
  if (!el) {
    if (!IMG[name]) return; // no shot in this language: keep the current screen
    el = document.createElement("img");
    el.src = `${A}${IMG[name]}.webp`; el.alt = ""; el.decoding = "async"; el.loading = "lazy";
    el.dataset.n = name; scr.append(el);
  }
  scr.querySelectorAll("[data-n]").forEach((x) => x.classList.toggle("on", x === el));
};
const phone = (side, label) => {
  const p = document.createElement("div"); p.className = `phone ${side}`;
  const t = document.createElement("span"); t.className = "tag"; t.textContent = label;
  const s = document.createElement("div"); s.className = "scr";
  p.append(t, s); return p;
};

// OS: one store button on phones
const ua = navigator.userAgent;
// the inline script in <head> sets the OS class (incl. iPadOS, which reports Macintosh); fallback only
if (!/os-(ios|android|other)/.test(document.documentElement.className)) document.documentElement.classList.add(/iPhone|iPad|iPod/.test(ua) || (/Macintosh/.test(ua) && navigator.maxTouchPoints > 1) ? "os-ios" : /Android/.test(ua) ? "os-android" : "os-other");
// smooth scroll only for in-page clicks: a page opened with #chapter jumps there at once
addEventListener("load", () => setTimeout(() => document.documentElement.classList.add("smooth"), 50));

// Clock bar: highlight the chapter and keep it visible in the horizontal strip
const markClock = (id) => document.querySelectorAll(".clock a").forEach((a) => {
  const on = a.hash === `#${id}`; a.classList.toggle("now", on);
  if (on) { const w = a.parentElement; w.scrollTo({ left: a.offsetLeft - (w.clientWidth - a.offsetWidth) / 2, behavior: reduce ? "auto" : "smooth" }); }
});
// Edge fades on the clock strip only while there is more to scroll that way
document.querySelectorAll(".clock .wrap").forEach((w) => {
  const f = () => { const m = w.scrollWidth - w.clientWidth; w.classList.toggle("fade-l", w.scrollLeft > 2); w.classList.toggle("fade-r", m - w.scrollLeft > 2); };
  w.addEventListener("scroll", f, { passive: true }); new ResizeObserver(f).observe(w); f();
});
const startEl = document.getElementById("start");
if (startEl && document.querySelector(".clock")) new IntersectionObserver(([e]) => { if (e.isIntersecting) { markClock("start"); last = null; } }, { rootMargin: "-45% 0px -45% 0px" }).observe(startEl);
// Desktop stage: each story block has its own sticky stage
const steps = [...document.querySelectorAll(".step")];
let last = null;
const activate = (step) => {
  if (step === last) return;
  const prev = last; last = step;
  steps.forEach((s) => s.classList.toggle("now", s === step));
  document.documentElement.classList.toggle("chaos-on", step.classList.contains("chaos-step"));
  if (step.dataset.sky) document.documentElement.style.setProperty("--sky", step.dataset.sky);
  const ch = step.closest("[data-chapter]");
  if (ch) markClock(ch.id);
  const stage = step.closest(".story")?.querySelector(".stage");
  if (!stage) return;
  const t = stage.querySelector(".t"), k = stage.querySelector(".k");
  paint(t.querySelector(".scr"), step.dataset.t);
  const dual = !!(step.dataset.k && IMG[step.dataset.k]); // no client shot in this language: one phone
  stage.classList.toggle("dual", dual);
  if (dual) paint(k.querySelector(".scr"), step.dataset.k);
  const acts = step.dataset.acts || "t";
  t.classList.toggle("acts", !dual || acts === "t");
  k.classList.toggle("acts", dual && acts === "k");
  // the light pulse runs when the action crosses from one phone to the other
  if (dual && step.dataset.sync && !reduce) {
    stage.classList.remove("go-tk", "go-kt"); void stage.offsetWidth;
    stage.classList.add(step.dataset.sync === "kt" ? "go-kt" : "go-tk");
  }
  if (prev) track("chapter_view", { step: step.id || step.dataset.t });
};
if (steps.length && "IntersectionObserver" in window) {
  // the band sits where the step text is read (upper third), so the screen changes with the text, not after it
  const io = new IntersectionObserver((es) => es.forEach((e) => e.isIntersecting && activate(e.target)), { rootMargin: "-49% 0px -49% 0px" }  /* switch when the step text crosses the screen centre, where the phone is (owner 12.12, variant A) */);
  steps.forEach((s) => io.observe(s));
  activate(steps[0]);
  // every stage shows its first screens at once, not a black phone until a step reaches the middle
  document.querySelectorAll(".story").forEach((st) => {
    const stage = st.querySelector(".stage"); if (!stage) return;
    const first = st.querySelector(".step:not(.chaos-step)") || st.querySelector(".step");
    const dual = st.querySelector(".step[data-k]");
    if (first && !stage.querySelector(".t .scr").dataset.cur) paint(stage.querySelector(".t .scr"), first.dataset.t);
    if (dual) paint(stage.querySelector(".k .scr"), dual.dataset.k);
  });
}

// Mobile: one swipeable row of phones per chapter, under its title - every screen of the chapter stays, the page gets shorter
document.querySelectorAll("[data-chapter]").forEach((ch) => {
  const ss = [...ch.querySelectorAll(".step")].filter((s) => !s.classList.contains("chaos-step"));
  if (!ss.length) return;
  // owner 13.12: coach screens first (in the order of the points), then the client's; extras belong to the side that acts
  const coach = [], client = [];
  ss.forEach((s) => {
    const x = (s.dataset.x || "").split(",");
    const kx = (n) => s.dataset.acts === "k" || n === "join"; // join = the client's side of the invite
    coach.push(s.dataset.t, ...x.filter((n) => !kx(n)));
    client.push(s.dataset.k, ...x.filter(kx));
  });
  const names = [];
  // only screens this language has a shot for (no black phones), no repeated shot
  [...coach, ...client].forEach((n) => n && IMG[n] && !names.includes(n) && !names.some((m) => IMG[m] === IMG[n]) && names.push(n));
  const box = document.createElement("div"); box.className = "mini reel";
  names.forEach((n, i) => { const p = phone("t", ""); box.append(p); if (!desk.matches) { paint(p.querySelector(".scr"), n); const im = p.querySelector("img"); if (im && i < 2) im.loading = "eager"; } });
  (ss[0].querySelector(".was") || ss[0].querySelector("h2")).after(box);
});


// Chaos step (desktop): the cards fly into the stage phone one by one - a short drift back, then a fall in
const cs = document.querySelector(".chaos-step");
if (cs) {
  const cards = [...cs.querySelectorAll(".junk")], n = cards.length;
  const END = .04 + (n - 1) * .14 + .2; // progress where the last card has landed
  const ph = cs.closest(".story")?.querySelector(".stage .t");
  const root = document.documentElement;
  const clamp = (v) => Math.min(1, Math.max(0, v));
  const out = (x) => 1 - (1 - x) ** 3, inn = (x) => x * x * x;
  let raf = 0, got = 0;
  const reset = () => cards.forEach((c) => ["left", "top", "transform", "opacity", "filter", "visibility"].forEach((k) => c.style.removeProperty(k)));
  const tick = () => {
    raf = 0;
    if (!desk.matches || !ph) return reset();
    const r = cs.getBoundingClientRect();
    const span = .7 * innerHeight, endPx = END * span; // cards fly over a fixed scroll length, then the text scrolls (owner 12.12)
    const p = clamp(-r.top / span);
    const pr = ph.getBoundingClientRect(), cx = pr.left + pr.width / 2, cy = pr.top + pr.height / 2;
    const k = clamp((innerWidth - 900) / 540) * .4 + .6; // narrower desktops pull the cards closer so none is cut
    let done = 0, lit = 0;
    cards.forEach((c, i) => {
      const s = .04 + i * .14, q = reduce ? (p > s + .1 ? 1 : 0) : clamp((p - s) / .2);
      let f, sc, blur = 0, op = 1;
      if (q < .3) { const u = out(q / .3); f = 1 + .12 * u; sc = 1 + .03 * u; }
      else { const u = inn((q - .3) / .7); f = 1.12 * (1 - u); sc = 1.03 - .95 * u; blur = 5 * u; op = u > .7 ? 1 - (u - .7) / .3 : 1; }
      const d = c.dataset;
      c.style.left = cx + "px"; c.style.top = cy + "px";
      c.style.transform = `translate(-50%,-50%) translate(${d.dx * f * k}px,${d.dy * f * k}px) rotate(${d.r * f}deg) scale(${sc})`;
      c.style.filter = blur ? `blur(${blur.toFixed(1)}px)` : "";
      c.style.opacity = op.toFixed(3);
      c.style.visibility = q >= 1 ? "hidden" : "";
      if (q >= 1) done++;
      lit += clamp((q - .85) / .15);
    });
    if (done > got && !reduce) { ph.classList.remove("gulp"); void ph.offsetWidth; ph.classList.add("gulp"); }
    got = done;
    root.style.setProperty("--lit", (lit / n).toFixed(3));
    cs.style.setProperty("--fade", clamp((p - .72) / .15).toFixed(3));
    // left text waits until every card is in the phone, then scrolls 1:1; «Тепер усе...» comes up from below and lands centred at the end
    cs.style.setProperty("--up", Math.max(0, -r.top - endPx).toFixed(0) + "px");
    cs.style.setProperty("--D", Math.max(0, r.height - innerHeight - endPx).toFixed(0) + "px");
  };
  addEventListener("scroll", () => { if (!raf) raf = requestAnimationFrame(tick); }, { passive: true });
  addEventListener("resize", tick); desk.addEventListener?.("change", tick); tick();
}

// Sticky store button on phones hides at the download block
const sticky = document.querySelector(".sticky-cta"), dl = document.querySelector("#download");
if (sticky && dl && "IntersectionObserver" in window) {
  // hidden while the hero button or the download block is on screen
  const seen = new Set();
  const io = new IntersectionObserver((es) => { es.forEach((e) => e.isIntersecting ? seen.add(e.target) : seen.delete(e.target)); sticky.classList.toggle("off", seen.size > 0); });
  [dl, document.getElementById("prices"), ...document.querySelectorAll(".hero-copy .ctas, .strip .ctas")].filter(Boolean).forEach((el) => io.observe(el));
}
document.querySelectorAll(".faq details").forEach((d) => d.addEventListener("toggle", () => d.open && track("faq_open", { q: d.querySelector("summary").textContent.trim() })));

}

// Language switch keeps the chapter you are reading
document.querySelectorAll(".lang a").forEach((a) => a.addEventListener("click", () => {
  const mid = innerHeight / 2;
  const sec = [...document.querySelectorAll("main section[id]")].find((s) => { const r = s.getBoundingClientRect(); return r.top <= mid && r.bottom >= mid; });
  if (sec) a.href = a.href.split("#")[0] + "#" + sec.id;
}));
// Winter snow (html.winter from the build flag): a light canvas behind the content, paused in a hidden tab, off for reduced motion.
if (document.documentElement.classList.contains("winter") && !matchMedia("(prefers-reduced-motion: reduce)").matches) {
  const c = document.createElement("canvas"); c.id = "snow"; c.setAttribute("aria-hidden", "true"); document.body.prepend(c);
  const x = c.getContext("2d"); let w, h, flakes = [];
  const size = () => {
    const d = Math.min(devicePixelRatio || 1, 2); w = innerWidth; h = innerHeight; c.width = w * d; c.height = h * d; x.setTransform(d, 0, 0, d, 0, 0);
    const n = Math.round(Math.min(110, w * h / 9000));
    while (flakes.length < n) flakes.push({ x: Math.random() * w, y: Math.random() * h, r: .6 + Math.random() * 1.8, s: .25 + Math.random() * .6, p: Math.random() * 6.28 });
    flakes.length = n;
  };
  size(); addEventListener("resize", size);
  const tick = () => {
    if (!document.hidden) {
      x.clearRect(0, 0, w, h); x.fillStyle = "rgba(238,233,255,.75)"; x.beginPath();
      for (const f of flakes) {
        f.y += f.s; f.p += .01; f.x += Math.sin(f.p) * .3;
        if (f.y > h + 4) { f.y = -4; f.x = Math.random() * w; }
        x.moveTo(f.x + f.r, f.y); x.arc(f.x, f.y, f.r, 0, 6.28);
      }
      x.fill();
    }
    requestAnimationFrame(tick);
  };
  requestAnimationFrame(tick);
}
