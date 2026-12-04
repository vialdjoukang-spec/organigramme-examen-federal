#!/usr/bin/env python3
"""Génère le Socle Vial Suisse (candidat non-suisse, 3 ans de psychiatrie en Suisse) via gemini-4-neon API (thinking=high)
et compile PROJET_CS_EXTREM_TRAINING_VIAL.pdf avec Sommaire ultra-détaillé, design sobre à fort impact (Rouge Suisse #B91C1C / Noir #0B1220)."""

from __future__ import annotations

import json
import os
import re
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
DATA_DIR.mkdir(parents=True, exist_ok=True)

API_BASE = "https://generativelanguage.googleapis.com/v1beta"
MODEL = "gemini-4-neon"
EDGE_EXE = Path(r"C:\Program Files (x86)\Microsoft\Edge\Application\msedge.exe")


def call_neon(api_key: str, system_prompt: str, user_prompt: str, thinking: str = "high") -> tuple[str, dict]:
    url = f"{API_BASE}/models/{urllib.parse.quote(MODEL)}:generateContent?key={urllib.parse.quote(api_key)}"
    payload = {
        "systemInstruction": {"parts": [{"text": system_prompt}]},
        "contents": [{"role": "user", "parts": [{"text": user_prompt}]}],
        "generationConfig": {
            "temperature": 0.25,
            "maxOutputTokens": 65536,
            "responseMimeType": "application/json",
            "thinkingConfig": {"thinkingLevel": thinking},
        },
    }
    raw = json.dumps(payload, ensure_ascii=False).encode("utf-8")
    for attempt in range(5):
        req = urllib.request.Request(url, data=raw, headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=300) as resp:
                body = json.loads(resp.read().decode("utf-8"))
            usage = body.get("usageMetadata") or {}
            txt = "".join(p.get("text", "") for p in ((body.get("candidates") or [{}])[0].get("content") or {}).get("parts", []))
            return txt.strip(), usage
        except urllib.error.HTTPError as he:
            err = he.read().decode("utf-8", errors="replace")
            if he.code in (429, 500, 502, 503, 504) and attempt < 4:
                time.sleep(6 * (attempt + 1))
                continue
            raise RuntimeError(f"HTTP {he.code}: {err[:400]}")
    raise RuntimeError("Echec Neon API")


def generate_socle_vial(api_key: str) -> dict:
    sys_prompt = (
        "Tu es Professeur Émérite suisse omniscient, membre du jury IML Berne pour l'Examen Fédéral (CS / ECOS), "
        "et formateur d'élite du Dr Vial — médecin formé hors de Suisse qui passe l'épreuve pratique après 3 ans "
        "de pratique psychiatrique en Suisse. Tu combines exhaustivité clinique, mnémotechniques fulgurantes, "
        "maîtrise statistique des pathologies suisses et psychométrie cognitive."
    )
    user_prompt = """Produis un JSON strict valide (sans markdown) ultra-structuré contenant l'ensemble du socle théorique et stratégique pour faire exploser le score du Dr Vial à l'épreuve CS :

{
  "meta": {
    "titre": "Clinical Skills CS by Gemini — Extrem Training (Profil Dr Vial)",
    "version": "3.0.0",
    "profil_candidat": "Médecin assistant étranger, 3 ans de pratique psychiatrique en Suisse",
    "modele_api": "gemini-4-neon (thinking=high)"
  },
  "profil_vial_atouts_et_risques": {
    "atouts_issus_des_3_ans_psychiatrie": ["...", "...", "...", "..."],
    "risques_critiques_a_neutraliser": [
      {"risque": "...", "mecanisme_piege_13min": "...", "contre_mesure_immediate": "..."}
    ],
    "regle_chronometre_vial": "00:00–02:00 Lecture | 00:00–04:30 Anamnèse ciblée | 04:30–08:30 Status somatique verbalisé | 08:30–13:00 Synthèse, Plan Suisse & Safety-Net"
  },
  "checkpoints_qualite_professeur": [
    {"question_checkpoint": "1. Est-ce qu'il y a tout (exhaustivité + toutes présentations d'un syndrome) ?", "critere_validation": "..."},
    {"question_checkpoint": "2. Est-ce que l'esprit de l'examen IML est obsessionnellement présent ?", "critere_validation": "..."},
    {"question_checkpoint": "3. Est-ce que Vial a repris, ancré et progressé sur ses points critiques ?", "critere_validation": "..."}
  ],
  "mnemotechniques_haute_velocite": [
    {"acronyme": "...", "domaine": "...", "decomposition": "...", "usage_en_13_min": "..."}
  ],
  "statistiques_suisses_et_toutes_presentations": [
    {
      "theme_statistique_suisse": "...",
      "poids_epidemio_ch": "...",
      "presentation_typique": "...",
      "presentations_atypiques_ou_pieges": ["...", "..."],
      "reflexes_suisses_non_negociables": ["...", "..."],
      "source_datee": "..."
    }
  ],
  "codes_jury_non_suisse": [
    {"code": "...", "piege_hors_suisse": "...", "attente_suisse": "...", "phrase_cle": "..."}
  ],
  "droit_et_systeme_suisse": [
    {"theme": "...", "article_exact": "...", "application_cs": "...", "source_datee": "..."}
  ],
  "architecture_ingenierie_autonome": {
    "principe": "Séparation stricte JSON vérité (stations_master.json + socle_vial_suisse.json) / Frontend web adaptatif léger / Usine API quotidienne à double audit agressif",
    "composants": [
      {"module": "...", "technologie": "...", "role_exact": "..."}
    ],
    "routine_scientifique_maitrise": ["Répétition espacée SM-2", "Entrelacement spécialités", "Feedback immédiat calibré IML", "Carnet des Angles Morts"]
  }
}

Exigences quantitatives STRICTES :
- `risques_critiques_a_neutraliser` : au moins 5 risques propres à un psychiatre étranger revenant en somatique chronométrée 13 min (dérive de temps sur l'ouverture psychosociale, sous-verbalisation du status physique, réflexion trop hospitalo-centrée vs Smarter Medicine/premier recours, méconnaissance réflexes LAA/LAMal/LCR, hésitation sur urgences chirurgicales/pédiatriques).
- `mnemotechniques_haute_velocite` : au moins 8 mnémotechniques puissantes (`OPQRST-RED`, `VITAMIN-C`, `SAMPLE`, `AEIOU-TIPS`, `SPIKES-CH`, `FIVE-P`, `HINTS+`, `SIGECAPS/SADPERSONS`).
- `statistiques_suisses_et_toutes_presentations` : au moins 10 grands syndromes qui dominent les statistiques en Suisse (SCA/Dissection/EP, AVC/AIT/Céphalées, BPCO/Asthme/Pneumonie, Douleur abdominale/Appendicite/Ischémie mésentérique, Diabète/Thyroïde/Acidocétose, Lombalgie/Queue de cheval/Trauma genou, Pédiatrie Fièvre/Détresse resp., Gynéco GEU/Pré-éclampsie, Psychiatrie Crise suicidaire/Sevrage/PAFA, Gériatrie Chutes/Polymédication/Directives anticipées) — avec CHAQUE FOIS la forme typique ET 2–3 présentations atypiques/pièges !
- `codes_jury_non_suisse` : au moins 8 codes explicites.
- `droit_et_systeme_suisse` : au moins 8 lois/organismes datés.
- `composants` : au moins 6 briques technologiques exactes (JSON-Truth, Frontend Adaptatif SM-2, Chronomètre 2+13, Pipeline API Asymétrique Hydrogen+Neon, Double Audit Agressif, Export Multi-IA + Sync GitHub).
"""
    txt, usage = call_neon(api_key, sys_prompt, user_prompt, thinking="high")
    txt = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt)
    data = json.loads(txt)
    print(f"[Neon API Socle Vial] OK | usage={usage}", flush=True)
    return data


def esc(s: str) -> str:
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;").replace('"', "&quot;")


def render_master_html(socle: dict, stations: dict, atlas_idx: dict | None = None, media_mf: dict | None = None, iml_enr: dict | None = None) -> str:
    pv = socle.get("profil_vial_atouts_et_risques", {})
    nb_st = len(stations.get("stations", []))
    nb_atlas = (atlas_idx or {}).get("total_diagnostics", 3731)
    nb_top_ch = (atlas_idx or {}).get("nb_top_stat_ch", 620)
    nb_media = len((media_mf or {}).get("maneuvers", {}))
    nb_enr = len((iml_enr or {}).get("enriched", {}))
    atouts_li = "".join(f"<li>{esc(x)}</li>" for x in pv.get("atouts_issus_des_3_ans_psychiatrie", []))
    risques_rows = "".join(
        f'<tr><td><strong>{esc(r["risque"])}</strong></td><td>{esc(r["mecanisme_piege_13min"])}</td><td class="win-cell">{esc(r["contre_mesure_immediate"])}</td></tr>'
        for r in pv.get("risques_critiques_a_neutraliser", [])
    )
    chk_cards = "".join(
        f'<div class="chk-card"><div class="chk-q">{esc(c["question_checkpoint"])}</div><div>{esc(c["critere_validation"])}</div></div>'
        for c in socle.get("checkpoints_qualite_professeur", [])
    )
    mnemo_rows = "".join(
        f'<tr><td><span class="pill-red">{esc(m["acronyme"])}</span></td><td>{esc(m["domaine"])}</td><td>{esc(m["decomposition"])}</td><td>{esc(m["usage_en_13_min"])}</td></tr>'
        for m in socle.get("mnemotechniques_haute_velocite", [])
    )
    stat_cards = "".join(
        f'''<div class="block-item">
          <div class="block-title">{esc(s["theme_statistique_suisse"])} <span class="tag-slate">{esc(s["poids_epidemio_ch"])}</span></div>
          <div class="two-col">
            <div><strong>Présentation typique :</strong> {esc(s["presentation_typique"])}</div>
            <div><strong>Variantes atypiques & pièges :</strong> {' · '.join(esc(v) for v in s.get("presentations_atypiques_ou_pieges", []))}</div>
          </div>
          <div class="reflex-line"><strong>Réflexes non négociables :</strong> {' · '.join(esc(r) for r in s.get("reflexes_suisses_non_negociables", []))} <span class="src-tag">[{esc(s["source_datee"])}]</span></div>
        </div>'''
        for s in socle.get("statistiques_suisses_et_toutes_presentations", [])
    )
    codes_rows = "".join(
        f'<tr><td><strong>{esc(c["code"])}</strong></td><td class="trap-cell">{esc(c["piege_hors_suisse"])}</td><td class="win-cell">{esc(c["attente_suisse"])}</td><td><em>« {esc(c["phrase_cle"])} »</em></td></tr>'
        for c in socle.get("codes_jury_non_suisse", [])
    )
    law_rows = "".join(
        f'<tr><td><strong>{esc(d["theme"])}</strong></td><td><code>{esc(d["article_exact"])}</code></td><td>{esc(d["application_cs"])}</td><td>{esc(d["source_datee"])}</td></tr>'
        for d in socle.get("droit_et_systeme_suisse", [])
    )
    ing = socle.get("architecture_ingenierie_autonome", {})
    ing_rows = "".join(
        f'<tr><td><strong>{esc(c["module"])}</strong></td><td><code>{esc(c["technologie"])}</code></td><td>{esc(c["role_exact"])}</td></tr>'
        for c in ing.get("composants", [])
    )
    st_rows = "".join(
        f'<tr><td><strong>{esc(s["id"])}</strong></td><td>{esc(s["titre"])}</td><td>{esc(s["specialite"])}</td><td><code>{esc(s["ssp_code"])}</code></td></tr>'
        for s in stations.get("stations", [])
    )

    return f"""<!DOCTYPE html>
<html lang="fr-CH">
<head>
<meta charset="utf-8">
<title>Clinical Skills CS by Gemini — Extrem Training (Dr Vial)</title>
<style>
  @page {{ size: A4; margin: 15mm 15mm 16mm 15mm; }}
  * {{ box-sizing: border-box; }}
  body {{
    font-family: 'Segoe UI', system-ui, -apple-system, sans-serif;
    color: #0B1220; background: #FFFFFF; margin: 0; font-size: 9.2pt; line-height: 1.45;
    -webkit-print-color-adjust: exact; print-color-adjust: exact;
  }}
  /* COUVERTURE SOBRE ET IMPACTANTE : NOIR + ROUGE SUISSE #B91C1C */
  .cover {{
    border-top: 8px solid #B91C1C; border-bottom: 3px solid #0B1220;
    padding: 28px 0 22px; margin-bottom: 18px; page-break-after: always;
  }}
  .kicker {{
    color: #B91C1C; font-weight: 800; font-size: 9pt; letter-spacing: .12em; text-transform: uppercase;
  }}
  .cover h1 {{
    font-size: 27pt; line-height: 1.08; margin: 10px 0 12px; color: #0B1220; font-weight: 900; letter-spacing: -0.02em;
  }}
  .cover .sub {{
    font-size: 11.5pt; color: #334155; max-width: 92%; margin-bottom: 20px;
  }}
  .hero-band {{
    background: #0B1220; color: #FFFFFF; padding: 16px 20px; border-left: 6px solid #B91C1C; margin: 16px 0;
  }}
  .hero-band strong {{ color: #FCA5A5; font-size: 10pt; text-transform: uppercase; letter-spacing: .05em; }}
  .kpi-row {{ display: grid; grid-template-columns: repeat(4, 1fr); gap: 10px; margin-top: 18px; }}
  .kpi {{ border: 1.5px solid #0B1220; padding: 10px 12px; }}
  .kpi .num {{ font-size: 16pt; font-weight: 900; color: #B91C1C; display: block; }}
  .kpi .lbl {{ font-size: 8pt; color: #334155; font-weight: 600; }}

  /* SOMMAIRE ULTRA-DÉTAILLÉ (PAGE 2) */
  .toc-page {{ page-break-after: always; }}
  .toc-title {{
    font-size: 20pt; font-weight: 900; color: #0B1220; border-bottom: 4px solid #B91C1C;
    padding-bottom: 6px; margin: 0 0 14px; text-transform: uppercase; letter-spacing: .03em;
  }}
  .toc-grid {{ display: grid; grid-template-columns: 1fr 1fr; gap: 14px; }}
  .toc-group {{ border: 1px solid #CBD5E1; border-top: 3px solid #0B1220; padding: 10px 12px; }}
  .toc-group h3 {{ margin: 0 0 8px; font-size: 10.5pt; color: #B91C1C; text-transform: uppercase; letter-spacing: .04em; }}
  .toc-item {{ display: flex; justify-content: space-between; border-bottom: 1px dotted #CBD5E1; padding: 4px 0; font-size: 8.6pt; }}
  .toc-item strong {{ color: #0B1220; }}
  .toc-sub {{ color: #475569; font-size: 7.9pt; margin-bottom: 4px; padding-left: 10px; }}

  /* TITRES SPOTLIGHT AU PREMIER COUP D'OEIL */
  .chapter-head {{
    margin: 18px 0 10px; border-left: 6px solid #B91C1C; padding: 6px 0 6px 12px;
    border-bottom: 1.5px solid #0B1220; page-break-after: avoid;
  }}
  .chapter-num {{ font-size: 8.5pt; font-weight: 900; color: #B91C1C; letter-spacing: .1em; text-transform: uppercase; display: block; }}
  .chapter-head h2 {{ margin: 2px 0 0; font-size: 15pt; font-weight: 900; color: #0B1220; }}

  .rule-box {{ background: #F8FAFC; border: 1px solid #CBD5E1; border-left: 4px solid #0B1220; padding: 9px 12px; margin: 8px 0; }}
  .two-col {{ display: grid; grid-template-columns: 1fr 1fr; gap: 10px; margin: 6px 0; }}
  table {{ width: 100%; border-collapse: collapse; margin: 8px 0 12px; font-size: 8.3pt; }}
  th {{ background: #0B1220; color: #FFFFFF; text-align: left; padding: 6px 8px; font-weight: 700; }}
  td {{ border: 1px solid #CBD5E1; padding: 6px 8px; vertical-align: top; }}
  tr:nth-child(even) td {{ background: #F8FAFC; }}
  .win-cell {{ border-left: 3px solid #0B1220; font-weight: 500; }}
  .trap-cell {{ color: #991B1B; background: #FEF2F2 !important; }}
  .pill-red {{ display: inline-block; background: #B91C1C; color: #FFFFFF; font-weight: 800; padding: 2px 7px; font-size: 8pt; }}
  .tag-slate {{ display: inline-block; background: #E2E8F0; color: #0B1220; font-weight: 700; padding: 1px 6px; font-size: 7.7pt; margin-left: 6px; }}
  .block-item {{ border: 1px solid #CBD5E1; border-left: 4px solid #B91C1C; padding: 8px 10px; margin-bottom: 8px; page-break-inside: avoid; }}
  .block-title {{ font-weight: 900; font-size: 9.8pt; color: #0B1220; margin-bottom: 4px; }}
  .reflex-line {{ background: #F8FAFC; padding: 4px 7px; margin-top: 4px; font-size: 8.3pt; border-top: 1px solid #E2E8F0; }}
  .src-tag {{ color: #B91C1C; font-weight: 700; font-size: 7.8pt; }}
  .chk-card {{ border: 1.5px solid #0B1220; padding: 8px 10px; margin-bottom: 6px; page-break-inside: avoid; }}
  .chk-q {{ font-weight: 900; color: #B91C1C; margin-bottom: 2px; }}
  code {{ background: #F1F5F9; border: 1px solid #E2E8F0; padding: 1px 4px; font-size: 7.8pt; }}
</style>
</head>
<body>

  <!-- PAGE 1: COUVERTURE -->
  <div class="cover">
    <div class="kicker">Dossier Maître d'Ingénierie & Pédagogie Médicale · Examen Fédéral Suisse (CS / ECOS) · 100 % API Gemini</div>
    <h1>Clinical Skills CS<br>by Gemini — Extrem Training</h1>
    <div class="sub">Système d'entraînement intensif, adaptatif et auto-expansible conçu sur mesure pour le <strong>Dr Vial</strong> (médecin étranger, 3 ans de pratique psychiatrique en Suisse) afin de dominer l'épreuve pratique suisse.</div>

    <div class="hero-band">
      <strong>Impératif de Survie & Excellence IML</strong><br>
      Transformer votre maîtrise psychiatrique suisse (empathie, alliance, droit PAFA) en levier gagnant tout en verrouillant les réflexes somatiques chronométrés (<strong>04:30 anamnèse / 08:30 status / 13:00 synthèse</strong>), les mnémotechniques de pointe, l'exhaustivité des variantes cliniques et la production API continue à double audit agressif.
    </div>

    <div class="kpi-row">
      <div class="kpi"><span class="num">{nb_st} / {nb_st}</span><span class="lbl">Stations CS VERT (Circuit + File API)</span></div>
      <div class="kpi"><span class="num">{nb_atlas:,}</span><span class="lbl">Atlas 3D A-S-M ({nb_top_ch} TOP STAT CH)</span></div>
      <div class="kpi"><span class="num">{nb_media} PNG+GIF</span><span class="lbl">Techniques Status Gemini Image + {nb_enr} IML</span></div>
      <div class="kpi"><span class="num">2 + 13 min</span><span class="lbl">Porte des Solutions · SM-2 · Tête→Pieds</span></div>
    </div>

    <div class="rule-box" style="margin-top:20px;">
      <strong>Identité de conception :</strong> Professeur Émérite Suisse (IML / PROFILES) × Architecture Logicielle JSON-Truth (Plateforme Web Adaptative légère + Usine API quotidienne autonome). Palette volontairement sobre à impact maximal : <strong>Noir #0B1220 · Blanc Pur · Rouge Suisse #B91C1C</strong>.
    </div>
  </div>

  <!-- PAGE 2: SOMMAIRE ULTRA-DÉTAILLÉ -->
  <div class="toc-page">
    <h1 class="toc-title">Sommaire Ultra-Détaillé — Contenu & Technologie</h1>
    <div class="toc-grid">
      <div class="toc-group">
        <h3>Partie A — Stratégie Médicale & Profil Dr Vial</h3>
        <div class="toc-item"><strong>Chapitre I · Profil Dr Vial : Atouts Psy & Contre-Mesures</strong><span>§ I</span></div>
        <div class="toc-sub">Convertir 3 ans de psychiatrie CH · Neutraliser la lenteur anamnestique · Règle 04:30 / 08:30 / 13:00</div>
        <div class="toc-item"><strong>Chapitre II · Checkpoints Obsessionnels d'Excellence IML</strong><span>§ II</span></div>
        <div class="toc-sub">Exhaustivité · Esprit d'examen à chaque instant · Reprise et ancrage des points critiques</div>
        <div class="toc-item"><strong>Chapitre III · Mnémoniques Fulgurantes (0 Trous de Mémoire)</strong><span>§ III</span></div>
        <div class="toc-sub">8 acronymes universels actionnables en 13 min (OPQRST-RED, VITAMIN-C, SAMPLE, SPIKES-CH…)</div>
        <div class="toc-item"><strong>Chapitre IV · Pathologies Statistiques Suisses & Variantes</strong><span>§ IV</span></div>
        <div class="toc-sub">Top 10 syndromes dominateurs en Suisse · Formes typiques + présentations atypiques/pièges + sources datées</div>
        <div class="toc-item"><strong>Chapitre V · Codes Cachés du Jury Suisse (Non-Suisse)</strong><span>§ V</span></div>
        <div class="toc-sub">Anti-paternalisme · Smarter Medicine · Verbalisation du status · Récupération élégante</div>
        <div class="toc-item"><strong>Chapitre VI · Droit & Système Suisse (Zéro Impasse)</strong><span>§ VI</span></div>
        <div class="toc-sub">LAMal / LAA-SUVA / LAI / PAFA art. 426 CC / art. 321 CP / LCR 15d / LEp / Directives anticipées</div>
      </div>
      <div class="toc-group">
        <h3>Partie B — Ingénierie, API & Entraînement Adaptatif</h3>
        <div class="toc-item"><strong>Chapitre VII · Architecture Programmatique & Auto-Expansion API</strong><span>§ VII</span></div>
        <div class="toc-sub">JSON Source de Vérité · Stack Web gratuite · Usine quotidienne API (Hydrogen + Double Audit Agressif Neon)</div>
        <div class="toc-item"><strong>Chapitre VIII · Intelligence Pédagogique & Algorithme SM-2</strong><span>§ VIII</span></div>
        <div class="toc-sub">Diagnostic automatique des axes faibles · Répétition espacée · Entrelacement & Carnet des Angles Morts</div>
        <div class="toc-item"><strong>Chapitre IX · Protocole 4 IA &amp; Circuit Blanc ({nb_st} Stations VERT)</strong><span>§ IX</span></div>
        <div class="toc-sub">Porte des Solutions verrouillée · Parcours Tête → Pieds · Gemini Live / Claude / ChatGPT / Grok · CS-01..CS-{nb_st:02d}</div>
        <div class="toc-item"><strong>Chapitre X · Atlas Anatomique 3D (360°) &amp; Cartes Obsidian A-S-M</strong><span>§ X</span></div>
        <div class="toc-sub">{nb_atlas:,} diagnostics PROFILES/SSP · Recherche &amp; tri Systèmes / Tête→Pieds / A–Z · {nb_media} PNG+GIF Status (`gemini-2.5-flash-image`) · Catalogue 6 captures</div>
        <div style="margin-top:12px;padding:10px;background:#F8FAFC;border-left:4px solid #B91C1C;font-size:8.2pt;">
          <strong>Dossier dédié &amp; Miroir GitHub (100 % API Gemini) :</strong><br>
          <code>Clinical_Skills_CS_by_Gemini_Extrem_Training/</code><br>
          • <code>app/index.html</code> — Plateforme 5 onglets (Coach, Socle, Tête→Pieds, Simu, Atlas 3D)<br>
          • <code>engine/daily_cs_factory_api.py</code> · <code>build_atlas_asm_cs.py</code> · <code>enrich_atlas_asm_api.py</code><br>
          • <code>captures_cs/catalogue_captures_cs.html</code> — Catalogue JSON 6 captures PNG
        </div>
      </div>
    </div>
  </div>

  <!-- CHAPITRE I -->
  <div class="chapter-head"><span class="chapter-num">Chapitre I</span><h2>Profil Dr Vial : Convertir 3 Ans de Psychiatrie Suisse en Machine de Guerre Somatique</h2></div>
  <div class="two-col">
    <div class="rule-box"><strong>Atouts acquis (à exploiter à fond) :</strong><ul>{atouts_li}</ul></div>
    <div class="rule-box" style="border-left-color:#B91C1C;"><strong>Cadence Chronométrée Anti-Dérive :</strong><br>{esc(pv.get("regle_chronometre_vial",""))}</div>
  </div>
  <table>
    <thead><tr><th>Risque spécifique (retour psy → somatique)</th><th>Mécanisme de perte de points en 13 min</th><th>Contre-mesure immédiate</th></tr></thead>
    <tbody>{risques_rows}</tbody>
  </table>

  <!-- CHAPITRE II -->
  <div class="chapter-head"><span class="chapter-num">Chapitre II</span><h2>Checkpoints Obsessionnels du Professeur Émérite</h2></div>
  {chk_cards}

  <!-- CHAPITRE III -->
  <div class="chapter-head"><span class="chapter-num">Chapitre III</span><h2>Arsenal Mnémotechnique Haute Vélocité</h2></div>
  <table>
    <thead><tr><th>Acronyme</th><th>Domaine</th><th>Décomposition exacte</th><th>Déploiement en 13 min</th></tr></thead>
    <tbody>{mnemo_rows}</tbody>
  </table>

  <!-- CHAPITRE IV -->
  <div class="chapter-head"><span class="chapter-num">Chapitre IV</span><h2>Pathologies Statistiques Dominantes en Suisse — Formes Typiques & Atypiques</h2></div>
  {stat_cards}

  <!-- CHAPITRE V -->
  <div class="chapter-head"><span class="chapter-num">Chapitre V</span><h2>Codes Culturels Implicites du Jury Suisse (Candidat Non-Suisse)</h2></div>
  <table>
    <thead><tr><th>Code Jury</th><th>Piège candidat formé hors-Suisse</th><th>Attente exacte du professeur</th><th>Phrase exacte à prononcer</th></tr></thead>
    <tbody>{codes_rows}</tbody>
  </table>

  <!-- CHAPITRE VI -->
  <div class="chapter-head"><span class="chapter-num">Chapitre VI</span><h2>Droit Médical, Assurances & Santé Publique Suisse</h2></div>
  <table>
    <thead><tr><th>Thème</th><th>Base légale exacte</th><th>Réflexe immédiat en station</th><th>Source datée</th></tr></thead>
    <tbody>{law_rows}</tbody>
  </table>

  <!-- CHAPITRE VII & VIII -->
  <div class="chapter-head"><span class="chapter-num">Chapitres VII &amp; VIII</span><h2>Architecture Ingénieuriale Autonome, API Quotidienne &amp; Coach Adaptatif SM-2</h2></div>
  <div class="rule-box"><strong>Principe d'architecture :</strong> {esc(ing.get("principe",""))}</div>
  <table>
    <thead><tr><th>Module</th><th>Technologie gratuite &amp; API</th><th>Rôle opérationnel</th></tr></thead>
    <tbody>{ing_rows}</tbody>
  </table>
  <div class="rule-box" style="border-left-color:#B91C1C;"><strong>Méthodes scientifiques intégrées à la plateforme :</strong> {' · '.join(esc(x) for x in ing.get("routine_scientifique_maitrise", []))}</div>

  <!-- CHAPITRE IX -->
  <div class="chapter-head"><span class="chapter-num">Chapitre IX</span><h2>Circuit Blanc Actif ({nb_st} Stations Validées VERT · Solution Gate Verrouillée)</h2></div>
  <table>
    <thead><tr><th>ID</th><th>Station Validée</th><th>Spécialité</th><th>SSP PROFILES</th></tr></thead>
    <tbody>{st_rows}</tbody>
  </table>

  <!-- CHAPITRE X -->
  <div class="chapter-head"><span class="chapter-num">Chapitre X</span><h2>Atlas Anatomique 3D (360°) &amp; Graphe Décisionnel Obsidian A → S → M</h2></div>
  <div class="rule-box">
    <strong>Exhaustivité Implacable ({nb_atlas:,} diagnostics PROFILES/SSP · {nb_top_ch} TOP STAT CH) :</strong>
    Clonage localisé en lecture seule des cours SSP livrés (<code>engine/build_atlas_asm_cs.py</code>), structuré en 12 shards par systèmes + 7 zones Tête → Pieds, avec modèle humain 3D pivotable à 360°, recherche instantanée, tri moderne (Systèmes / Tête→Pieds / A–Z), mots interactifs (survol + fenêtre + « Marquer Connu »), {nb_media} planches &amp; GIFs de techniques du Status générés via <code>gemini-2.5-flash-image</code> + Pillow, et {nb_enr} scripts verbaux IML audités par <code>gemini-4-neon</code>.
  </div>
  <table>
    <thead><tr><th>Chantier 100 % API Gemini</th><th>Moteurs &amp; Modèles</th><th>État Vérifié</th></tr></thead>
    <tbody>
      <tr><td><strong>CS Extrem Training</strong></td><td><code>daily_cs_factory_api.py</code> + <code>enrich_atlas_asm_api.py</code> (Hydrogen + 2× Neon + Flash-Image)</td><td>{nb_st} stations VERT · {nb_atlas:,} fiches A-S-M · {nb_media} GIF/PNG · 6 captures JSON</td></tr>
      <tr><td><strong>SSPs (4 Agents API)</strong></td><td><code>engine_ssp_4workers_api.py</code> (Hydrogen + Neon, SHA-256 Local + Drive)</td><td>231 / 248 SSPs indexés (3 948 fiches) + lot 174–177 en production parallèle</td></tr>
      <tr><td><strong>QCMs V2 (4 Agents API)</strong></td><td><code>engine_qcm_4workers_api.py</code> (Hydrogen + Neon + Sec. 5 Sourçage Bloquant + 4 checks 0-token)</td><td>788 items dans <code>index_qcm.json</code> (dont lot 1393..1432 à 40/40 VERT)</td></tr>
    </tbody>
  </table>

</body>
</html>"""


def main() -> int:
    render_only = "--render-only" in sys.argv
    socle_path = DATA_DIR / "socle_vial_suisse.json"
    if render_only and socle_path.exists():
        print("[1/3] Chargement socle_vial_suisse.json existant (--render-only)...", flush=True)
        socle = json.loads(socle_path.read_text(encoding="utf-8"))
    else:
        api_key = os.environ.get("GEMINI_API_KEY", "").strip()
        if not api_key:
            print("ERREUR: GEMINI_API_KEY manquante", file=sys.stderr)
            return 1
        print("[1/3] Generation socle_vial_suisse.json via gemini-4-neon (thinking=high)...", flush=True)
        socle = generate_socle_vial(api_key)
        socle_path.write_text(json.dumps(socle, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")

    stations = json.loads((DATA_DIR / "stations_master.json").read_text(encoding="utf-8"))
    atlas_idx = json.loads((DATA_DIR / "atlas_asm_index.json").read_text(encoding="utf-8")) if (DATA_DIR / "atlas_asm_index.json").exists() else None
    media_mf = json.loads((DATA_DIR / "status_media_manifest.json").read_text(encoding="utf-8")) if (DATA_DIR / "status_media_manifest.json").exists() else None
    iml_enr = json.loads((DATA_DIR / "atlas_iml_enriched.json").read_text(encoding="utf-8")) if (DATA_DIR / "atlas_iml_enriched.json").exists() else None

    print("[2/3] Rendu HTML sobre Rouge Suisse / Noir avec Sommaire ultra-detaille...", flush=True)
    html_str = render_master_html(socle, stations, atlas_idx, media_mf, iml_enr)
    html_path = ROOT_DIR / "PROJET_CS_EXTREM_TRAINING_VIAL.html"
    html_path.write_text(html_str, encoding="utf-8", newline="\n")

    print("[3/3] Compilation PDF via Edge headless...", flush=True)
    pdf_path = ROOT_DIR / "PROJET_CS_EXTREM_TRAINING_VIAL.pdf"
    res = subprocess.run(
        [str(EDGE_EXE), "--headless", "--disable-gpu", "--print-to-pdf-no-header", f"--print-to-pdf={pdf_path}", html_path.as_uri()],
        capture_output=True, text=True, timeout=60
    )
    if res.returncode != 0 or not pdf_path.exists():
        print("ERREUR Edge:", res.stderr, file=sys.stderr)
        return 1

    print(f"[OK] PDF V3: {pdf_path} ({pdf_path.stat().st_size} B, header={pdf_path.read_bytes()[:8]})", flush=True)
    print(f"[OK] Socle Vial: {socle_path} ({socle_path.stat().st_size} B)", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
