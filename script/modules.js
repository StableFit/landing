// «Додаток зсередини»: swipe through modules; «Спробувати сам» plays a storyboard of real app screens.
// Tap the pulsing spot (or wait STEP_MS) for the next frame; the last frame shows the store buttons.
(() => {
  const root = document.querySelector(".modules");
  if (!root) return;

  const STEP_MS = 4000;
  const reduce = matchMedia("(prefers-reduced-motion: reduce)").matches;
  const track = root.querySelector(".mod-track");
  const phones = [...root.querySelectorAll(".mod-phone")];
  const tabs = [...root.querySelectorAll(".mod-tab")];
  const panels = [...root.querySelectorAll(".mod-panel")];
  const bars = root.querySelector(".mod-bars");
  const caption = root.querySelector(".mod-caption");
  const stage = root.querySelector(".mod-stage");
  const clamp = (v, lo, hi) => Math.min(hi, Math.max(lo, v));
  const report = (event, props) => window.sfTrack && window.sfTrack(event, props);
  const nameOf = (i) => phones[i].dataset.module;
  const framesOf = (i) => [...phones[i].querySelectorAll(".mod-frame")];
  const stepsOf = (i) => [...panels[i].querySelectorAll(".mod-steps li")];
  const hotOf = (i) => phones[i].querySelector(".mod-hot");

  let active = 0;
  let demo = null; // { i, step, timer }
  let visible = false;
  const seen = new Set();

  const loadFrames = (i) => framesOf(i).forEach((f) => {
    if (f.dataset.src) { f.src = f.dataset.src; delete f.dataset.src; }
  });

  // Turntable: the phone in the middle is full size, neighbours shrink and fade by distance.
  const paint = () => {
    const center = track.scrollLeft + track.clientWidth / 2;
    let nearest = 0, best = Infinity;
    phones.forEach((p, i) => {
      const d = (p.offsetLeft + p.offsetWidth / 2 - center) / (p.offsetWidth + 28);
      const a = Math.min(Math.abs(d), 1.5);
      p.style.setProperty("--s", (1 - a * 0.14).toFixed(3));
      p.style.setProperty("--o", (1 - a * 0.5).toFixed(3));
      if (Math.abs(d) < best) { best = Math.abs(d); nearest = i; }
    });
    return nearest;
  };

  const scrollToPhone = (i) => {
    const p = phones[i];
    track.scrollTo({ left: p.offsetLeft - (track.clientWidth - p.offsetWidth) / 2, behavior: reduce ? "auto" : "smooth" });
  };

  const setActive = (i, scroll) => {
    i = (i + phones.length) % phones.length;
    if (i !== active) stopDemo();
    active = i;
    phones.forEach((p, j) => p.classList.toggle("is-active", j === i));
    tabs.forEach((t, j) => { t.setAttribute("aria-selected", String(j === i)); t.tabIndex = j === i ? 0 : -1; });
    panels.forEach((p, j) => { p.hidden = j !== i; });
    const tabRow = tabs[i].parentElement;
    if (tabRow.scrollWidth > tabRow.clientWidth) {
      tabRow.scrollTo({ left: tabs[i].offsetLeft - (tabRow.clientWidth - tabs[i].offsetWidth) / 2, behavior: reduce ? "auto" : "smooth" });
    }
    if (scroll) scrollToPhone(i);
    if (visible) loadFrames(i);
    if (visible && !seen.has(i)) { seen.add(i); report("module_view", { module: nameOf(i) }); }
  };

  const renderBars = (i, step) => {
    const n = stepsOf(i).length;
    bars.style.setProperty("--step-ms", `${STEP_MS}ms`);
    bars.innerHTML = Array.from({ length: n }, (_, j) => {
      const cls = j < step || (j === step && j === n - 1) ? "done" : j === step && !reduce ? "now" : "";
      return `<span class="${cls}"><i></i></span>`;
    }).join("");
  };

  const show = (i, step) => {
    framesOf(i).forEach((f, j) => {
      f.classList.toggle("is-on", j === step);
      f.classList.toggle("is-out", j < step);
    });
    const steps = stepsOf(i);
    steps.forEach((li, j) => li.classList.toggle("is-now", j === step));
    const hot = hotOf(i);
    const cur = steps[step];
    caption.textContent = cur ? cur.textContent : "";
    if (cur && cur.dataset.x) {
      // keep the whole ring inside the screen
      hot.style.left = `${clamp(Number(cur.dataset.x), 9, 91)}%`;
      hot.style.top = `${clamp(Number(cur.dataset.y), 5, 95)}%`;
      hot.hidden = false;
    } else {
      hot.hidden = true;
    }
    renderBars(i, step);
  };

  const schedule = () => {
    clearTimeout(demo.timer);
    if (reduce || !visible || document.hidden) return;
    demo.timer = setTimeout(next, STEP_MS);
  };

  const finish = () => {
    clearTimeout(demo.timer);
    panels[demo.i].querySelector(".mod-done").hidden = false;
    report("demo_complete", { module: nameOf(demo.i) });
  };

  function next() {
    if (!demo) return;
    const last = stepsOf(demo.i).length - 1;
    if (demo.step >= last) return;
    demo.step += 1;
    show(demo.i, demo.step);
    if (demo.step === last) finish(); else schedule();
  }

  const startDemo = (i) => {
    if (i !== active) setActive(i, true);
    stopDemo();
    loadFrames(i);
    demo = { i, step: 0, timer: 0 };
    root.classList.add("is-playing");
    panels[i].classList.add("is-demo");
    panels[i].querySelector(".mod-done").hidden = true;
    show(i, 0);
    schedule();
    // the phone, the bars and the caption on screen together
    const r = stage.getBoundingClientRect();
    if (r.top < 80 || r.bottom + 120 > innerHeight) stage.scrollIntoView({ block: "start", behavior: reduce ? "auto" : "smooth" });
    report("demo_start", { module: nameOf(i) });
  };

  function stopDemo() {
    if (!demo) return;
    const { i } = demo;
    clearTimeout(demo.timer);
    demo = null;
    root.classList.remove("is-playing");
    panels[i].classList.remove("is-demo");
    panels[i].querySelector(".mod-done").hidden = true;
    hotOf(i).hidden = true;
    stepsOf(i).forEach((li) => li.classList.remove("is-now"));
    framesOf(i).forEach((f, j) => { f.classList.toggle("is-on", j === 0); f.classList.remove("is-out"); });
    bars.innerHTML = "";
    caption.textContent = "";
  }

  // Scroll / swipe picks the module in the middle once the track settles.
  let raf = 0, settle = 0;
  track.addEventListener("scroll", () => {
    if (!raf) raf = requestAnimationFrame(() => { raf = 0; paint(); });
    clearTimeout(settle);
    settle = setTimeout(() => { const n = paint(); if (n !== active) setActive(n, false); }, 120);
  }, { passive: true });

  track.addEventListener("click", (event) => {
    const phone = event.target.closest(".mod-phone");
    if (!phone) return;
    const i = Number(phone.dataset.index);
    if (i !== active) { setActive(i, true); return; }
    if (!demo) { startDemo(i); return; }
    if (event.target.closest(".mod-hot")) { next(); return; }
    const hot = hotOf(i);
    if (!hot.hidden) { // tapped beside the spot: show where to tap
      hot.classList.remove("is-nudge"); void hot.offsetWidth; hot.classList.add("is-nudge");
    }
  });

  tabs.forEach((t, i) => t.addEventListener("click", () => setActive(i, true)));
  root.querySelector(".mod-arrow--prev").addEventListener("click", () => setActive(active - 1, true));
  root.querySelector(".mod-arrow--next").addEventListener("click", () => setActive(active + 1, true));

  panels.forEach((panel, i) => {
    panel.querySelector(".mod-try").addEventListener("click", () => startDemo(i));
    panel.querySelector(".mod-again").addEventListener("click", () => startDemo(i));
    const nextBtn = panel.querySelector(".mod-next");
    if (i === panels.length - 1) { // the last module goes back to the first
      nextBtn.querySelector(".mod-next-on").hidden = true;
      nextBtn.querySelector(".mod-next-off").hidden = false;
    }
    nextBtn.addEventListener("click", () => setActive(i + 1, true));
    const more = panel.querySelector(".mod-more");
    const details = panel.querySelector(".mod-details");
    more.addEventListener("click", () => {
      const open = details.hidden;
      details.hidden = !open;
      more.setAttribute("aria-expanded", String(open));
      more.querySelector(".mod-more-on").hidden = open;
      more.querySelector(".mod-more-off").hidden = !open;
      if (open) report("module_details", { module: nameOf(i) });
    });
  });

  root.addEventListener("keydown", (event) => {
    if (!event.target.closest(".mod-tabs, .mod-stage, .mod-controls")) return;
    if (event.key === "ArrowLeft") { event.preventDefault(); setActive(active - 1, true); }
    if (event.key === "ArrowRight") { event.preventDefault(); setActive(active + 1, true); }
  });

  // Autoplay only while the section is on screen and the tab is visible.
  const resume = () => { if (demo && demo.step < stepsOf(demo.i).length - 1) { renderBars(demo.i, demo.step); schedule(); } };
  const pause = () => { if (demo) { clearTimeout(demo.timer); bars.classList.add("is-paused"); } };
  document.addEventListener("visibilitychange", () => (document.hidden ? pause() : resume()));
  if ("IntersectionObserver" in window) {
    new IntersectionObserver(([e]) => {
      visible = e.isIntersecting;
      if (visible) { bars.classList.remove("is-paused"); setActive(active, false); resume(); } else pause();
    }, { rootMargin: "200px 0px" }).observe(root);
  } else {
    visible = true;
  }

  phones.forEach((p, i) => p.classList.toggle("is-active", i === 0));
  tabs.forEach((t, j) => { t.tabIndex = j === 0 ? 0 : -1; });
  paint();
  addEventListener("resize", () => { paint(); scrollToPhone(active); }, { passive: true });
})();
