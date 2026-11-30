/* Golden Hoard – generatywna grafika okładki (p5.js): skarb monet ułożony w spiralę Vogla.
 * Moneta n: kąt n·137,507764°, promień c·√n. Nominał (rozmiar i metal) = n mod F (Fibonacci),
 * przesunięty o liczbę przekroczonych rund Fibonacciego – ta sama arytmetyka co Golden Stitch.
 * Rysowanie od zewnątrz do środka, więc środek spirali leży na wierzchu stosu. Ten sam seed → ten sam obraz.
 */
(function (root) {
  const GA = Math.PI * (3 - Math.sqrt(5));
  const FIB = [1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610, 987, 1597];
  // [względny promień, metal]  – dime, penny, nickel, quarter, dollar, half
  const KINDS = [[17.91, 'silver'], [19.05, 'copper'], [21.21, 'silver'], [24.26, 'silver'],
                 [26.49, 'gold'], [19.05, 'copper'], [30.61, 'silver'], [26.49, 'gold']];
  const METALS = {
    copper: ['#f3b07a', '#c46a35', '#6e3215'],
    silver: ['#f4f6f8', '#b9c0c8', '#5d6671'],
    gold:   ['#ffe39a', '#d9a634', '#7a5410'],
  };

  function grain(p, cfg) {
    const n = Math.floor(cfg.W * cfg.H / 900 * cfg.grain);
    p.noStroke();
    for (let i = 0; i < n; i++) {
      const light = p.random() < 0.5;
      p.fill(light ? 255 : 0, light ? 6 : 10);
      const s = p.random(0.6, 1.8) * cfg.unitPx / 90;
      p.rect(p.random(cfg.W), p.random(cfg.H), s, s);
    }
  }

  function coin(p, x, y, r, metal, rot, cfg) {
    const [hi, mid, lo] = METALS[metal].map(c => p.color(c));
    const ctx = p.drawingContext;
    // cień
    p.noStroke();
    p.fill(0, 0, 0, 110);
    p.circle(x + r * 0.10, y + r * 0.14, r * 2.08);
    // ciało: gradient radialny ze światłem z lewej-góry
    const g = ctx.createRadialGradient(x - r * 0.45, y - r * 0.5, r * 0.08, x, y, r * 1.05);
    g.addColorStop(0, hi.toString()); g.addColorStop(0.55, mid.toString()); g.addColorStop(1, lo.toString());
    ctx.fillStyle = g;
    ctx.beginPath(); ctx.arc(x, y, r, 0, Math.PI * 2); ctx.fill();
    // rant z ząbkami
    p.stroke(p.lerpColor(lo, p.color(0), 0.25)); p.strokeWeight(Math.max(1, r * 0.035));
    const n = Math.max(48, Math.floor(r * 1.4));
    for (let i = 0; i < n; i++) {
      const a = (i / n) * Math.PI * 2;
      p.line(x + Math.cos(a) * r * 0.9, y + Math.sin(a) * r * 0.9, x + Math.cos(a) * r * 0.985, y + Math.sin(a) * r * 0.985);
    }
    // wewnętrzny pierścień (wypukły: jasny górą, ciemny dołem)
    p.noFill();
    p.strokeWeight(r * 0.045);
    p.stroke(p.red(hi), p.green(hi), p.blue(hi), 200); p.arc(x, y, r * 1.62, r * 1.62, Math.PI * 0.85, Math.PI * 1.85);
    p.stroke(p.red(lo), p.green(lo), p.blue(lo), 200); p.arc(x, y, r * 1.62, r * 1.62, Math.PI * 1.85, Math.PI * 2.85);
    // perełki wzdłuż obwodu (jak gwiazdki na monecie), obrót zależny od monety
    p.noStroke();
    for (let k = 0; k < 13; k++) {
      const a = rot + Math.PI * (0.15 + 0.7 * k / 12);
      p.fill(p.red(lo), p.green(lo), p.blue(lo), 170);
      p.circle(x + Math.cos(a) * r * 0.66, y + Math.sin(a) * r * 0.66, r * 0.07);
      p.fill(p.red(hi), p.green(hi), p.blue(hi), 160);
      p.circle(x + Math.cos(a) * r * 0.66 - r * 0.012, y + Math.sin(a) * r * 0.66 - r * 0.012, r * 0.03);
    }
    // „portret”: miękkie wzniesienie w środku
    const g2 = ctx.createRadialGradient(x - r * 0.18, y - r * 0.22, r * 0.02, x, y, r * 0.5);
    g2.addColorStop(0, hi.toString()); g2.addColorStop(1, 'rgba(0,0,0,0)');
    ctx.globalAlpha = 0.55; ctx.fillStyle = g2;
    ctx.beginPath(); ctx.arc(x, y, r * 0.5, 0, Math.PI * 2); ctx.fill(); ctx.globalAlpha = 1;
    // błysk
    p.stroke(255, 255, 255, 150); p.strokeWeight(r * 0.05); p.noFill();
    p.arc(x, y, r * 1.86, r * 1.86, Math.PI * 1.1, Math.PI * 1.38);
  }

  function render(p, cfg) {
    cfg = Object.assign({ seed: 1, count: 380, spacing: 60, armsF: 8, jitter: 0.12, grain: 1, unitPx: 300,
                          ground: '#0f2238', glow: '#1f4466', scale: 1.0 }, cfg);
    p.randomSeed(cfg.seed); p.noiseSeed(cfg.seed);
    // tło: granat z poświatą w złotym punkcie
    const ctx = p.drawingContext;
    const bg = ctx.createRadialGradient(cfg.cx, cfg.cy, 0, cfg.cx, cfg.cy, Math.max(cfg.W, cfg.H) * 0.9);
    bg.addColorStop(0, cfg.glow); bg.addColorStop(1, cfg.ground);
    ctx.fillStyle = bg; ctx.fillRect(0, 0, cfg.W, cfg.H);
    grain(p, cfg);
    const F = cfg.armsF;
    const items = [];
    for (let n = 1; n <= cfg.count; n++) {
      const rounds = FIB.filter(f => f <= n).length;
      const kind = KINDS[(n % F + rounds) % KINDS.length];
      const a = n * GA, rad = cfg.spacing * Math.sqrt(n);
      const x = cfg.cx + Math.cos(a) * rad, y = cfg.cy + Math.sin(a) * rad;
      const grow = 0.75 + 0.5 * Math.min(1, Math.sqrt(n / cfg.count));     // większe na zewnątrz
      const r = kind[0] / 30.61 * cfg.spacing * 0.82 * grow * cfg.scale * (1 + p.random(-cfg.jitter, cfg.jitter) * 0.3);
      items.push({ x, y, r, metal: kind[1], rot: p.random(Math.PI * 2), n });
    }
    items.sort((a, b) => b.n - a.n);           // zewnętrzne pierwsze, środek na wierzchu
    for (const it of items) {
      if (it.x < -it.r * 2 || it.x > cfg.W + it.r * 2 || it.y < -it.r * 2 || it.y > cfg.H + it.r * 2) continue;
      coin(p, it.x, it.y, it.r, it.metal, it.rot, cfg);
    }
  }

  root.GoldenHoard = { render };
})(typeof window !== 'undefined' ? window : this);
