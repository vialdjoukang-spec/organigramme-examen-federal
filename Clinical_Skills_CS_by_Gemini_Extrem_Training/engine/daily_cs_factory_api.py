#!/usr/bin/env python3
"""Usine Autonome 100 % API Gemini à Multi-Audits Agressifs (Clinical_Skills_CS_by_Gemini_Extrem_Training) :
- Rédacteur : gemini-4-hydrogen (thinking=high) via GEMINI_API_KEY
- Audit Agressif #1 (Clinique, Statistiques Suisses, Dérive Psy -> Somatique) : gemini-4-neon (thinking=high)
- Audit Agressif #2 (Grille IML, Étanchéité Porte, Sourçage Suisse ≥ 3) : gemini-4-neon (thinking=high)
- Contrôle 0-token Python déterministe + ajout atomique dans data/stations_master.json."""

from __future__ import annotations

import json
import os
import re
import sys
import time
import urllib.error
import urllib.parse
import urllib.request
from pathlib import Path

ROOT_DIR = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT_DIR / "data"
STATIONS_PATH = DATA_DIR / "stations_master.json"
AUDITS_PATH = DATA_DIR / "audits_multi_agressif.jsonl"

API_BASE = "https://generativelanguage.googleapis.com/v1beta"
WRITER = "gemini-4-hydrogen"
AUDITOR = "gemini-4-neon"

# Circuit Blanc #2 — Seed haut rendement statistique suisse
BATCH_TARGETS = [
    ("CS-13", 13, "Médecine interne / Pneumologie-Cardio", "SSP S2.2 / S2.5", "Embolie pulmonaire à présentation trompeuse (syncope / douleur pleurale isolée) + score Genève révisé & grossesse/allaitement"),
    ("CS-14", 14, "Urologie / Infectiologie", "SSP S5.2 / S5.1", "Pyélonéphrite obstructive fébrile vs colique néphrétique simple (urosepsis, qSOFA, CI AINS, dérivation urgente JJ/néphrostomie)"),
    ("CS-15", 15, "Neurochirurgie / Médecine de famille", "SSP S8.2", "Lombosciatique aiguë avec syndrome de la queue de cheval débutant (anesthésie en selle, RPM) — tri chirurgical urgent vs Smarter Medicine"),
    ("CS-16", 16, "Gynécologie-Obstétrique d'urgence", "SSP O1.5", "Pré-éclampsie sévère / HELLP à 33 SA (céphalées, barre épigastrique) — MgSO4, labétalol, transfert maternité III, communication d'urgence"),
    ("CS-17", 17, "Pédiatrie d'urgence", "SSP G4 / S6.2", "Nourrisson fébrile avec purpura non vitropressible (méningococcémie) — ceftriaxone immédiate, déclaration LEp 2 h, antibioprophylaxie entourage"),
    ("CS-18", 18, "Psychiatrie de liaison / Médecine interne", "SSP S9.8 / O6", "Sevrage alcoolique sévère évoluant vers Delirium Tremens (benzodiazépines CIWA-Ar, thiamine IV avant glucose, contention légale/PAFA)"),
]


def call_api(api_key: str, model: str, sys_p: str, usr_p: str, thinking: str = "high") -> dict:
    url = f"{API_BASE}/models/{urllib.parse.quote(model)}:generateContent?key={urllib.parse.quote(api_key)}"
    payload = {
        "systemInstruction": {"parts": [{"text": sys_p}]},
        "contents": [{"role": "user", "parts": [{"text": usr_p}]}],
        "generationConfig": {
            "temperature": 0.28,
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
            txt = "".join(p.get("text", "") for p in ((body.get("candidates") or [{}])[0].get("content") or {}).get("parts", []))
            txt = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt.strip())
            return json.loads(txt)
        except urllib.error.HTTPError as he:
            err = he.read().decode("utf-8", errors="replace")
            if he.code in (429, 500, 502, 503, 504) and attempt < 4:
                time.sleep(6 * (attempt + 1))
                continue
            raise RuntimeError(f"{model} HTTP {he.code}: {err[:400]}")
    raise RuntimeError(f"{model} echec")


def check_0token(st: dict, sid: str) -> list[str]:
    errs = []
    for k in ("id", "numero", "titre", "specialite", "ssp_code", "ssp_titre", "type_station",
              "duree_lecture_sec", "duree_station_sec", "consigne_candidat",
              "script_patient_standardise", "constantes_et_status_examinateur",
              "grille_evaluation_officielle", "synthese_et_perles_suisses"):
        if k not in st:
            errs.append(f"Cle manquante: {k}")
    if st.get("id") != sid:
        errs.append(f"id != {sid}")
    srcs = (st.get("synthese_et_perles_suisses") or {}).get("sources_suisses") or []
    if len(srcs) < 3:
        errs.append(f"Sourcage < 3 ({len(srcs)})")
    rf = (st.get("grille_evaluation_officielle") or {}).get("red_flags_eliminatoires") or []
    if len(rf) < 3:
        errs.append(f"Red flags < 3 ({len(rf)})")
    return errs


def main() -> int:
    api_key = os.environ.get("GEMINI_API_KEY", "").strip()
    if not api_key:
        print("ERREUR: GEMINI_API_KEY manquante", file=sys.stderr)
        return 1

    data = json.loads(STATIONS_PATH.read_text(encoding="utf-8"))
    existing = {s["id"] for s in data.get("stations", [])}
    template = json.dumps(data["stations"][0], ensure_ascii=False, indent=2)

    for sid, num, spec, ssp, brief in BATCH_TARGETS:
        if sid in existing:
            print(f"[SKIP] {sid}", flush=True)
            continue

        print(f"[1. WRITER {WRITER}] {sid} ({spec})...", flush=True)
        st = call_api(
            api_key, WRITER,
            "Tu es Professeur IML Suisse rédigeant des stations ECOS difficiles adaptées au Dr Vial (médecin étranger, 3 ans de psychiatrie CH).",
            f"""Produis une station ECOS JSON stricte complète :
- id="{sid}", numero={num}, specialite="{spec}", ssp_code="{ssp}"
- Sujet : {brief}
- Exigences : consigne porte 100 % étanche, piège de dérive chronomètre somatique intégré, ≥ 3 Red Flags éliminatoires, ≥ 3 sources suisses datées dans sources_suisses.
SCHÉMA EXACT :
{template}""",
        )

        print(f"[2. AUDIT AGRESSIF #1 {AUDITOR}] Clinique, Variantes & Stats CH sur {sid}...", flush=True)
        a1 = call_api(
            api_key, AUDITOR,
            "Tu es Auditeur Médical Adversarial Suisse #1 (gemini-4-neon). Traque impitoyablement toute erreur médicale, unité SI, posologie Compendium CH, piège statistique ou manque de réalisme du PS.",
            f"""Audite agressivement {sid}. Retourne JSON strict :
{{"verdict":"VERT"|"CORRIGE_VERT"|"ROUGE","failles":["..."],"station_corrigee":{{...}}}}
STATION:\n{json.dumps(st, ensure_ascii=False, indent=2)}""",
        )
        st1 = a1.get("station_corrigee") or st

        print(f"[3. AUDIT AGRESSIF #2 {AUDITOR}] IML Grille, Étanchéité & Sourçage Bloquant sur {sid}...", flush=True)
        a2 = call_api(
            api_key, AUDITOR,
            "Tu es Auditeur Psychométrique IML #2 (gemini-4-neon). Vérifie : 0 fuite dans consigne_candidat, chronométrage 2+13 min réaliste pour un médecin issu de psychiatrie, ≥ 3 sources suisses datées et exactes, ≥ 3 Red Flags.",
            f"""Deuxième audit agressif indépendant sur {sid}. Retourne JSON strict :
{{"verdict":"VERT"|"CORRIGE_VERT"|"ROUGE","failles":["..."],"station_corrigee":{{...}}}}
STATION:\n{json.dumps(st1, ensure_ascii=False, indent=2)}""",
        )
        st_final = a2.get("station_corrigee") or st1
        errs0 = check_0token(st_final, sid)
        v_final = a2.get("verdict", "ROUGE")

        log = {
            "id": sid, "verdict_a1": a1.get("verdict"), "failles_a1": a1.get("failles", []),
            "verdict_a2": v_final, "failles_a2": a2.get("failles", []), "errs_0token": errs0,
        }
        with open(AUDITS_PATH, "a", encoding="utf-8", newline="\n") as f:
            f.write(json.dumps(log, ensure_ascii=False) + "\n")

        if not errs0 and v_final in ("VERT", "CORRIGE_VERT"):
            data["stations"].append(st_final)
            data["meta"]["nb_stations"] = len(data["stations"])
            data["meta"]["version"] = "3.0.0-extrem"
            tmp = STATIONS_PATH.with_suffix(".tmp")
            tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8", newline="\n")
            tmp.replace(STATIONS_PATH)
            print(f"[OK {v_final}] {sid} publie (A1:{len(log['failles_a1'])} + A2:{len(log['failles_a2'])} failles corrigees) -> total={len(data['stations'])}", flush=True)
        else:
            print(f"[REJET] {sid}: verdict={v_final}, errs={errs0}", flush=True)

    print(f"[DONE] File API terminee : {len(data['stations'])} stations dans {STATIONS_PATH.name}", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
