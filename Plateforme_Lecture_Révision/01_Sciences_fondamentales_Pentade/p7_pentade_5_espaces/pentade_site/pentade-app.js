/* pentade-app.js — Application opérationnelle Pentade (5 espaces).
   Charte Réseau Claude/Vial : Atkinson Hyperlegible Next, 0 italique, 0 SVG médical,
   connecteurs orthogonaux en bus, dévoilement progressif, bouton ↺, 18 courbes <canvas>
   en unités suisses (kPa / mmHg, altitude La Chaux-de-Fonds 1000 m), intégration VialProg. */
(function () {
  "use strict";

  const STATE = {
    data: null,
    mode: "theorie",          // "theorie" | "pratique"
    espace: "anatomie",       // anatomie | physiologie | semiologie | physiopathologie | pharmacologie
    systemeId: null,
    organeId: null,
    lentilleId: null,
    searchMode: "organe",     // "organe" | "notion"
    searchQuery: "",
    openBranches: new Set(),
    activeCourbe: "wiggers",
    quizIndex: 0,
    quizScore: 0,
    quizAnswered: 0,
    quizFilterSys: "all",
    quizLocked: false,
  };

  /* ---------- Utilitaires ---------- */
  const norm = (s) =>
    String(s || "")
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "")
      .toLowerCase();

  const esc = (s) =>
    String(s == null ? "" : s).replace(/[&<>"]/g, (c) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c]));

  const trunc45 = (s) => {
    const t = String(s || "").trim();
    return t.length <= 45 ? t : t.slice(0, 42).trimEnd() + "...";
  };

  const fmtFr = (txt) => String(txt).replace(/(\d)\.(\d)/g, "$1,$2");

  /* ---------- Moteur de courbes physiologiques sur <canvas> (équations de fenetres.js) ---------- */
  const kPa = (mm) => mm * 0.1333;
  const mmHg = (k) => k / 0.1333;
  const H0 = { EDV: 120, Ees: 2.75, Ea: 1.6, V0: 10, A: 0.31, k: 0.03, G: 0, FC: 70 };

  function hemo(o) {
    const p = Object.assign({}, H0, o || {});
    const ESV = (p.Ea * p.EDV + p.Ees * p.V0 + p.G) / (p.Ees + p.Ea);
    const VES = Math.max(1, p.EDV - ESV);
    const Pa = p.Ea * VES;
    return Object.assign(p, {
      ESV,
      VES,
      FE: VES / p.EDV,
      PesLV: p.Ees * (ESV - p.V0),
      PaoEs: Pa,
      PaoSys: Pa * 1.1,
      Pad: Math.max(30, Pa * 0.72),
      Plv: Pa * 1.1 + p.G,
      DC: (VES * p.FC) / 1000,
      edp: (v) => p.A * (Math.exp(p.k * (v - p.V0)) - 1),
    });
  }

  function toile(C, W, H) {
    const c = document.createElement("canvas");
    c.width = W || 520;
    c.height = H || 300;
    C.appendChild(c);
    return c.getContext("2d");
  }

  function axes(x, W, H, m, xr, yr, xl, yl) {
    x.clearRect(0, 0, W, H);
    x.strokeStyle = "#8a94a3";
    x.lineWidth = 1;
    x.font = '11px "Atkinson Hyperlegible Next", sans-serif';
    x.fillStyle = "#3a4556";
    x.beginPath();
    x.moveTo(m, H - m);
    x.lineTo(W - 10, H - m);
    x.moveTo(m, H - m);
    x.lineTo(m, 10);
    x.stroke();
    for (let i = 0; i <= 5; i++) {
      const vx = xr[0] + ((xr[1] - xr[0]) * i) / 5;
      const vy = yr[0] + ((yr[1] - yr[0]) * i) / 5;
      const px = m + ((W - m - 10) * i) / 5;
      const py = H - m - ((H - m - 10) * i) / 5;
      x.fillText((+vx.toFixed(1)).toString(), px - 8, H - m + 14);
      x.textAlign = "right";
      x.fillText((+vy.toFixed(2)).toString(), m - 5, py + 4);
      x.textAlign = "left";
      x.strokeStyle = "#e3e7ec";
      x.beginPath();
      x.moveTo(px, H - m);
      x.lineTo(px, 10);
      x.moveTo(m, py);
      x.lineTo(W - 10, py);
      x.stroke();
    }
    x.fillStyle = "#0f1c2e";
    x.fillText(xl, W - 170, H - 6);
    x.save();
    x.translate(11, H / 2 + 30);
    x.rotate(-Math.PI / 2);
    x.fillText(yl, 0, 0);
    x.restore();
    return (vx, vy) => [
      m + ((vx - xr[0]) / (xr[1] - xr[0])) * (W - m - 10),
      H - m - ((vy - yr[0]) / (yr[1] - yr[0])) * (H - m - 10),
    ];
  }

  function curseur(C, lab, min, max, pas, val, cb) {
    const d = document.createElement("label");
    d.className = "cur";
    d.innerHTML = `<span>${esc(lab)}</span><input type="range" min="${min}" max="${max}" step="${pas}" value="${val}"><output>${val}</output>`;
    C.appendChild(d);
    const inp = d.querySelector("input");
    const out = d.querySelector("output");
    inp.oninput = () => {
      out.textContent = fmtFr(inp.value);
      cb();
    };
    const getter = () => +inp.value;
    getter.set = (v) => {
      inp.value = v;
      out.textContent = fmtFr(v);
    };
    return getter;
  }

  function boutons(C, liste, cb) {
    const b = document.createElement("div");
    b.className = "boutons";
    C.appendChild(b);
    for (const [label, val] of liste) {
      const e = document.createElement("button");
      e.type = "button";
      e.textContent = label;
      e.onclick = () => cb(val);
      b.appendChild(e);
    }
    return b;
  }

  const COURBE_MODELES = {
    odc(C) {
      const x = toile(C);
      const note = document.createElement("p");
      const pH = curseur(C, "pH", 7.0, 7.7, 0.01, 7.4, d);
      const T = curseur(C, "Température (°C)", 34, 41, 0.1, 37, d);
      const D = curseur(C, "2,3-DPG (mmol/l)", 3, 8, 0.1, 5, d);
      C.appendChild(note);
      const sat = (P, p50) => (Math.pow(P, 2.7) / (Math.pow(P, 2.7) + Math.pow(p50, 2.7))) * 100;
      function d() {
        const P = axes(x, 520, 300, 40, [0, 16], [0, 100], "PaO2 (kPa)", "SaO2 (%)");
        const p0 = 3.55;
        const p50 = p0 * Math.pow(10, -0.48 * (pH() - 7.4) + 0.024 * (T() - 37) + 0.03 * (D() - 5));
        for (const [pp, col, w] of [[p0, "#9aa3ad", 1.5], [p50, "#1f5fa8", 2.5]]) {
          x.strokeStyle = col;
          x.lineWidth = w;
          x.beginPath();
          for (let k = 0; k <= 160; k++) {
            const v = k / 10;
            const [a, b] = P(v, sat(v, pp));
            k ? x.lineTo(a, b) : x.moveTo(a, b);
          }
          x.stroke();
        }
        const [a, b] = P(p50, 50);
        x.fillStyle = "#c42b2b";
        x.beginPath();
        x.arc(a, b, 4, 0, Math.PI * 2);
        x.fill();
        x.fillText("P50 = " + fmtFr(p50.toFixed(2)) + " kPa", a + 6, b - 6);
        const s =
          p50 > p0 + 0.05
            ? "La courbe se déplace à droite : l'hémoglobine libère plus facilement l'O2 aux tissus (effet Bohr)."
            : p50 < p0 - 0.05
            ? "La courbe se déplace à gauche : l'hémoglobine retient l'O2 (alcalose, hypothermie, HbF, CO)."
            : "La courbe est normale : P50 ≈ 3,5 kPa.";
        note.textContent = fmtFr(s + " À 8 kPa de PaO2, la saturation vaut " + sat(8, p50).toFixed(0) + " % : sous ce seuil, elle chute vite.");
      }
      d();
    },

    hh(C) {
      const x = toile(C);
      const note = document.createElement("p");
      const H = curseur(C, "HCO3- (mmol/l)", 5, 45, 1, 24, d);
      const K = curseur(C, "PaCO2 (kPa)", 2, 12, 0.1, 5.3, d);
      C.appendChild(note);
      function d() {
        const P = axes(x, 520, 300, 40, [2, 12], [6.9, 7.8], "PaCO2 (kPa)", "pH");
        for (const h of [12, 24, 36]) {
          x.strokeStyle = "#b8c1cc";
          x.beginPath();
          for (let k = 0; k <= 100; k++) {
            const pc = 2 + k / 10;
            const ph = 6.1 + Math.log10(h / (0.23 * pc));
            const [a, b] = P(pc, Math.max(6.9, Math.min(7.8, ph)));
            k ? x.lineTo(a, b) : x.moveTo(a, b);
          }
          x.stroke();
          const [a, b] = P(11.5, Math.min(7.78, Math.max(6.92, 6.1 + Math.log10(h / (0.23 * 11.5)))));
          x.fillStyle = "#3a4556";
          x.fillText("HCO3- " + h, a - 38, b - 4);
        }
        const [n1, n2] = P(4.7, 7.45);
        const [n3, n4] = P(6.0, 7.35);
        x.fillStyle = "rgba(29,122,79,0.18)";
        x.fillRect(n1, n2, n3 - n1, n4 - n2);
        const ph = 6.1 + Math.log10(H() / (0.23 * K()));
        const [a, b] = P(K(), Math.max(6.9, Math.min(7.8, ph)));
        x.fillStyle = "#c42b2b";
        x.beginPath();
        x.arc(a, b, 5, 0, Math.PI * 2);
        x.fill();
        note.textContent = fmtFr(
          "pH = 6,1 + log(HCO3- / (0,23 x PaCO2)) = " +
            ph.toFixed(2) +
            ". Le rectangle vert marque la zone normale ; le poumon règle PaCO2 (horizontal), le rein règle HCO3- (isoplèthes)."
        );
      }
      d();
    },

    alveolaire(C) {
      const note = document.createElement("p");
      boutons(C, [["Niveau mer (101,3 kPa)", 101.3], ["La Chaux-de-Fonds 1000 m (90 kPa)", 90.0], ["Haute altitude 3000 m (70 kPa)", 70.0]], (v) => {
        Pa.set(v);
        d();
      });
      const F = curseur(C, "FiO2", 0.21, 1, 0.01, 0.21, d);
      const Pa = curseur(C, "Pression atmosphérique (kPa)", 60, 102, 0.1, 90.0, d);
      const K = curseur(C, "PaCO2 (kPa)", 2, 12, 0.1, 5.3, d);
      const O = curseur(C, "PaO2 mesurée (kPa)", 3, 60, 0.1, 10.5, d);
      const A = curseur(C, "Âge (ans)", 18, 95, 1, 40, d);
      C.appendChild(note);
      function d() {
        const PA = F() * (Pa() - 6.3) - K() / 0.8;
        const g = PA - O();
        const gn = kPa(A() / 4 + 4);
        note.innerHTML = fmtFr(
          `PAO2 = FiO2 x (Patm - 6,3) - PaCO2 / 0,8 = <strong>${PA.toFixed(1)} kPa</strong>. Gradient A-a = <strong>${g.toFixed(1)} kPa</strong> (attendu <= ${gn.toFixed(1)} kPa pour l'âge). ` +
            (g > gn + 0.3
              ? "Gradient élevé : hypoxémie d'origine pulmonaire (shunt, effet V/Q, trouble de diffusion)."
              : "Gradient normal : une hypoxémie oriente vers une hypoventilation alvéolaire ou une altitude/FiO2 basse.")
        );
      }
      d();
    },

    gazometrie(C) {
      const note = document.createElement("p");
      const p = curseur(C, "pH", 6.9, 7.7, 0.01, 7.25, d);
      const K = curseur(C, "PaCO2 (kPa)", 2, 12, 0.1, 3.2, d);
      const H = curseur(C, "HCO3- (mmol/l)", 5, 45, 1, 10, d);
      C.appendChild(note);
      function d() {
        const ph = p(), k = K(), h = H();
        let t;
        if (ph < 7.35) {
          if (h < 22) {
            const att = kPa(1.5 * h + 8);
            t =
              "Acidose métabolique. PaCO2 attendue (Winter) = " +
              (att - kPa(2)).toFixed(1) +
              "-" +
              (att + kPa(2)).toFixed(1) +
              " kPa : " +
              (k < att - kPa(2) ? "alcalose respiratoire associée." : k > att + kPa(2) ? "acidose respiratoire associée." : "compensation respiratoire adaptée.") +
              " Calculez ensuite le trou anionique.";
          } else if (k > 6) {
            const dm = mmHg(k) - 40;
            t = "Acidose respiratoire. HCO3- attendu : " + (24 + dm / 10).toFixed(0) + " (aigu) à " + (24 + (3.5 * dm) / 10).toFixed(0) + " mmol/l (chronique).";
          } else t = "Acidémie sans cause évidente : vérifiez les valeurs.";
        } else if (ph > 7.45) {
          if (h > 26) {
            const att = kPa(0.7 * h + 21);
            t = "Alcalose métabolique. PaCO2 attendue ≈ " + att.toFixed(1) + " +/- 0,3 kPa.";
          } else if (k < 4.7) {
            const dm = 40 - mmHg(k);
            t = "Alcalose respiratoire. HCO3- attendu : " + (24 - (2 * dm) / 10).toFixed(0) + " (aigu) à " + (24 - (5 * dm) / 10).toFixed(0) + " mmol/l (chronique).";
          } else t = "Alcalémie sans cause évidente : vérifiez les valeurs.";
        } else {
          t = (k > 6 && h > 26) || (k < 4.7 && h < 22) ? "pH normal avec PaCO2 et HCO3- anormaux : trouble mixte." : "Gaz du sang dans les normes.";
        }
        const calc = 6.1 + Math.log10(h / (0.23 * k));
        note.innerHTML = fmtFr(
          `<strong>${esc(t)}</strong><br>Contrôle Henderson-Hasselbalch : pH calculé = ${calc.toFixed(2)}` +
            (Math.abs(calc - ph) > 0.03 ? " (discordance avec le pH saisi)." : " (valeurs cohérentes).")
        );
      }
      d();
    },

    spiro(C) {
      let mode = "normal";
      boutons(C, [["Normal", "normal"], ["Obstructif", "obstructif"], ["Restrictif", "restrictif"]], (m) => {
        mode = m;
        d();
      });
      const x = toile(C);
      const note = document.createElement("p");
      C.appendChild(note);
      function boucle(V, pic, conc) {
        const pts = [];
        for (let i = 0; i <= 100; i++) {
          const v = (V * i) / 100;
          const f = i < 12 ? (pic * i) / 12 : pic * Math.pow((V - v) / (V * 0.88), conc);
          pts.push([v, f]);
        }
        for (let i = 100; i >= 0; i--) {
          const v = (V * i) / 100;
          pts.push([v, -0.6 * pic * Math.sin((Math.PI * i) / 100)]);
        }
        return pts;
      }
      function d() {
        const P = axes(x, 520, 300, 40, [0, 6], [-6, 10], "Volume (l)", "Débit (l/s)");
        const ref = boucle(5, 9, 1);
        const cur = mode === "normal" ? ref : mode === "obstructif" ? boucle(5.2, 5, 2.2) : boucle(3, 7.5, 1);
        for (const [pts, col, w] of [[ref, "#9aa3ad", 1.5], [cur, "#1f5fa8", 2.5]]) {
          x.strokeStyle = col;
          x.lineWidth = w;
          x.beginPath();
          pts.forEach(([v, f], i) => {
            const [a, c] = P(v, f);
            i ? x.lineTo(a, c) : x.moveTo(a, c);
          });
          x.stroke();
        }
        note.textContent = {
          normal: "Boucle normale : pic expiratoire rapide puis décroissance linéaire ; VEMS/CVF >= 0,7.",
          obstructif: "Trouble obstructif (asthme, BPCO) : concavité expiratoire marquée et rapport VEMS/CVF < 0,7.",
          restrictif: "Trouble restrictif (fibrose, paroi) : boucle rétrécie, volumes abaissés, VEMS/CVF normal ou élevé.",
        }[mode];
      }
      d();
    },

    wiggers(C) {
      boutons(C, [["Normal", { Ees: 2.75, G: 0, FC: 70 }], ["RA serré", { G: 60 }], ["Tachycardie", { FC: 140 }]], (s) => {
        if (s.FC !== undefined) F.set(s.FC);
        if (s.Ees !== undefined) E.set(s.Ees);
        if (s.G !== undefined) G.set(s.G);
        d();
      });
      const x = toile(C, 560, 360);
      const note = document.createElement("p");
      const F = curseur(C, "FC (/min)", 40, 180, 1, 70, d);
      const E = curseur(C, "Contractilité Ees (mmHg/ml)", 0.8, 5, 0.05, 2.75, d);
      const G = curseur(C, "Gradient aortique moyen (mmHg)", 0, 100, 1, 0, d);
      C.appendChild(note);
      function d() {
        const h = hemo({ FC: F(), Ees: E(), G: G() });
        const T = 60 / h.FC, Ts = 0.35 * Math.sqrt(T), t1 = 0.09, t2 = 0.04 + Ts, t3 = t2 + 0.08, Tf = T - t3;
        const W = 560, m = 46, X = (t) => m + ((t + 0.1) / T) * (W - m - 10);
        x.clearRect(0, 0, W, 360);
        x.font = '11px "Atkinson Hyperlegible Next", sans-serif';
        x.fillStyle = "#3a4556";
        const Yp = (p) => 205 - (p / Math.max(160, h.PaoSys + 1.6 * h.G + 10)) * 190;
        const Yv = (v) => 285 - ((v - h.ESV + 5) / (h.VES + 10)) * 60;
        x.strokeStyle = "#e3e7ec";
        for (let p = 0; p <= 160; p += 40) {
          x.beginPath();
          x.moveTo(m, Yp(p));
          x.lineTo(W - 10, Yp(p));
          x.stroke();
          x.fillText(p, m - 28, Yp(p) + 4);
        }
        x.fillText("mmHg", 4, Yp(0) + 16);
        x.fillText("Vol VG", 4, 240);
        x.fillText("ECG", 4, 336);
        const pv = [], pa = [], po = [], vv = [], ecg = [];
        for (let i = 0; i <= 400; i++) {
          const t0 = -0.1 + (i / 400) * T, t = t0 < 0 ? t0 + T : t0;
          let P, V, O, A;
          const dia = t < t1 ? t + T - t2 : t - t2;
          const Pao = h.Pad + (h.PaoEs - h.Pad) * Math.exp(-dia / (0.45 * T)) * Math.pow(Math.max(0.01, 1 - dia / (T - Ts + 0.05)), 0.3);
          if (t < 0.04) { P = h.edp(h.EDV); V = h.EDV; O = Pao; }
          else if (t < t1) { const u = (t - 0.04) / 0.05; P = h.edp(h.EDV) + ((Pao - h.edp(h.EDV)) * (1 - Math.cos(Math.PI * u))) / 2; V = h.EDV; O = Pao; }
          else if (t < t2) { const u = (t - t1) / (t2 - t1); const Pa2 = h.Pad + (h.PaoEs - h.Pad) * u + (h.PaoSys - (h.Pad + (h.PaoEs - h.Pad) * 0.5)) * Math.sin(Math.PI * u); O = Pa2; P = Pa2 + h.G * 1.57 * Math.sin(Math.PI * u); V = h.EDV - (h.VES * (1 - Math.cos(Math.PI * u))) / 2; }
          else if (t < t3) { const u = (t - t2) / 0.08; P = h.PaoEs + ((h.edp(h.ESV) - h.PaoEs) * (1 - Math.cos(Math.PI * u))) / 2; V = h.ESV; O = Pao; }
          else { const u = (t - t3) / Tf; const f = u < 0.45 ? 0.75 * Math.sin((Math.PI / 2) * (u / 0.45)) : u < 0.8 ? 0.75 + 0.05 * ((u - 0.45) / 0.35) : 0.8 + 0.2 * ((u - 0.8) / 0.2); V = h.ESV + h.VES * f; P = h.edp(V); O = Pao; }
          A = h.edp(h.EDV) * 0.6 + (t > t3 ? (t3 + 0.06 > t ? 3 : 0) : 0) + (t > T - 0.12 ? 3 * Math.sin((Math.PI * (t - T + 0.12)) / 0.12) : 0) + (t > t1 && t < t3 ? (4 * (t - t1)) / (t3 - t1) : 0);
          const tq = t < T - 0.2 ? t : t - T;
          const P_ = 0.15 * Math.exp(-Math.pow((t - (T - 0.12)) / 0.025, 2));
          const Q = 1.1 * Math.exp(-Math.pow(tq / 0.012, 2)) - 0.25 * Math.exp(-Math.pow((tq - 0.03) / 0.01, 2));
          const Tw = 0.3 * Math.exp(-Math.pow((t - (t2 - 0.05)) / 0.045, 2));
          pv.push([X(t0), Yp(P)]); po.push([X(t0), Yp(O)]); pa.push([X(t0), Yp(A)]); vv.push([X(t0), Yv(V)]); ecg.push([X(t0), 336 - (P_ + Q + Tw) * 35]);
        }
        const tr = (pts, col, w) => { x.strokeStyle = col; x.lineWidth = w; x.beginPath(); pts.forEach((p, i) => (i ? x.lineTo(p[0], p[1]) : x.moveTo(p[0], p[1]))); x.stroke(); x.lineWidth = 1; };
        tr(po, "#c0392b", 2); tr(pv, "#1f5fa8", 2.4); tr(pa, "#1d7a4f", 1.6); tr(vv, "#7a3fa0", 2); tr(ecg, "#0f1c2e", 1.4);
        for (const [t, l] of [[0.04, "B1"], [t2, "B2"]]) { x.strokeStyle = "#c42b2b"; x.setLineDash([4, 3]); x.beginPath(); x.moveTo(X(t), 15); x.lineTo(X(t), 345); x.stroke(); x.setLineDash([]); x.fillStyle = "#c42b2b"; x.fillText(l, X(t) + 3, 25); }
        const diaPct = Math.round(((T - Ts) / T) * 100);
        note.innerHTML = fmtFr(`Systole ${Math.round(Ts * 1000)} ms, diastole ${Math.round((T - Ts) * 1000)} ms (${diaPct} %). VES <strong>${Math.round(h.VES)} ml</strong>, FE <strong>${Math.round(h.FE * 100)} %</strong>, PA aortique ${Math.round(h.PaoSys)}/${Math.round(h.Pad)} mmHg. B1 = fermeture mitrale, B2 = fermeture aortique.`);
      }
      d();
    },

    pv(C) {
      boutons(C, [["Normal", { EDV: 120, Ees: 2.75, Ea: 1.6, k: 0.03, G: 0 }], ["ICFEr", { EDV: 200, Ees: 1.0, Ea: 1.6, k: 0.022, G: 0 }], ["ICFEp", { EDV: 115, Ees: 2.75, Ea: 1.9, k: 0.038, G: 0 }], ["RA", { EDV: 120, Ees: 3.5, Ea: 1.6, k: 0.035, G: 50 }]], (s) => {
        V.set(s.EDV); E.set(s.Ees); A.set(s.Ea); K.set(s.k); G.set(s.G); d();
      });
      const x = toile(C);
      const note = document.createElement("p");
      const V = curseur(C, "Précharge : VTD (ml)", 60, 260, 1, 120, d);
      const E = curseur(C, "Contractilité : Ees (mmHg/ml)", 0.6, 5, 0.05, 2.75, d);
      const A = curseur(C, "Postcharge : Ea (mmHg/ml)", 0.8, 4, 0.05, 1.6, d);
      const K = curseur(C, "Rigidité diastolique k", 0.018, 0.05, 0.001, 0.03, d);
      const G = curseur(C, "Gradient aortique (mmHg)", 0, 100, 1, 0, d);
      C.appendChild(note);
      function boucle(h) {
        const p = [[h.EDV, h.edp(h.EDV)], [h.EDV, h.Pad]];
        for (let i = 0; i <= 40; i++) {
          const u = i / 40, v = h.EDV - h.VES * u;
          const pr = u < 0.4 ? h.Pad + (h.Plv - h.Pad) * Math.sin(((Math.PI / 2) * u) / 0.4) : h.Plv + (h.PesLV - h.Plv) * Math.pow((u - 0.4) / 0.6, 1.5);
          p.push([v, pr]);
        }
        p.push([h.ESV, h.edp(h.ESV)]);
        for (let i = 0; i <= 30; i++) { const v = h.ESV + (h.VES * i) / 30; p.push([v, h.edp(v)]); }
        return p;
      }
      function d() {
        const h = hemo({ EDV: V(), Ees: E(), Ea: A(), k: K(), G: G() }), r = hemo({});
        const P = axes(x, 520, 300, 40, [0, 280], [0, 200], "Volume VG (ml)", "Pression VG (mmHg)");
        const tr = (pts, col, w, dash) => { x.strokeStyle = col; x.lineWidth = w; x.setLineDash(dash || []); x.beginPath(); pts.forEach(([a, b], i) => { const q = P(a, Math.min(200, b)); i ? x.lineTo(q[0], q[1]) : x.moveTo(q[0], q[1]); }); x.stroke(); x.setLineDash([]); x.lineWidth = 1; };
        tr(boucle(r), "#9aa3ad", 1.5); tr(boucle(h), "#c0392b", 2.5);
        tr([[h.V0, 0], [h.V0 + 200 / h.Ees, 200]], "#1f5fa8", 1.2, [5, 4]);
        tr(Array.from({ length: 60 }, (_, i) => [h.V0 + i * 4, h.edp(h.V0 + i * 4)]), "#1d7a4f", 1.2, [5, 4]);
        note.innerHTML = fmtFr(`VES <strong>${Math.round(h.VES)} ml</strong>, FE <strong>${Math.round(h.FE * 100)} %</strong>, PTDVG ${h.edp(h.EDV).toFixed(0)} mmHg. Boucle grise = normale ; pente bleue = Ees (contractilité).` + (h.edp(h.EDV) > 18 ? " PTDVG > 18 mmHg : congestion pulmonaire." : ""));
      }
      d();
    },

    starling(C) {
      boutons(C, [["Normal", { Ees: 2.75, Pm: 7, R: 0.8 }], ["Hémorragie", { Pm: 4 }], ["Remplissage", { Pm: 10 }], ["IC systolique", { Ees: 1.1 }], ["Inotrope", { Ees: 4 }]], (s) => {
        if (s.Ees !== undefined) E.set(s.Ees); if (s.Pm !== undefined) M.set(s.Pm); if (s.R !== undefined) R.set(s.R); d();
      });
      const x = toile(C);
      const note = document.createElement("p");
      const E = curseur(C, "Contractilité : Ees (mmHg/ml)", 0.6, 5, 0.05, 2.75, d);
      const M = curseur(C, "Pression systémique moyenne (mmHg)", 2, 14, 0.5, 7, d);
      const R = curseur(C, "Résistance retour veineux (mmHg·min/l)", 0.4, 1.6, 0.05, 0.8, d);
      const F = curseur(C, "FC (/min)", 40, 160, 1, 70, d);
      C.appendChild(note);
      const cf = (pod, o) => { const pf = Math.max(0.01, pod + 5), edv = 10 + Math.log(pf / 0.31 + 1) / 0.03; return hemo(Object.assign({ EDV: edv }, o)).DC; };
      function d() {
        const o = { Ees: E(), FC: F() }, vr = (p) => Math.max(0, (M() - Math.max(p, 0)) / R());
        const P = axes(x, 520, 300, 40, [-4, 16], [0, 14], "Pression OD (mmHg)", "Débit (l/min)");
        const tr = (f, col, w) => { x.strokeStyle = col; x.lineWidth = w; x.beginPath(); for (let i = 0; i <= 200; i++) { const p = -4 + i / 10, q = P(p, Math.min(14, f(p))); i ? x.lineTo(q[0], q[1]) : x.moveTo(q[0], q[1]); } x.stroke(); x.lineWidth = 1; };
        tr((p) => cf(p, {}), "#9aa3ad", 1.4); tr((p) => cf(p, o), "#c0392b", 2.5); tr(vr, "#1f5fa8", 2.5);
        let pt = null;
        for (let i = 0; i < 2000; i++) { const p = -4 + i / 100; if (cf(p, o) >= vr(p)) { pt = [p, vr(p)]; break; } }
        if (pt) { const q = P(pt[0], pt[1]); x.fillStyle = "#c42b2b"; x.beginPath(); x.arc(q[0], q[1], 5, 0, Math.PI * 2); x.fill(); x.fillText(fmtFr(`POD ${pt[0].toFixed(1)} mmHg · DC ${pt[1].toFixed(1)} l/min`), q[0] + 8, q[1] + 16); }
        note.textContent = "Point de fonctionnement = intersection entre la courbe cardiaque (Frank-Starling, rouge) et le retour veineux (Guyton, bleu).";
      }
      d();
    },

    ecg(C) {
      boutons(C, [["Normal", { FC: 70, PR: 160, QRS: 90, QT: 380, K: 4.2, ST: 0 }], ["Hyperkaliémie", { K: 7.2 }], ["Hypokaliémie", { K: 2.7, QT: 440 }], ["BAV 1", { PR: 280 }], ["Bloc de branche", { QRS: 150 }], ["QT long", { QT: 540 }], ["STEMI", { ST: 3 }]], (s) => {
        for (const [k, g] of Object.entries(Gx)) if (s[k] !== undefined) g.set(s[k]);
        d();
      });
      const x = toile(C, 620, 220);
      const note = document.createElement("p");
      const Gx = {
        FC: curseur(C, "FC (/min)", 30, 180, 1, 70, d),
        PR: curseur(C, "PR (ms)", 80, 400, 5, 160, d),
        QRS: curseur(C, "QRS (ms)", 60, 200, 5, 90, d),
        QT: curseur(C, "QT mesuré (ms)", 280, 640, 5, 380, d),
        K: curseur(C, "Kaliémie (mmol/l)", 2.0, 8.5, 0.1, 4.2, d),
        ST: curseur(C, "Décalage ST (mm)", -3, 5, 0.5, 0, d),
      };
      C.appendChild(note);
      function d() {
        const g = (k) => Gx[k](), K = g("K"), RR = 60 / g("FC");
        let pA = 0.15, tA = 0.3, tS = 0.05, uA = 0, st = g("ST") / 10, qrs = g("QRS") / 1000, qt = g("QT") / 1000, pr = g("PR") / 1000;
        if (K > 5.5) { tA = 0.3 + (K - 5.5) * 0.35; tS = 0.032; }
        if (K > 6.5) pA = Math.max(0, 0.15 - (K - 6.5) * 0.1);
        if (K > 7) qrs += (K - 7) * 0.06;
        if (K < 3.5) { tA = Math.max(0.05, (0.3 * (K - 2)) / 1.5); uA = (3.5 - K) * 0.12; st -= (3.5 - K) * 0.05; }
        const bat = (t) => {
          const P_ = pA * Math.exp(-Math.pow((t + pr - 0.05) / 0.025, 2));
          const s = qrs * 0.12;
          const Q = -0.12 * Math.exp(-Math.pow((t + qrs * 0.35) / s, 2)) + 1.2 * Math.exp(-Math.pow(t / s, 2)) - 0.3 * Math.exp(-Math.pow((t - qrs * 0.35) / s, 2));
          const S = st / (1 + Math.exp(-(t - qrs * 0.5) / 0.008)) / (1 + Math.exp((t - (qt - 0.17)) / 0.02));
          const Tw = tA * Math.exp(-Math.pow((t - (qt - 0.12)) / tS, 2));
          const U = uA * Math.exp(-Math.pow((t - (qt + 0.07)) / 0.04, 2));
          return P_ + Q + S + Tw + U;
        };
        const W = 620, H = 220, pxs = 100, mv = 38;
        x.clearRect(0, 0, W, H); x.fillStyle = "#fff5f5"; x.fillRect(0, 0, W, H);
        for (let i = 0; i <= W; i += 4) { x.strokeStyle = i % 20 ? "#f6d5d5" : "#eaa4a4"; x.beginPath(); x.moveTo(i, 0); x.lineTo(i, H); x.stroke(); }
        for (let j = 0; j <= H; j += 4) { x.strokeStyle = j % 20 ? "#f6d5d5" : "#eaa4a4"; x.beginPath(); x.moveTo(0, j); x.lineTo(W, j); x.stroke(); }
        x.strokeStyle = "#0f1c2e"; x.lineWidth = 1.6; x.beginPath();
        for (let i = 0; i < W; i++) { const t = i / pxs, k = Math.floor((t - 0.4) / RR), tt = t - 0.4 - k * RR, y = 120 - (bat(tt) + bat(tt - RR) + bat(tt + RR)) * mv; i ? x.lineTo(i, y) : x.moveTo(i, y); }
        x.stroke();
        const qtb = g("QT") / Math.sqrt(RR), qtf = g("QT") / Math.cbrt(RR), m = [];
        if (g("PR") > 200) m.push("PR > 200 ms (BAV 1)");
        if (qrs * 1000 >= 120) m.push("QRS >= 120 ms");
        if (qtf >= 500) m.push("QTc >= 500 ms : risque torsades de pointes");
        if (K > 5.5) m.push("Ondes T pointues (hyperkaliémie)");
        if (g("ST") >= 1) m.push("Sus-décalage ST (ischémie transmurale)");
        note.innerHTML = fmtFr(`25 mm/s, 10 mm/mV. QTc Bazett <strong>${Math.round(qtb)} ms</strong>, Fridericia <strong>${Math.round(qtf)} ms</strong>. ` + (m.length ? m.join(" · ") : "Tracé dans les normes."));
      }
      d();
    },

    pa(C) {
      let cl = "0";
      boutons(C, [["Sans médicament", "0"], ["Classe I (Na+)", "I"], ["Classe II (bêta)", "II"], ["Classe III (K+)", "III"], ["Classe IV (Ca2+)", "IV"]], (s) => { cl = s; d(); });
      const x = toile(C);
      const note = document.createElement("p");
      const K = curseur(C, "Kaliémie (mmol/l)", 2.5, 8, 0.1, 4.2, d);
      const S = curseur(C, "Tonus autonome (-1 vague / +1 symp)", -1, 1, 0.1, 0, d);
      C.appendChild(note);
      function d() {
        const P = axes(x, 520, 300, 40, [0, 600], [-100, 40], "Temps (ms)", "Potentiel (mV)");
        const k = K(), vr = 26.7 * Math.log(k / 140) + 5, apd = 280 * (cl === "III" ? 1.3 : 1) * (k < 3.5 ? 1.12 : k > 6 ? 0.88 : 1);
        const up = cl === "I" ? 12 : 2, pk = cl === "I" ? 18 : 30;
        const ven = (t) => { t -= 40; if (t < 0) return vr; if (t < up) return vr + ((pk - vr) * t) / up; if (t < up + 15) return pk - ((pk - 8) * (t - up)) / 15; if (t < apd * 0.7) return 8 - (10 * (t - up - 15)) / (apd * 0.7); const u = (t - apd * 0.7) / (apd * 0.3); return u < 1 ? -2 + ((vr + 2) * (1 - Math.cos(Math.PI * Math.min(u, 1)))) / 2 : vr; };
        const pente = 0.1 * (1 + 0.6 * S()) * (cl === "II" ? 0.6 : cl === "IV" ? 0.7 : 1), mdp = -60 - 6 * Math.max(0, -S()), tdep = (-40 - mdp) / pente, apn = 150 * (cl === "IV" ? 1.15 : 1), up2 = cl === "IV" ? 80 : 50;
        const nod = (t) => { const c = tdep + apn, tt = t % c; if (tt < tdep) return mdp + pente * tt; const u = tt - tdep; if (u < up2) return -40 + (50 * u) / up2; return 10 + (mdp - 10) * Math.min(1, (u - up2) / (apn - up2)); };
        const tr = (f, col, w) => { x.strokeStyle = col; x.lineWidth = w; x.beginPath(); for (let i = 0; i <= 600; i++) { const q = P(i, f(i)); i ? x.lineTo(q[0], q[1]) : x.moveTo(q[0], q[1]); } x.stroke(); x.lineWidth = 1; };
        tr(ven, "#c0392b", 2.5); tr(nod, "#1f5fa8", 2);
        const fc = Math.round(60000 / (tdep + apn));
        note.innerHTML = fmtFr(`Repos ventriculaire ${Math.round(vr)} mV ; durée PA ≈ ${Math.round(apd)} ms ; nœud sinusal FC ≈ <strong>${fc}/min</strong>.`);
      }
      d();
    },

    hemodyn(C) {
      let mode = "pam";
      boutons(C, [["PAM & RVP", "pam"], ["Sténose (Poiseuille)", "stenose"], ["Laplace (AAA)", "laplace"], ["Autorégulation", "auto"], ["Compliance (Windkessel)", "compl"]], (s) => { mode = s; d(); });
      const x = toile(C);
      const note = document.createElement("p");
      const A = curseur(C, "Débit cardiaque (l/min)", 1, 12, 0.1, 5, d);
      const B = curseur(C, "Résistances systémiques (Wood)", 6, 40, 0.5, 17, d);
      const Cc = curseur(C, "Sténose diamètre (%)", 0, 95, 1, 50, d);
      const D = curseur(C, "Diamètre aorte (mm)", 20, 90, 1, 40, d);
      const Ep = curseur(C, "PAM (mmHg)", 30, 200, 1, 90, d);
      const Co = curseur(C, "Compliance aortique (ml/mmHg)", 0.4, 2.5, 0.05, 1.6, d);
      C.appendChild(note);
      function d() {
        const dc = A(), rv = B(), pod = 4;
        if (mode === "pam") {
          const pam = dc * rv + pod, P = axes(x, 520, 300, 40, [0, 12], [0, 200], "Débit (l/min)", "PAM (mmHg)");
          x.strokeStyle = "#c0392b"; x.lineWidth = 2.4; x.beginPath(); x.moveTo(...P(0, pod)); x.lineTo(...P(12, Math.min(200, 12 * rv + pod))); x.stroke();
          const q = P(dc, Math.min(200, pam)); x.fillStyle = "#c42b2b"; x.beginPath(); x.arc(q[0], q[1], 5, 0, Math.PI * 2); x.fill();
          note.innerHTML = fmtFr(`PAM = DC x RVP + POD = <strong>${Math.round(pam)} mmHg</strong>.` + (pam < 65 ? " PAM < 65 mmHg : menace perfusion cérébrale et rénale." : ""));
        } else if (mode === "stenose") {
          const P = axes(x, 520, 300, 40, [0, 95], [0, 60], "Réduction diamètre (%)", "Résistance (x)"), f = (s) => 1 / Math.pow(1 - s / 100, 4);
          x.strokeStyle = "#c0392b"; x.lineWidth = 2.4; x.beginPath(); for (let s = 0; s <= 95; s++) { const q = P(s, Math.min(60, f(s))); s ? x.lineTo(q[0], q[1]) : x.moveTo(q[0], q[1]); } x.stroke();
          const s = Cc(), q = P(s, Math.min(60, f(s))); x.fillStyle = "#c42b2b"; x.beginPath(); x.arc(q[0], q[1], 5, 0, Math.PI * 2); x.fill();
          note.innerHTML = fmtFr(`Poiseuille (1/r4) : sténose de ${s} % multiplie la résistance par <strong>${f(s).toFixed(1)}</strong>.`);
        } else if (mode === "laplace") {
          const pam = Ep(), P = axes(x, 520, 300, 40, [20, 90], [0, 400], "Diamètre (mm)", "Tension pariétale");
          const T = (dd) => (pam * (dd / 2)) / (2 * Math.max(0.6, 2.2 - dd * 0.012)) / 10;
          x.strokeStyle = "#c0392b"; x.lineWidth = 2.4; x.beginPath(); for (let dd = 20; dd <= 90; dd++) { const q = P(dd, Math.min(400, T(dd))); dd > 20 ? x.lineTo(q[0], q[1]) : x.moveTo(q[0], q[1]); } x.stroke();
          const q = P(D(), Math.min(400, T(D()))); x.fillStyle = "#c42b2b"; x.beginPath(); x.arc(q[0], q[1], 5, 0, Math.PI * 2); x.fill();
          note.innerHTML = fmtFr(`Laplace (T = P x r / 2e) : à ${D()} mm, tension pariétale x <strong>${(T(D()) / T(40)).toFixed(1)}</strong> vs 40 mm (seuil chirurgical AAA >= 55 mm).`);
        } else if (mode === "auto") {
          const P = axes(x, 520, 300, 40, [0, 200], [0, 160], "PAM (mmHg)", "Débit organe (%)");
          const cb = (p, a, b) => (p < a ? (100 * p) / a : p > b ? 100 + (p - b) * 1.2 : 100);
          for (const [a, b2, col] of [[60, 150, "#1f5fa8"], [85, 175, "#c0392b"]]) {
            x.strokeStyle = col; x.lineWidth = 2.4; x.beginPath(); for (let p = 0; p <= 200; p++) { const q = P(p, Math.min(160, cb(p, a, b2))); p ? x.lineTo(q[0], q[1]) : x.moveTo(q[0], q[1]); } x.stroke();
          }
          note.textContent = "Plateau d'autorégulation cérébrale (60-150 mmHg) décalé à droite chez l'hypertendu chronique : abaisser la PA progressivement.";
        } else {
          const ves = 70, pp = ves / Co(), pam = dc * rv + pod, ps = pam + (2 * pp) / 3, pd = pam - pp / 3;
          const P = axes(x, 520, 300, 40, [0, 1.6], [0, 220], "Temps (s)", "Pression aortique (mmHg)");
          x.strokeStyle = "#c0392b"; x.lineWidth = 2.4; x.beginPath();
          for (let i = 0; i <= 320; i++) { const t = i / 200, u = (t % 0.8) / 0.8, e3 = Math.exp(-3), p = u < 0.35 ? pd + (ps - pd) * Math.sin(((Math.PI / 2) * u) / 0.35) : pd + ((ps - pd) * (Math.exp((-3 * (u - 0.35)) / 0.65) - e3)) / (1 - e3); const q = P(t, Math.max(0, Math.min(220, p))); i ? x.lineTo(q[0], q[1]) : x.moveTo(q[0], q[1]); }
          x.stroke();
          note.innerHTML = fmtFr(`Pression pulsée ≈ <strong>${Math.round(pp)} mmHg</strong> ; PA ≈ <strong>${Math.round(ps)}/${Math.round(pd)} mmHg</strong>.`);
        }
      }
      d();
    },

    starling_cap(C) {
      boutons(C, [["Normal", { Pa: 35, Pv: 15, Pc: 25, s: 0.9, L: 4 }], ["Insuffisance cardiaque", { Pv: 28 }], ["Hypoalbuminémie", { Pc: 15 }], ["Inflammation", { s: 0.5 }]], (o) => {
        for (const [k, g] of Object.entries(Gs)) if (o[k] !== undefined) g.set(o[k]); d();
      });
      const x = toile(C);
      const note = document.createElement("p");
      const Gs = {
        Pa: curseur(C, "Pc artériolaire (mmHg)", 20, 60, 1, 35, d),
        Pv: curseur(C, "Pc veinulaire (mmHg)", 5, 45, 1, 15, d),
        Pc: curseur(C, "Oncotique plasmatique (mmHg)", 8, 32, 1, 25, d),
        s: curseur(C, "Coefficient réflexion", 0.2, 1, 0.05, 0.9, d),
        L: curseur(C, "Capacité lymphatique", 0.5, 8, 0.5, 4, d),
      };
      C.appendChild(note);
      function d() {
        const g = (k) => Gs[k](), P = axes(x, 520, 300, 40, [0, 1], [-20, 40], "Capillaire (artériole -> veinule)", "Pression nette (mmHg)");
        const net = (u) => { const pc = g("Pa") + (g("Pv") - g("Pa")) * u; return pc + 2 - g("s") * (g("Pc") - 5); };
        let tot = 0;
        for (let i = 0; i <= 100; i++) { const u = i / 100, n = net(u), a = P(u, 0), q = P(u, Math.max(-20, Math.min(40, n))); x.strokeStyle = n > 0 ? "rgba(192,57,43,0.35)" : "rgba(31,95,168,0.35)"; x.beginPath(); x.moveTo(a[0], a[1]); x.lineTo(q[0], q[1]); x.stroke(); tot += n / 101; }
        x.strokeStyle = "#0f1c2e"; x.lineWidth = 2.4; x.beginPath();
        for (let i = 0; i <= 100; i++) { const q = P(i / 100, Math.max(-20, Math.min(40, net(i / 100)))); i ? x.lineTo(q[0], q[1]) : x.moveTo(q[0], q[1]); }
        x.stroke();
        note.innerHTML = fmtFr(`Pression nette moyenne <strong>${tot.toFixed(1)} mmHg</strong> (capacité lymphatique ${g("L")}). ` + (tot > g("L") ? "<strong>Filtration > drainage lymphatique : œdème.</strong>" : "Pas d'œdème."));
      }
      d();
    },

    do2(C) {
      boutons(C, [["Normal", { Hb: 140, S: 97, O: 12, DC: 5, V: 250 }], ["Anémie", { Hb: 70 }], ["La Chaux-de-Fonds 1000 m", { S: 95, O: 10 }], ["Effort", { DC: 15, V: 1500 }], ["Choc", { DC: 2.5, V: 300 }]], (o) => {
        for (const [k, g] of Object.entries(Gd)) if (o[k] !== undefined) g.set(o[k]); d();
      });
      const x = toile(C);
      const note = document.createElement("p");
      const Gd = {
        Hb: curseur(C, "Hémoglobine (g/l)", 50, 190, 1, 140, d),
        S: curseur(C, "SaO2 (%)", 60, 100, 1, 97, d),
        O: curseur(C, "PaO2 (kPa)", 4, 60, 0.5, 12, d),
        DC: curseur(C, "Débit cardiaque (l/min)", 1, 25, 0.5, 5, d),
        V: curseur(C, "VO2 (ml/min)", 100, 3000, 10, 250, d),
      };
      C.appendChild(note);
      function d() {
        const g = (k) => Gd[k](), ca = (1.34 * g("Hb")) / 10 * (g("S") / 100) + 0.0225 * g("O"), do2 = g("DC") * ca * 10, ex = g("V") / do2;
        const P = axes(x, 520, 300, 40, [0, 3], [0, Math.max(1200, do2 * 1.1)], "", "ml O2/min");
        const bar = (i, v, col, l) => { const a = P(i - 0.3, 0), c = P(i + 0.3, v); x.fillStyle = col; x.fillRect(a[0], c[1], c[0] - a[0], a[1] - c[1]); x.fillStyle = "#0f1c2e"; x.fillText(l, a[0], a[1] + 24); x.fillText(Math.round(v), a[0] + 10, c[1] - 5); };
        bar(0.9, do2, "#c0392b", "DO2 livré"); bar(2.1, g("V"), "#1f5fa8", "VO2 consommé");
        note.innerHTML = fmtFr(`CaO2 = <strong>${ca.toFixed(1)} ml/dl</strong> ; DO2 = <strong>${Math.round(do2)} ml/min</strong> ; extraction = <strong>${Math.round(ex * 100)} %</strong>.`);
      }
      d();
    },

    bernoulli(C) {
      const x = toile(C);
      const note = document.createElement("p");
      const V = curseur(C, "Vmax aortique (m/s)", 1, 6, 0.1, 4.2, d);
      const L = curseur(C, "Vitesse chambre de chasse (m/s)", 0.5, 1.6, 0.05, 1.0, d);
      const D = curseur(C, "Diamètre chambre de chasse (cm)", 1.6, 2.8, 0.05, 2.1, d);
      C.appendChild(note);
      function d() {
        const v = V(), P = axes(x, 520, 300, 40, [1, 6], [0, 150], "Vitesse (m/s)", "Gradient max (mmHg)");
        x.strokeStyle = "#c0392b"; x.lineWidth = 2.4; x.beginPath();
        for (let i = 0; i <= 100; i++) { const s = 1 + i / 20, q = P(s, Math.min(150, 4 * s * s)); i ? x.lineTo(q[0], q[1]) : x.moveTo(q[0], q[1]); }
        x.stroke();
        const q = P(v, Math.min(150, 4 * v * v)); x.fillStyle = "#0f1c2e"; x.beginPath(); x.arc(q[0], q[1], 5, 0, Math.PI * 2); x.fill();
        const sl = Math.PI * Math.pow(D() / 2, 2), sa = (sl * L()) / v, gm = 2.4 * v * v;
        note.innerHTML = fmtFr(`Gradient max = 4v2 = <strong>${Math.round(4 * v * v)} mmHg</strong> ; moyen ≈ <strong>${Math.round(gm)} mmHg</strong> ; surface aortique = <strong>${sa.toFixed(2)} cm2</strong>.` + (v >= 4 || sa < 1 ? " Critères de RA sévère atteints." : ""));
      }
      d();
    },

    ips(C) {
      const x = toile(C);
      const note = document.createElement("p");
      const Bd = curseur(C, "PAS humérale droite (mmHg)", 80, 220, 1, 135, d);
      const Bg = curseur(C, "PAS humérale gauche (mmHg)", 80, 220, 1, 130, d);
      const Cd = curseur(C, "PAS cheville droite (mmHg)", 20, 280, 1, 145, d);
      const Cg = curseur(C, "PAS cheville gauche (mmHg)", 20, 280, 1, 95, d);
      C.appendChild(note);
      function d() {
        const b = Math.max(Bd(), Bg()), r = [Cd() / b, Cg() / b];
        const P = axes(x, 520, 300, 40, [0, 1.6], [0, 3], "IPS", "");
        const zones = [[0, 0.4, "#7a1010", "sévère"], [0.4, 0.9, "#e0452b", "AOMI"], [0.9, 1.4, "#1d7a4f", "normal"], [1.4, 1.6, "#7a3fa0", "incompressible"]];
        for (const [a, c, col, l] of zones) { const p = P(a, 0.2), q = P(c, 2.8); x.fillStyle = col + "28"; x.fillRect(p[0], q[1], q[0] - p[0], p[1] - q[1]); x.fillStyle = col; x.fillText(l, p[0] + 4, q[1] + 14); }
        r.forEach((v, i) => { const q = P(Math.min(1.6, v), i ? 1 : 2); x.fillStyle = "#0f1c2e"; x.beginPath(); x.arc(q[0], q[1], 6, 0, Math.PI * 2); x.fill(); x.fillText((i ? "Gauche " : "Droite ") + fmtFr(v.toFixed(2)), q[0] + 9, q[1] + 4); });
        note.innerHTML = fmtFr(`IPS droite <strong>${r[0].toFixed(2)}</strong> ; gauche <strong>${r[1].toFixed(2)}</strong> (référence humérale ${b} mmHg).`);
      }
      d();
    },

    voies_centrales(C) {
      let mode = "normal";
      boutons(C, [["Normal", "normal"], ["Obstacle fixe", "fixe"], ["Extrathoracique variable", "extra"], ["Intrathoracique variable", "intra"]], (v) => { mode = v; d(); });
      const x = toile(C);
      const note = document.createElement("p");
      const E = curseur(C, "Épaisseur œdème (mm)", 0, 1.5, 0.1, 1, d);
      C.appendChild(note);
      function boucle(ex, ins) {
        const pts = [];
        for (let i = 0; i <= 100; i++) { const v = (5 * i) / 100, f = i < 12 ? (9 * i) / 12 : (9 * (5 - v)) / 4.4; pts.push([v, Math.min(f, ex)]); }
        for (let i = 100; i >= 0; i--) { const v = (5 * i) / 100; pts.push([v, Math.max(-5.4 * Math.sin((Math.PI * i) / 100), -ins)]); }
        return pts;
      }
      function d() {
        const P = axes(x, 520, 300, 40, [0, 6], [-6, 10], "Volume (l)", "Débit (l/s)");
        const lim = { normal: [99, 99], fixe: [3, 3], extra: [99, 2.2], intra: [3, 99] }[mode];
        for (const [pts, col, w] of [[boucle(99, 99), "#9aa3ad", 1.5], [boucle(lim[0], lim[1]), "#1f5fa8", 2.5]]) {
          x.strokeStyle = col; x.lineWidth = w; x.beginPath(); pts.forEach(([v, f], i) => { const q = P(v, f); i ? x.lineTo(q[0], q[1]) : x.moveTo(q[0], q[1]); }); x.stroke();
        }
        const e = E(), fE = Math.pow(2 / Math.max(0.1, 2 - e), 4), fA = Math.pow(6.5 / (6.5 - e), 4);
        note.textContent = fmtFr(`Poiseuille : œdème de ${e.toFixed(1)} mm multiplie la résistance par ${fE.toFixed(1)} chez le nourrisson (r = 2 mm) vs ${fA.toFixed(1)} chez l'adulte.`);
      }
      d();
    },

    compliance(C) {
      let sc = "normal";
      const SC = { normal: { VR: 1.5, CPT: 6, a: 12, Vr: 3.8, Ccw: 0.2 }, fibrose: { VR: 1.0, CPT: 4.0, a: 15, Vr: 3.8, Ccw: 0.2 }, emphyseme: { VR: 2.8, CPT: 7.5, a: 6, Vr: 3.8, Ccw: 0.2 }, obesite: { VR: 1.3, CPT: 5.6, a: 12, Vr: 2.8, Ccw: 0.1 }, pneumothorax: { VR: 1.5, CPT: 6, a: 12, Vr: 3.8, Ccw: 0.2, ptx: 1 } };
      boutons(C, [["Normal", "normal"], ["Fibrose", "fibrose"], ["Emphysème", "emphyseme"], ["Obésité", "obesite"], ["Pneumothorax", "pneumothorax"]], (v) => { sc = v; d(); });
      const x = toile(C);
      const note = document.createElement("p");
      C.appendChild(note);
      function d() {
        const s = SC[sc], PL = (V) => -s.a * Math.log(1 - (V - s.VR) / (s.CPT - s.VR)), PW = (V) => (V - s.Vr) / s.Ccw, PRS = (V) => PL(V) + PW(V);
        const P = axes(x, 520, 300, 40, [-20, 40], [0, 8], "Pression (cmH2O)", "Volume (l)");
        const trace = (f, c, w, v0, v1) => { x.strokeStyle = c; x.lineWidth = w; x.beginPath(); let k = 0; for (let V = v0; V <= v1; V += 0.02) { const p = f(V); if (p < -20 || p > 40) continue; const q = P(p, V); k++ ? x.lineTo(q[0], q[1]) : x.moveTo(q[0], q[1]); } x.stroke(); };
        trace(PL, "#1f5fa8", 2.5, s.VR + 0.001, s.CPT - 0.001); trace(PW, "#c98a2b", 2, 0.5, 7.9);
        if (!s.ptx) {
          trace(PRS, "#3a4556", 1.5, s.VR + 0.001, s.CPT - 0.001);
          let lo = s.VR + 0.001, hi = s.CPT - 0.001;
          for (let i = 0; i < 60; i++) { const m = (lo + hi) / 2; PRS(m) > 0 ? (hi = m) : (lo = m); }
          const crf = (lo + hi) / 2, q = P(0, crf);
          x.fillStyle = "#c42b2b"; x.beginPath(); x.arc(q[0], q[1], 5, 0, Math.PI * 2); x.fill();
          note.textContent = fmtFr(`CRF = ${crf.toFixed(1)} l (équilibre rétraction pulmonaire / expansion pariétale).`);
        } else {
          note.textContent = "Pneumothorax : le poumon se rétracte vers son volume minimal tandis que la paroi s'expand.";
        }
      }
      d();
    },

    vq(C) {
      const x = toile(C);
      const note = document.createElement("p");
      const S = curseur(C, "Fraction de shunt (%)", 0, 50, 1, 5, d);
      const D = curseur(C, "Espace mort VD/VT", 0.2, 0.8, 0.01, 0.3, d);
      const E = curseur(C, "Ventilation minute (l/min)", 3, 20, 0.5, 6, d);
      const F = curseur(C, "FiO2", 0.21, 1, 0.01, 0.21, d);
      C.appendChild(note);
      const sat = (p) => Math.pow(p, 2.7) / (Math.pow(p, 2.7) + Math.pow(26.8, 2.7));
      const cont = (p) => 1.34 * 15 * sat(p) + 0.003 * p;
      function pao2(fio2, s, paco) {
        const PA = fio2 * (760 - 47) - paco / 0.8, cc = cont(Math.max(PA, 1)), ca = cc - (5 * s) / (1 - s);
        let lo = 1, hi = 700;
        for (let i = 0; i < 60; i++) { const m = (lo + hi) / 2; cont(m) > ca ? (hi = m) : (lo = m); }
        return [(lo + hi) / 2, PA];
      }
      function d() {
        const s = S() / 100, va = E() * (1 - D()), paco = (0.863 * 200) / va;
        const P = axes(x, 520, 300, 40, [0.2, 1], [0, 80], "FiO2", "PaO2 (kPa)");
        for (const [sh, col, w] of [[0.05, "#9aa3ad", 1.5], [s, "#1f5fa8", 2.5]]) {
          x.strokeStyle = col; x.lineWidth = w; x.beginPath();
          for (let k = 0; k <= 80; k++) { const f = 0.21 + (0.79 * k) / 80, q = P(f, pao2(f, Math.min(sh, 0.99), paco)[0] * 0.1333); k ? x.lineTo(q[0], q[1]) : x.moveTo(q[0], q[1]); }
          x.stroke();
        }
        const [po, PA] = pao2(F(), Math.min(s, 0.99), paco), q = P(F(), po * 0.1333);
        x.fillStyle = "#c42b2b"; x.beginPath(); x.arc(q[0], q[1], 5, 0, Math.PI * 2); x.fill();
        note.textContent = fmtFr(`PaCO2 = ${(paco * 0.1333).toFixed(1)} kPa ; PaO2 = ${(po * 0.1333).toFixed(1)} kPa ; gradient A-a = ${((PA - po) * 0.1333).toFixed(1)} kPa.`);
      }
      d();
    },
  };

  function openCourbeModal(courbeId, title) {
    const modal = document.getElementById("courbe-modal");
    const body = document.getElementById("courbe-modal-body");
    const head = document.getElementById("courbe-modal-title");
    head.textContent = title || courbeId;
    body.innerHTML = "";
    const fn = COURBE_MODELES[courbeId];
    if (fn) fn(body);
    else body.textContent = "Courbe non disponible : " + courbeId;
    modal.classList.add("ouvert");
  }

  /* ---------- Accesseurs ---------- */
  const getSysteme = () => STATE.data.systemes.find((s) => s.id === STATE.systemeId) || STATE.data.systemes[0];
  const getOrgane = () => {
    const sys = getSysteme();
    return sys.organes.find((o) => o.id === STATE.organeId) || sys.organes[0];
  };

  /* ---------- Rendu des 5 espaces ---------- */
  function renderEspacesTabs() {
    const el = document.getElementById("espaces-tabs");
    el.innerHTML = STATE.data.espaces
      .map(
        (e) =>
          `<button type="button" class="espace-tab ${STATE.espace === e.id ? "actif" : ""}" data-espace="${esc(e.id)}" role="tab" aria-selected="${STATE.espace === e.id}">` +
          `<span class="esp-num">${e.numero}. ${e.icone}</span><span>${esc(e.nom)}</span></button>`
      )
      .join("");
    el.querySelectorAll(".espace-tab").forEach((btn) => {
      btn.onclick = () => {
        STATE.espace = btn.dataset.espace;
        STATE.mode = "theorie";
        syncModeUI();
        renderEspacesTabs();
        renderDetail();
      };
    });
  }

  function renderLentilles() {
    const row = document.getElementById("lentilles-row");
    row.innerHTML =
      `<span class="lentilles-label">12 lentilles cliniques :</span>` +
      `<button type="button" class="lentille-chip ${!STATE.lentilleId ? "actif" : ""}" data-lid="" style="--lc:#1f5fa8">Toutes</button>` +
      STATE.data.lentilles
        .map(
          (l) =>
            `<button type="button" class="lentille-chip ${STATE.lentilleId === l.id ? "actif" : ""}" data-lid="${esc(l.id)}" style="--lc:${esc(l.couleur)}" title="${esc(l.filtre)}">${esc(l.id)} · ${esc(l.nom.split(" ")[0])}</button>`
        )
        .join("");
    row.querySelectorAll(".lentille-chip").forEach((b) => {
      b.onclick = () => {
        STATE.lentilleId = b.dataset.lid || null;
        renderLentilles();
        renderLentilleBanner();
        renderDetail();
      };
    });
  }

  function renderLentilleBanner() {
    const ban = document.getElementById("lentille-banner");
    if (!STATE.lentilleId) {
      ban.classList.remove("actif");
      ban.innerHTML = "";
      return;
    }
    const L = STATE.data.lentilles.find((x) => x.id === STATE.lentilleId);
    if (!L) return;
    ban.classList.add("actif");
    ban.innerHTML =
      `<strong>Lentille active : ${esc(L.nom)} (${esc(L.id)})</strong> — Filtre : ${esc(L.filtre)}. ` +
      `<strong>Révèle :</strong> ${L.revele.map(esc).join(" · ")}.`;
  }

  function renderSystemes() {
    const list = document.getElementById("systemes-list");
    const q = norm(STATE.searchQuery);
    const filtered = STATE.data.systemes.filter((s) => {
      if (STATE.searchMode !== "organe" || !q) return true;
      return norm(s.nom).includes(q) || s.organes.some((o) => norm(o.nomComplet).includes(q));
    });
    document.getElementById("sys-count").textContent = String(filtered.length);
    list.innerHTML = filtered
      .map(
        (s) =>
          `<button type="button" class="bus-node ${s.id === STATE.systemeId ? "actif" : ""}" data-sid="${esc(s.id)}" style="--nc:${esc(s.couleur)}">` +
          `<span>${esc(trunc45(s.nom))}</span><span class="node-meta">${s.organes.length}</span></button>`
      )
      .join("");
    list.querySelectorAll(".bus-node").forEach((b) => {
      b.onclick = () => {
        STATE.systemeId = b.dataset.sid;
        const sys = getSysteme();
        STATE.organeId = sys.organes[0].id;
        STATE.openBranches.clear();
        renderSystemes();
        renderOrganes();
        renderDetail();
      };
    });
  }

  function renderOrganes() {
    const sys = getSysteme();
    const list = document.getElementById("organes-list");
    const q = norm(STATE.searchQuery);
    const orgs = sys.organes.filter((o) => {
      if (STATE.searchMode !== "organe" || !q) return true;
      return norm(o.nomComplet).includes(q) || norm(sys.nom).includes(q);
    });
    document.getElementById("organes-title").textContent = trunc45(sys.nom);
    document.getElementById("org-count").textContent = `${orgs.length}/${sys.organes.length}`;
    list.innerHTML = orgs
      .map((o) => {
        const badge = o.lienPartage ? `<span class="tag-lien">LIEN</span>` : o.redige ? `<span class="node-meta">complet</span>` : `<span class="node-meta">socle</span>`;
        return (
          `<button type="button" class="bus-node ${o.id === STATE.organeId ? "actif" : ""}" data-oid="${esc(o.id)}" style="--nc:${esc(sys.couleur)}">` +
          `<span>${esc(trunc45(o.nom))}</span>${badge}</button>`
        );
      })
      .join("");
    list.querySelectorAll(".bus-node").forEach((b) => {
      b.onclick = () => {
        STATE.organeId = b.dataset.oid;
        STATE.openBranches.clear();
        renderOrganes();
        renderDetail();
      };
    });
  }

  function renderBulleRubriques(bulle) {
    if (!bulle || typeof bulle !== "object") return "";
    const map = [
      ["def", "Définition"],
      ["pourquoi", "Pourquoi"],
      ["confusion", "Confusion possible"],
      ["repere", "Repère clinique"],
      ["consequence", "Conséquence clinique"],
      ["retenir", "À retenir"],
    ];
    const blocks = map
      .filter(([k]) => bulle[k])
      .map(([k, lab]) => `<div class="rubrique-item"><strong>${lab}</strong>${esc(bulle[k])}</div>`);
    return blocks.length ? `<div class="rubrique-grid">${blocks.join("")}</div>` : "";
  }

  function renderDetail() {
    const sys = getSysteme();
    const org = getOrgane();
    const box = document.getElementById("detail-content");
    const espObj = STATE.data.espaces.find((e) => e.id === STATE.espace);

    let html =
      `<div class="detail-header">` +
      `<div><h2>${esc(org.nomComplet)}</h2><div class="brand-sub">${esc(sys.nomComplet)} · Espace ${espObj.numero} : ${esc(espObj.nom)}</div></div>` +
      `<span class="panel-badge">${esc(org.id)}</span></div>`;

    if (org.lienPartage) {
      html +=
        `<div class="bulle-card" style="--nc:#1f5fa8">` +
        `<strong>Organe partagé (renvoi unique LIENS — zéro doublon) :</strong> ` +
        `<button type="button" class="action-pill" id="btn-jump-lien" data-sid="${esc(org.lienPartage.cibleSysteme)}" data-oid="${esc(org.lienPartage.cibleOrgane)}">${esc(org.lienPartage.label)}</button>` +
        renderBulleRubriques(org.bulle) +
        `</div>`;
    } else {
      html += `<div class="bulle-card" style="--nc:${esc(sys.couleur)}">${renderBulleRubriques(org.bulle)}</div>`;
    }

    if (STATE.espace === "anatomie") html += renderEspaceAnatomie(sys, org);
    else if (STATE.espace === "physiologie") html += renderEspacePhysiologie(sys, org);
    else if (STATE.espace === "semiologie") html += renderEspaceSemiologie(sys, org);
    else if (STATE.espace === "physiopathologie") html += renderEspacePhysiopathologie(sys, org);
    else if (STATE.espace === "pharmacologie") html += renderEspacePharmacologie(sys, org);

    box.innerHTML = html;

    // Bind jump lien partagé
    const jump = document.getElementById("btn-jump-lien");
    if (jump) {
      jump.onclick = () => {
        STATE.systemeId = jump.dataset.sid;
        STATE.organeId = jump.dataset.oid;
        STATE.openBranches.clear();
        renderSystemes();
        renderOrganes();
        renderDetail();
      };
    }

    // Bind branches progressives
    box.querySelectorAll(".branch-btn").forEach((btn) => {
      btn.onclick = () => {
        const bid = btn.dataset.bid;
        const parent = btn.closest(".tree-branch");
        if (STATE.openBranches.has(bid)) {
          STATE.openBranches.delete(bid);
          parent.classList.remove("ouvert");
        } else {
          STATE.openBranches.add(bid);
          parent.classList.add("ouvert");
        }
      };
    });

    // Bind boutons courbes modales
    box.querySelectorAll("[data-open-courbe]").forEach((btn) => {
      btn.onclick = () => openCourbeModal(btn.dataset.openCourbe, btn.dataset.courbeTitre);
    });

    // Si espace physiologie, monter la courbe inline active
    if (STATE.espace === "physiologie") {
      mountInlineCourbe();
    }
  }

  function renderBranchesTree(branches, sysColor, isSemio) {
    return branches
      .map((br) => {
        const opened = STATE.openBranches.has(br.id) ? "ouvert" : "";
        const itemsHtml = (br.items || [])
          .map((it) => {
            const atyp = it.presentation === "atypique";
            const cls = atyp ? "leaf-card atypique" : "leaf-card";
            const badge = atyp
              ? `<span class="panel-badge" style="color:#c42b2b;border-color:#c42b2b">ATYPIQUE (rouge)</span>`
              : it.type
              ? `<span class="panel-badge">${esc(it.type)}</span>`
              : "";
            const actions = [];
            if (it.fenetre && it.fenetre !== "3d" && COURBE_MODELES[it.fenetre]) {
              actions.push(`<button type="button" class="action-pill" data-open-courbe="${esc(it.fenetre)}" data-courbe-titre="${esc(it.texte)}">Ouvrir la courbe (${esc(it.fenetre)})</button>`);
            }
            if (it.son) {
              const url = STATE.data.meta.sonsBaseUrl + it.son;
              actions.push(`<audio controls preload="none" src="${esc(url)}" style="height:28px;vertical-align:middle"></audio>`);
            }
            return (
              `<div class="${cls}" style="--nc:${esc(it.couleur || sysColor)}">` +
              `<div style="display:flex;justify-content:space-between;gap:8px;align-items:center"><strong>${esc(it.texte)}</strong>${badge}</div>` +
              renderBulleRubriques(it.bulle) +
              (actions.length ? `<div class="leaf-actions">${actions.join("")}</div>` : "") +
              `</div>`
            );
          })
          .join("");
        return (
          `<div class="tree-branch ${opened}">` +
          `<button type="button" class="branch-btn" data-bid="${esc(br.id)}" style="--nc:${esc(br.couleur || sysColor)}">` +
          `<span>${esc(trunc45(br.texte))} ${br.type ? "(" + esc(br.type) + ")" : ""}</span>` +
          `<span class="node-meta">${(br.items || []).length} items</span></button>` +
          `<div class="branch-children">${renderBulleRubriques(br.bulle)}${itemsHtml}</div></div>`
        );
      })
      .join("");
  }

  function renderEspaceAnatomie(sys, org) {
    const branches = org.espaces.anatomie || [];
    const ancre = STATE.data.ancres3d[org.ancre3d] || STATE.data.ancres3d.coeur;
    let out = "";
    if (branches.length) {
      out += `<h3>Volets anatomiques (dévoilement progressif)</h3>` + renderBranchesTree(branches, sys.couleur, false);
    } else {
      out +=
        `<h3>Structure anatomique standard (6 volets)</h3>` +
        `<div class="bus-list">` +
        STATE.data.voletsAnatomie.map((v) => `<div class="bus-node" style="--nc:${esc(sys.couleur)}"><span>${esc(v)}</span><span class="node-meta">${esc(org.topo.join(" · ") || "Repère")}</span></div>`).join("") +
        `</div>`;
    }
    out +=
      `<div class="viewer-box">` +
      `<h3>Visualiseur 3D BodyParts3D — ${esc(ancre.label)}</h3>` +
      `<model-viewer src="${esc(STATE.data.meta.model3dUrl)}" alt="Modèle anatomique 3D BodyParts3D : ${esc(org.nom)}" camera-controls auto-rotate shadow-intensity="0.8" loading="lazy"></model-viewer>` +
      `<div class="rubrique-grid">` +
      `<div class="rubrique-item"><strong>Vues clés</strong>${ancre.vues.map(esc).join(" · ")}</div>` +
      `<div class="rubrique-item"><strong>Repères cliniques 3D</strong>${ancre.reperes.map(esc).join(" ")}</div>` +
      `<div class="rubrique-item"><strong>Radio-anatomie</strong>${esc(ancre.radio)}</div>` +
      `</div></div>`;
    return out;
  }

  function renderEspacePhysiologie(sys, org) {
    const branches = org.espaces.physiologie || [];
    let out = "";
    if (branches.length) {
      out += `<h3>Paramètres et lois physiologiques</h3>` + renderBranchesTree(branches, sys.couleur, false);
    } else {
      out +=
        `<h3>Architecture physiologique (5 volets du simple au complexe)</h3>` +
        `<div class="bus-list">` +
        STATE.data.voletsPhysiologie.map((v) => `<div class="bus-node" style="--nc:${esc(sys.couleur)}"><span>${esc(v)}</span><span class="node-meta">SI / kPa</span></div>`).join("") +
        `</div>`;
    }
    // Sélecteur des 18 courbes interactives sur canvas
    const courbesSys = STATE.data.courbes.filter((c) => c.systeme === sys.id);
    const ordered = courbesSys.length ? [...courbesSys, ...STATE.data.courbes.filter((c) => c.systeme !== sys.id)] : STATE.data.courbes;
    if (!ordered.some((c) => c.id === STATE.activeCourbe)) STATE.activeCourbe = ordered[0].id;
    out +=
      `<div class="viewer-box">` +
      `<h3>Atelier de courbes physiologiques calculées (&lt;canvas&gt; · unités suisses kPa / mmHg)</h3>` +
      `<div class="courbes-toolbar" id="courbes-toolbar">` +
      ordered
        .map(
          (c) =>
            `<button type="button" class="courbe-btn ${STATE.activeCourbe === c.id ? "actif" : ""}" data-cid="${esc(c.id)}" title="${esc(c.unites)}">${esc(trunc45(c.titre))}</button>`
        )
        .join("") +
      `</div><div id="inline-courbe-stage" class="canvas-stage"></div></div>`;
    return out;
  }

  function mountInlineCourbe() {
    const tb = document.getElementById("courbes-toolbar");
    const stage = document.getElementById("inline-courbe-stage");
    if (!tb || !stage) return;
    const draw = () => {
      stage.innerHTML = "";
      const fn = COURBE_MODELES[STATE.activeCourbe] || COURBE_MODELES.wiggers;
      fn(stage);
    };
    tb.querySelectorAll(".courbe-btn").forEach((b) => {
      b.onclick = () => {
        STATE.activeCourbe = b.dataset.cid;
        tb.querySelectorAll(".courbe-btn").forEach((x) => x.classList.toggle("actif", x.dataset.cid === STATE.activeCourbe));
        draw();
      };
    });
    draw();
  }

  function renderEspaceSemiologie(sys, org) {
    const branches = org.espaces.semiologie || [];
    let out = `<h3>Sémiologie clinique (IPPA · signes typiques et atypiques en rouge)</h3>`;
    if (branches.length) {
      out += renderBranchesTree(branches, sys.couleur, true);
    } else {
      const temps = ["Interrogatoire", "Inspection", "Palpation", "Percussion", "Auscultation", "Manœuvres spéciales"];
      out +=
        `<div class="bus-list">` +
        temps.map((t) => `<div class="bus-node" style="--nc:${esc(sys.couleur)}"><span>${esc(t)}</span><span class="node-meta">IPPA</span></div>`).join("") +
        `</div>`;
    }
    if (STATE.data.sons && STATE.data.sons.length) {
      out +=
        `<div class="viewer-box"><h3>Auscultation — Sons réels disponibles</h3>` +
        STATE.data.sons
          .map(
            (s) =>
              `<div class="leaf-card"><strong>${esc(s.nom)}</strong> (${esc(s.foyer)} · ${esc(s.temps)})<br>` +
              `<audio controls preload="none" src="${esc(STATE.data.meta.sonsBaseUrl + s.fichier)}" style="margin-top:6px"></audio></div>`
          )
          .join("") +
        `</div>`;
    }
    return out;
  }

  function renderEspacePhysiopathologie(sys, org) {
    const branches = org.espaces.physiopathologie || [];
    let out = `<h3>Physiopathologie — 4 paliers (Très fréquentes · Fréquentes · Urgences · Pièges)</h3>`;
    if (branches.length) {
      out += renderBranchesTree(branches, sys.couleur, false);
    } else {
      const paliers = [
        ["Très fréquentes", "#1d7a4f", "Diagnostics de médecine de premier recours à maîtriser en priorité"],
        ["Fréquentes", "#1f5fa8", "Diagnostics courants en ambulatoire et en médecine interne hospitalière"],
        ["Urgences", "#c42b2b", "Drapeaux rouges vitaux : bilan 1re intention et prise en charge immédiate"],
        ["Pièges (rares)", "#7a3fa0", "Diagnostics rares mais graves à ne pas manquer (caméléons cliniques)"],
      ];
      out +=
        `<div class="bus-list">` +
        paliers.map(([nom, col, desc]) => `<div class="bus-node" style="--nc:${col}"><span>${nom}</span><span class="node-meta">${esc(trunc45(desc))}</span></div>`).join("") +
        `</div>`;
    }
    return out;
  }

  function renderEspacePharmacologie(sys, org) {
    const classes = sys.pharmacologie || [];
    const base = STATE.data.meta.pharmacoBaseUrl;
    let out =
      `<h3>5. Pharmacologie suisse (AIPS Swissmedic · VIT-DIT-CAFé) — ${esc(sys.nom)}</h3>` +
      `<div class="bulle-card" style="--nc:#b5482b">Classes thérapeutiques, cibles moléculaires et molécules suisses agissant sur <strong>${esc(org.nom)}</strong> (${esc(sys.nom)}). Chaque carte ouvre directement la fiche complète dans <strong>Pharmaco-Réseau</strong> (<code>#ouvrir=</code>).</div>`;
    if (classes.length) {
      out += classes
        .map(
          (c) =>
            `<div class="leaf-card" style="--nc:#b5482b">` +
            `<div style="display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap">` +
            `<strong>${esc(c.classe)}</strong><span class="panel-badge">${esc(c.vitdit)}</span></div>` +
            `<div class="rubrique-grid">` +
            `<div class="rubrique-item"><strong>Cible moléculaire</strong>${esc(c.cible)}</div>` +
            `<div class="rubrique-item"><strong>Molécules AIPS (Suisse)</strong>${c.molecules.map(esc).join(" · ")}</div>` +
            `<div class="rubrique-item"><strong>Indications clés</strong>${esc(c.indications)}</div>` +
            `<div class="rubrique-item"><strong>Surveillance & sécurité</strong>${esc(c.surveillance)}</div>` +
            `</div>` +
            `<div class="leaf-actions"><a class="action-pill pharmaco" href="${esc(base + "#ouvrir=" + c.pharmacoId)}" target="_blank" rel="noopener">Ouvrir dans Pharmaco-Réseau (#ouvrir=${esc(c.pharmacoId)})</a></div>` +
            `</div>`
        )
        .join("");
    }
    if (STATE.data.vitDitCafe && STATE.data.vitDitCafe.length) {
      out +=
        `<div class="viewer-box"><h3>Grille VIT-DIT-CAFé (altérations tissulaires -> cibles pharmacologiques)</h3><div class="rubrique-grid">` +
        STATE.data.vitDitCafe
          .map((v) => `<div class="rubrique-item"><strong>${esc(v.lettre)} · ${esc(v.famille)}</strong>${esc(v.definition || "")}</div>`)
          .join("") +
        `</div></div>`;
    }
    return out;
  }

  /* ---------- Double recherche insensible aux accents ---------- */
  function runSearch() {
    const q = norm(STATE.searchQuery.trim());
    const resBox = document.getElementById("search-results");
    const countEl = document.getElementById("search-count");

    if (STATE.searchMode === "organe") {
      resBox.classList.remove("actif");
      resBox.innerHTML = "";
      let total = 0;
      for (const s of STATE.data.systemes) {
        for (const o of s.organes) {
          if (!q || norm(o.nomComplet).includes(q) || norm(s.nom).includes(q)) total++;
        }
      }
      countEl.textContent = `${total} organe(s)`;
      renderSystemes();
      renderOrganes();
      return;
    }

    // Mode Notion-Pathologie : recherche plein texte sur tous les 5 espaces + glossaire
    if (!q || q.length < 2) {
      resBox.classList.remove("actif");
      resBox.innerHTML = "";
      countEl.textContent = "Tapez >= 2 lettres";
      return;
    }

    const hits = [];
    for (const s of STATE.data.systemes) {
      for (const o of s.organes) {
        for (const [esp, branches] of Object.entries(o.espaces)) {
          for (const br of branches) {
            for (const it of br.items || []) {
              const hay = norm(it.texte + " " + JSON.stringify(it.bulle || {}));
              if (hay.includes(q)) {
                hits.push({ kind: esp, titre: it.texte, sub: `${s.nom} · ${o.nom} · ${br.texte}`, sid: s.id, oid: o.id, esp, bid: br.id });
              }
            }
          }
        }
      }
      for (const ph of s.pharmacologie || []) {
        const hay = norm(ph.classe + " " + ph.cible + " " + ph.molecules.join(" ") + " " + ph.indications);
        if (hay.includes(q)) {
          hits.push({ kind: "pharmacologie", titre: ph.classe, sub: `${s.nom} · ${ph.molecules[0]}`, sid: s.id, oid: s.organes[0].id, esp: "pharmacologie" });
        }
      }
    }
    for (const [term, def] of Object.entries(STATE.data.glossaire || {})) {
      if (norm(term + " " + def).includes(q)) {
        hits.push({ kind: "glossaire", titre: term, sub: def });
      }
    }

    countEl.textContent = `${hits.length} résultat(s)`;
    resBox.classList.add("actif");
    resBox.innerHTML =
      `<div style="display:flex;justify-content:space-between;align-items:center"><strong>Résultats Mode Notion-Pathologie (${hits.length})</strong>` +
      `<button type="button" class="modal-close" id="close-search-hits">Fermer</button></div>` +
      `<div class="search-hit-list">` +
      hits
        .slice(0, 24)
        .map(
          (h, i) =>
            `<button type="button" class="search-hit" data-hit="${i}"><strong>${esc(trunc45(h.titre))}</strong>` +
            `<div class="brand-sub">[${esc(h.kind)}] ${esc(trunc45(h.sub))}</div></button>`
        )
        .join("") +
      `</div>`;
    document.getElementById("close-search-hits").onclick = () => resBox.classList.remove("actif");
    resBox.querySelectorAll(".search-hit").forEach((b) => {
      b.onclick = () => {
        const h = hits[+b.dataset.hit];
        if (!h || !h.sid) return;
        STATE.mode = "theorie";
        STATE.systemeId = h.sid;
        STATE.organeId = h.oid;
        STATE.espace = h.esp;
        STATE.openBranches.clear();
        if (h.bid) STATE.openBranches.add(h.bid);
        syncModeUI();
        renderEspacesTabs();
        renderSystemes();
        renderOrganes();
        renderDetail();
        resBox.classList.remove("actif");
      };
    });
  }

  /* ---------- Mode Pratique (rappel actif + VialProg.score) ---------- */
  function renderPratique() {
    const shell = document.getElementById("pratique-shell");
    const pool = STATE.data.pratique.filter((q) => STATE.quizFilterSys === "all" || q.systemeId === STATE.quizFilterSys);
    const sysOptions =
      `<option value="all">Tous les systèmes (${STATE.data.pratique.length} questions)</option>` +
      STATE.data.systemes
        .map((s) => {
          const n = STATE.data.pratique.filter((q) => q.systemeId === s.id).length;
          return n ? `<option value="${esc(s.id)}" ${STATE.quizFilterSys === s.id ? "selected" : ""}>${esc(s.nom)} (${n})</option>` : "";
        })
        .join("");

    if (!pool.length) {
      shell.innerHTML = `<p>Aucune question pour ce filtre.</p>`;
      return;
    }
    const q = pool[STATE.quizIndex % pool.length];
    shell.innerHTML =
      `<div class="detail-header">` +
      `<div><h2>Mode Pratique — Rappel actif Pentade</h2><div class="brand-sub">Score session : ${STATE.quizScore} / ${STATE.quizAnswered} · Enregistré dans VialProg</div></div>` +
      `<select id="quiz-sys-select" style="padding:6px 10px;border:1px solid #8fb1cc;border-radius:2px;font-weight:700">${sysOptions}</select></div>` +
      `<div class="bulle-card" style="--nc:#7a3fa0"><span class="panel-badge">${esc(q.espace)} · ${esc(q.palier)}</span>` +
      `<h3 style="margin-top:8px">${esc(q.question)}</h3></div>` +
      `<div id="quiz-options">` +
      q.options.map((opt, idx) => `<button type="button" class="quiz-option" data-idx="${idx}">${String.fromCharCode(65 + idx)}. ${esc(opt)}</button>`).join("") +
      `</div><div id="quiz-feedback"></div>` +
      `<div style="margin-top:12px"><button type="button" class="action-pill" id="quiz-next">Question suivante →</button></div>`;

    STATE.quizLocked = false;
    document.getElementById("quiz-sys-select").onchange = (ev) => {
      STATE.quizFilterSys = ev.target.value;
      STATE.quizIndex = 0;
      renderPratique();
    };
    shell.querySelectorAll(".quiz-option").forEach((btn) => {
      btn.onclick = () => {
        if (STATE.quizLocked) return;
        STATE.quizLocked = true;
        const chosen = +btn.dataset.idx;
        const ok = chosen === q.correct;
        STATE.quizAnswered++;
        if (ok) STATE.quizScore++;
        shell.querySelectorAll(".quiz-option").forEach((b) => {
          b.disabled = true;
          const idx = +b.dataset.idx;
          if (idx === q.correct) b.classList.add("juste");
          else if (idx === chosen) b.classList.add("faux");
        });
        document.getElementById("quiz-feedback").innerHTML =
          `<div class="bulle-card" style="--nc:${ok ? "#1d7a4f" : "#c42b2b"}">` +
          `<strong>${ok ? "Exact !" : "À revoir."}</strong> ${esc(q.explication)}</div>`;
        if (window.VialProg && typeof window.VialProg.score === "function") {
          window.VialProg.score("pentade", q.id, "", ok);
        }
      };
    });
    document.getElementById("quiz-next").onclick = () => {
      STATE.quizIndex++;
      renderPratique();
    };
  }

  function syncModeUI() {
    const th = document.getElementById("theorie-shell");
    const pr = document.getElementById("pratique-shell");
    const bTh = document.getElementById("btn-mode-theorie");
    const bPr = document.getElementById("btn-mode-pratique");
    const isTh = STATE.mode === "theorie";
    th.style.display = isTh ? "" : "none";
    pr.classList.toggle("actif", !isTh);
    bTh.classList.toggle("actif", isTh);
    bPr.classList.toggle("actif", !isTh);
    bTh.setAttribute("aria-selected", String(isTh));
    bPr.setAttribute("aria-selected", String(!isTh));
    if (!isTh) renderPratique();
  }

  /* ---------- Initialisation & événements ---------- */
  function bindGlobalControls() {
    document.getElementById("btn-mode-theorie").onclick = () => { STATE.mode = "theorie"; syncModeUI(); };
    document.getElementById("btn-mode-pratique").onclick = () => { STATE.mode = "pratique"; syncModeUI(); };

    // Bouton ↺ : clic = repli sélectif, double-clic = repli global
    const btnRepli = document.getElementById("btn-repli");
    btnRepli.onclick = () => {
      STATE.openBranches.clear();
      renderDetail();
    };
    btnRepli.ondblclick = () => {
      STATE.openBranches.clear();
      STATE.lentilleId = null;
      STATE.searchQuery = "";
      document.getElementById("search-input").value = "";
      STATE.systemeId = STATE.data.systemes[0].id;
      STATE.organeId = STATE.data.systemes[0].organes[0].id;
      STATE.espace = "anatomie";
      STATE.mode = "theorie";
      syncModeUI();
      renderEspacesTabs();
      renderLentilles();
      renderLentilleBanner();
      renderSystemes();
      renderOrganes();
      renderDetail();
    };

    // ? Mode d'emploi
    const aideBtn = document.getElementById("aide-btn");
    const aideBox = document.getElementById("aide-box");
    aideBtn.onclick = () => {
      const open = aideBox.classList.toggle("ouvert");
      aideBtn.setAttribute("aria-expanded", String(open));
    };

    // Double recherche
    const bOrg = document.getElementById("search-mode-organe");
    const bNot = document.getElementById("search-mode-notion");
    const inp = document.getElementById("search-input");
    bOrg.onclick = () => {
      STATE.searchMode = "organe";
      bOrg.classList.add("actif");
      bNot.classList.remove("actif");
      inp.placeholder = "Rechercher un organe (ex. coeur, poumon, rein, thyroide)...";
      runSearch();
    };
    bNot.onclick = () => {
      STATE.searchMode = "notion";
      bNot.classList.add("actif");
      bOrg.classList.remove("actif");
      inp.placeholder = "Rechercher une pathologie, un signe, une courbe, une molécule AIPS...";
      runSearch();
    };
    inp.oninput = () => {
      STATE.searchQuery = inp.value;
      runSearch();
    };

    // Modale courbe
    const modal = document.getElementById("courbe-modal");
    document.getElementById("courbe-modal-close").onclick = () => modal.classList.remove("ouvert");
    modal.onclick = (ev) => { if (ev.target === modal) modal.classList.remove("ouvert"); };
    document.addEventListener("keydown", (ev) => { if (ev.key === "Escape") modal.classList.remove("ouvert"); });

    // Minuterie de lecture VialProg.lu("pentade", ...) toutes les 30 s si onglet visible
    setInterval(() => {
      if (document.visibilityState !== "visible" || !STATE.data) return;
      if (window.VialProg && typeof window.VialProg.lu === "function") {
        const org = getOrgane();
        window.VialProg.lu("pentade", `pentade:${STATE.espace}:${org.id}`, "", 30, `${org.nom} (${STATE.espace})`);
      }
    }, 30000);
  }

  async function init() {
    bindGlobalControls();
    try {
      const res = await fetch("pentade-data.json");
      if (!res.ok) throw new Error("HTTP " + res.status);
      STATE.data = await res.json();
      STATE.systemeId = STATE.data.systemes[0].id;
      STATE.organeId = STATE.data.systemes[0].organes[0].id;
      const m = STATE.data.meta;
      document.getElementById("pentade-stats").textContent =
        `${m.systemesCount} systèmes · ${m.organesCount} organes · ${m.courbesCount} courbes (kPa / mmHg) · ${m.lentillesCount} lentilles · ${m.pharmacoClassesCount} classes AIPS`;
      renderEspacesTabs();
      renderLentilles();
      renderLentilleBanner();
      renderSystemes();
      renderOrganes();
      renderDetail();
      syncModeUI();
    } catch (err) {
      document.getElementById("detail-content").textContent = "Erreur de chargement de pentade-data.json : " + err.message;
    }
  }

  document.readyState === "loading" ? document.addEventListener("DOMContentLoaded", init) : init();
})();
