(function () {
  const kanvas = document.getElementById("animasiCuaca");
  const sliderHujan = document.getElementById("hujan");
  if (!kanvas || window.matchMedia("(prefers-reduced-motion: reduce)").matches) return;
  const ctx = kanvas.getContext("2d");

  const W = 960;
  const H = 640;
  const GY = 430;
  const MAKS_TETES = 260;
  const MAKS_AWAN = 5;

  function acak(a, b) {
    return a + Math.random() * (b - a);
  }
  function batasi(x, bawah, atas) {
    return Math.max(bawah, Math.min(atas, x));
  }

  function buatAwan(diKiri) {
    return {
      x: diKiri ? acak(-260, -120) : acak(-100, W + 100),
      y: acak(40, 190),
      skala: acak(0.7, 1.3),
      laju: acak(6, 14),
      bulatan: Array.from({ length: 6 }, function () {
        return { dx: acak(-55, 55), dy: acak(-10, 10), r: acak(18, 34) };
      }),
    };
  }

  function buatTetes(sebar) {
    return {
      x: acak(-40, W + 120),
      y: sebar ? acak(-20, GY) : acak(-60, -10),
      panjang: acak(12, 24),
      laju: acak(520, 760),
      tanah: GY + acak(-2, 14),
    };
  }

  const awan = Array.from({ length: MAKS_AWAN }, function () { return buatAwan(false); });
  const tetes = [];
  const percik = [];

  function aturUkuran() {
    const kotak = kanvas.getBoundingClientRect();
    const dpr = window.devicePixelRatio || 1;
    kanvas.width = Math.max(1, Math.round(kotak.width * dpr));
    kanvas.height = Math.max(1, Math.round(kotak.height * dpr));
  }
  new ResizeObserver(aturUkuran).observe(kanvas);

  function gambarAwan(a, mendung) {
    const abu = Math.round(255 - 110 * mendung);
    ctx.fillStyle = "rgba(" + abu + "," + (abu + 4) + "," + (abu + 10) + "," + (0.35 + 0.3 * mendung) + ")";
    ctx.beginPath();
    for (const b of a.bulatan) {
      ctx.moveTo(a.x + b.dx * a.skala + b.r * a.skala, a.y + b.dy * a.skala);
      ctx.arc(a.x + b.dx * a.skala, a.y + b.dy * a.skala, b.r * a.skala, 0, Math.PI * 2);
    }
    ctx.fill();
  }

  let waktuLalu = performance.now();

  function langkah(sekarang) {
    const dt = Math.min(0.05, (sekarang - waktuLalu) / 1000);
    waktuLalu = sekarang;

    const hujan = Number(sliderHujan.value);
    const mendung = batasi(hujan / 400, 0, 1);
    const lebat = batasi((hujan - 120) / 380, 0, 1);

    ctx.setTransform(kanvas.width / W, 0, 0, kanvas.height / H, 0, 0);
    ctx.clearRect(0, 0, W, H);

    const jumlahAwan = 1 + Math.round((MAKS_AWAN - 1) * mendung);
    for (let i = 0; i < awan.length; i++) {
      const a = awan[i];
      a.x += a.laju * (1 + mendung) * dt;
      if (a.x > W + 140) awan[i] = buatAwan(true);
      if (i < jumlahAwan) gambarAwan(a, mendung);
    }

    const target = Math.round(MAKS_TETES * lebat);
    while (tetes.length < target) tetes.push(buatTetes(true));
    tetes.length = target;

    ctx.strokeStyle = "rgba(220, 232, 248, " + (0.35 + 0.35 * lebat) + ")";
    ctx.lineWidth = 1.3;
    ctx.lineCap = "round";
    ctx.beginPath();
    for (let i = 0; i < tetes.length; i++) {
      const t = tetes[i];
      t.y += t.laju * dt;
      t.x -= t.laju * 0.25 * dt;
      if (t.y >= t.tanah) {
        percik.push({ x: t.x, y: t.tanah, umur: 0 });
        tetes[i] = buatTetes(false);
        continue;
      }
      ctx.moveTo(t.x, t.y);
      ctx.lineTo(t.x + t.panjang * 0.25, t.y - t.panjang);
    }
    ctx.stroke();

    ctx.lineWidth = 1;
    for (let i = percik.length - 1; i >= 0; i--) {
      const p = percik[i];
      p.umur += dt;
      if (p.umur > 0.3) {
        percik.splice(i, 1);
        continue;
      }
      const k = p.umur / 0.3;
      ctx.strokeStyle = "rgba(225, 236, 250, " + (0.6 * (1 - k)) + ")";
      ctx.beginPath();
      ctx.ellipse(p.x, p.y, 2 + 6 * k, 1 + 2 * k, 0, 0, Math.PI * 2);
      ctx.stroke();
    }

    requestAnimationFrame(langkah);
  }

  requestAnimationFrame(langkah);
})();
