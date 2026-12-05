/* Subtle animated wavefront field for the homepage only.
   Decorative canvas; respects reduced motion and inactive tabs. */
(() => {
  const canvas = document.querySelector('#hero-wavefront');
  if (!canvas) return;
  const hero = canvas.closest('.hero');
  const ctx = canvas.getContext('2d', { alpha: true });
  if (!hero || !ctx) return;

  const motion = window.matchMedia('(prefers-reduced-motion: reduce)');
  let w = 0, h = 0, dpr = 1, raf = 0, last = 0, phase = 0;
  let visible = !document.hidden;

  function resize() {
    const bounds = hero.getBoundingClientRect();
    w = Math.max(1, bounds.width);
    h = Math.max(1, bounds.height);
    dpr = Math.min(window.devicePixelRatio || 1, 1.5);
    canvas.width = Math.round(w * dpr);
    canvas.height = Math.round(h * dpr);
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    draw();
  }

  function draw() {
    ctx.clearRect(0, 0, w, h);
    const right = w * 0.66;
    const glow = ctx.createRadialGradient(right, h * 0.49, 4, right, h * 0.49, w * 0.5);
    glow.addColorStop(0, 'rgba(104, 158, 178, 0.14)');
    glow.addColorStop(0.55, 'rgba(139, 181, 187, 0.055)');
    glow.addColorStop(1, 'rgba(139, 181, 187, 0)');
    ctx.fillStyle = glow;
    ctx.fillRect(0, 0, w, h);

    const lineCount = w < 650 ? 13 : 20;
    const anchor = w < 650 ? w * 0.55 : w * 0.7;
    for (let i = 0; i < lineCount; i++) {
      const offset = i - (lineCount - 1) / 2;
      const baseY = h * (0.5 + offset / (lineCount * 1.35));
      ctx.beginPath();
      const increment = Math.max(8, w / 80);
      for (let x = 0; x <= w + increment; x += increment) {
        const taper = Math.exp(-Math.pow((x - anchor) / (w * 0.5), 2));
        const ripple = Math.sin(x * 0.012 + phase + i * 0.28) * (5 + 15 * taper);
        const modulation = Math.sin(x * 0.006 - phase * 0.6 + i * 0.16) * (4 + 6 * taper);
        const y = baseY + ripple + modulation;
        if (x === 0) ctx.moveTo(x, y);
        else ctx.lineTo(x, y);
      }
      const intensity = Math.max(0.04, 0.17 - Math.abs(offset) * 0.008);
      ctx.strokeStyle = 'rgba(39, 103, 130, ' + intensity.toFixed(3) + ')';
      ctx.lineWidth = (i % 5 === 0 ? 1.5 : 0.9);
      ctx.stroke();
    }
  }

  function stop() {
    if (raf) cancelAnimationFrame(raf);
    raf = 0;
  }

  function animate(now) {
    if (!visible || motion.matches) { stop(); draw(); return; }
    raf = requestAnimationFrame(animate);
    if (now - last < 40) return; // cap near 25 fps
    if (last) phase += Math.min(now - last, 100) * 0.00033;
    last = now;
    draw();
  }

  function syncMotion() {
    stop();
    last = 0;
    if (visible && !motion.matches) raf = requestAnimationFrame(animate);
    else draw();
  }

  document.addEventListener('visibilitychange', () => {
    visible = !document.hidden;
    syncMotion();
  });
  if (motion.addEventListener) motion.addEventListener('change', syncMotion);
  else if (motion.addListener) motion.addListener(syncMotion);
  if (window.ResizeObserver) new ResizeObserver(resize).observe(hero);
  else window.addEventListener('resize', resize, { passive: true });
  resize();
  syncMotion();
})();
