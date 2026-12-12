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
