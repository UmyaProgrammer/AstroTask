/* ============================================================
   AstroTask — animated starfield background
   Lightweight canvas: layered stars with subtle twinkle + drift,
   plus a few large "glow nebulas" anchored by deep gradients.
   ============================================================ */
(function () {
  const canvas = document.getElementById("starfield");
  if (!canvas) return;
  const ctx = canvas.getContext("2d");

  let stars = [];
  let shooters = [];
  let dpr = Math.max(1, Math.min(window.devicePixelRatio || 1, 2));
  let w = 0, h = 0;
  let lastShooter = 0;

  function resize() {
    w = window.innerWidth;
    h = window.innerHeight;
    canvas.width = w * dpr;
    canvas.height = h * dpr;
    canvas.style.width = w + "px";
    canvas.style.height = h + "px";
    ctx.setTransform(dpr, 0, 0, dpr, 0, 0);
    seedStars();
  }

  function seedStars() {
    const target = Math.floor((w * h) / 6000); // density
    stars = [];
    for (let i = 0; i < target; i++) {
      stars.push(makeStar());
    }
  }

  function makeStar() {
    const layer = Math.random();
    const size = layer > 0.92 ? 1.8 + Math.random() * 1.2
               : layer > 0.6  ? 1.0 + Math.random() * 0.8
                              : 0.4 + Math.random() * 0.5;
    // tint
    const tint = Math.random();
    let color;
    if (tint > 0.92) color = "rgba(255, 200, 230, ALPHA)";       // pinkish
    else if (tint > 0.82) color = "rgba(170, 230, 255, ALPHA)";  // cyan-ish
    else color = "rgba(232, 234, 246, ALPHA)";                   // starlight

    return {
      x: Math.random() * w,
      y: Math.random() * h,
      r: size,
      baseAlpha: 0.35 + Math.random() * 0.55,
      twinkleSpeed: 0.4 + Math.random() * 1.8,
      twinklePhase: Math.random() * Math.PI * 2,
      drift: (Math.random() - 0.5) * 0.02,
      color,
      layer
    };
  }

  function spawnShooter() {
    // Occasional shooting star (top corner area)
    const fromLeft = Math.random() > 0.5;
    shooters.push({
      x: fromLeft ? -40 : w + 40,
      y: Math.random() * (h * 0.5),
      vx: (fromLeft ? 1 : -1) * (6 + Math.random() * 4),
      vy: 2.4 + Math.random() * 1.6,
      life: 0,
      maxLife: 60 + Math.random() * 30
    });
  }

  function draw(t) {
    ctx.clearRect(0, 0, w, h);

    // Stars
    for (let i = 0; i < stars.length; i++) {
      const s = stars[i];
      const tw = Math.sin(t * 0.001 * s.twinkleSpeed + s.twinklePhase);
      const alpha = Math.max(0.05, s.baseAlpha + tw * 0.35);

      // Glow for the brightest layer
      if (s.layer > 0.92) {
        ctx.beginPath();
        ctx.fillStyle = s.color.replace("ALPHA", (alpha * 0.18).toFixed(3));
        ctx.arc(s.x, s.y, s.r * 4, 0, Math.PI * 2);
        ctx.fill();
      }
      ctx.beginPath();
      ctx.fillStyle = s.color.replace("ALPHA", alpha.toFixed(3));
      ctx.arc(s.x, s.y, s.r, 0, Math.PI * 2);
      ctx.fill();

      s.x += s.drift;
      if (s.x < -2) s.x = w + 2;
      if (s.x > w + 2) s.x = -2;
    }

    // Shooting stars
    if (t - lastShooter > 4200 && Math.random() < 0.012) {
      spawnShooter();
      lastShooter = t;
    }
    for (let i = shooters.length - 1; i >= 0; i--) {
      const sh = shooters[i];
      sh.life++;
      sh.x += sh.vx;
      sh.y += sh.vy;

      const trail = 80;
      const grad = ctx.createLinearGradient(sh.x - sh.vx * 6, sh.y - sh.vy * 6, sh.x, sh.y);
      grad.addColorStop(0, "rgba(255,255,255,0)");
      grad.addColorStop(0.5, "rgba(100,255,218,0.4)");
      grad.addColorStop(1, "rgba(255,255,255,0.95)");
      ctx.strokeStyle = grad;
      ctx.lineWidth = 1.6;
      ctx.beginPath();
      ctx.moveTo(sh.x - sh.vx * 6, sh.y - sh.vy * 6);
      ctx.lineTo(sh.x, sh.y);
      ctx.stroke();

      if (sh.life > sh.maxLife || sh.x < -100 || sh.x > w + 100 || sh.y > h + 100) {
        shooters.splice(i, 1);
      }
    }

    requestAnimationFrame(draw);
  }

  window.addEventListener("resize", resize);
  resize();
  requestAnimationFrame(draw);
})();
