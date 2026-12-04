#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
enrich_atlas_asm_api.py — Etage 2 (100% API GEMINI_API_KEY)
1. Genere les planches & GIFs animes (Pillow) de techniques du Status via Gemini Image API
   (`gemini-2.5-flash-image`) dans `data/status_media/` + `data/status_media_manifest.json`.
2. Enrichit les syndromes TOP STAT CH prioritaires avec des scripts verbaux IML calibrés
   (`gemini-4-hydrogen` + audit `gemini-4-neon`) dans `data/atlas_iml_enriched.json`.
"""

from __future__ import annotations

import base64
import concurrent.futures
import io
import json
import os
import re
import threading
import time
import urllib.request
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DATA_DIR = ROOT / "data"
MEDIA_DIR = DATA_DIR / "status_media"
MEDIA_DIR.mkdir(parents=True, exist_ok=True)
MANIFEST_PATH = DATA_DIR / "status_media_manifest.json"
ENRICHED_PATH = DATA_DIR / "atlas_iml_enriched.json"
LOG_FILE = DATA_DIR / "logs_enrich_atlas_api.log"

LOCK = threading.Lock()


def log(msg: str) -> None:
    line = f"[{time.strftime('%H:%M:%S')}] {msg}"
    with LOCK:
        print(line, flush=True)
        with LOG_FILE.open("a", encoding="utf-8") as f:
            f.write(line + "\n")


def api_key() -> str:
    k = os.environ.get("GEMINI_API_KEY", "").strip()
    if not k:
        raise RuntimeError("GEMINI_API_KEY manquant")
    return k


def generate_gemini_image(prompt: str) -> Image.Image:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash-image:generateContent?key={api_key()}"
    payload = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"responseModalities": ["IMAGE"]},
    }
    body = json.dumps(payload).encode("utf-8")
    last_err = None
    for attempt in range(1, 5):
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            for part in data["candidates"][0]["content"]["parts"]:
                inl = part.get("inlineData") or part.get("inline_data")
                if inl and inl.get("data"):
                    raw = base64.b64decode(inl["data"])
                    return Image.open(io.BytesIO(raw)).convert("RGB")
            raise RuntimeError("Aucune image inlineData retournee")
        except Exception as e:
            last_err = e
            time.sleep(min(20, 4 * attempt))
    raise RuntimeError(f"Echec Gemini Image: {last_err}")


def call_text_json(model: str, system: str, user: str, thinking: str = "medium") -> dict:
    url = f"https://generativelanguage.googleapis.com/v1beta/models/{model}:generateContent?key={api_key()}"
    payload = {
        "systemInstruction": {"parts": [{"text": system}]},
        "contents": [{"role": "user", "parts": [{"text": user}]}],
        "generationConfig": {
            "temperature": 0.25,
            "maxOutputTokens": 32768,
            "responseMimeType": "application/json",
            "thinkingConfig": {"thinkingLevel": thinking},
        },
    }
    body = json.dumps(payload).encode("utf-8")
    for attempt in range(1, 5):
        req = urllib.request.Request(url, data=body, headers={"Content-Type": "application/json"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=180) as resp:
                data = json.loads(resp.read().decode("utf-8"))
            parts = data["candidates"][0]["content"]["parts"]
            txt = "".join(p.get("text", "") for p in parts if not p.get("thought")).strip()
            if txt.startswith("```"):
                txt = re.sub(r"^```(?:json)?\s*|\s*```$", "", txt, flags=re.S).strip()
            return json.loads(txt)
        except Exception as e:
            time.sleep(min(20, 4 * attempt))
            if attempt == 4:
                raise e
    return {}


MANEUVER_IMAGE_SPECS = [
    ("neuro_hints", "HINTS Exam & Cranial Nerves Bedside Technique", "Clean Swiss medical textbook vector-style 2-panel clinical diagram on pure white background showing a physician performing the HINTS neurological bedside exam (Head Impulse test & Nystagmus eye tracking) with anatomical arrows in dark navy #0B1220 and crimson #B91C1C highlights, no gibberish text."),
    ("cardio_ausc", "4 Cardiac Auscultation Areas (Aortic, Pulmonary, Tricuspid, Mitral) & JVP", "Clean medical clinical diagram on pure white background showing human thorax anterior anatomical landmarks for the 4 cardiac auscultation areas (2nd RICS, 2nd LICS, 4th LICS, 5th LICS midclavicular) and jugular venous pressure assessment, crisp #0B1220 lines and #B91C1C markers."),
    ("pneumo_thorax", "Thoracic Inspection, Percussion & Pulmonary Auscultation Zones", "Clean clinical medical illustration on pure white background showing posterior and anterior thoracic auscultation and percussion sequence landmarks with symmetrical numbered comparison arrows, dark navy #0B1220 and #B91C1C accent dots."),
    ("abdo_murphy", "Abdominal 4-Quadrant Exam, Murphy & McBurney Signs", "Clean medical clinical diagram on pure white background illustrating systematic abdominal examination sequence (auscultation before palpation) with subcostal inspiratory Murphy point and McBurney RLQ point in #0B1220 and #B91C1C."),
    ("uro_nephro", "Costovertebral Angle Percussion (Giordano Sign) & Suprapubic Bladder Exam", "Clean medical clinical diagram on pure white background showing posterior view of physician fist percussion at the costovertebral angle (Giordano renal tenderness test) with clear kidney anatomical outline in #0B1220 and #B91C1C."),
    ("loco_lasegue", "Straight Leg Raise (Lasègue Sign) & Cauda Equina Screening", "Clean medical 2-step clinical diagram on pure white background illustrating the straight-leg raise (Lasègue sciatic nerve tension maneuver) at 30-70 degrees with sciatic nerve pathway highlighted in #B91C1C and navy #0B1220."),
    ("orl_ophtalmo", "Otoscopy Pinna Traction & Confrontation Visual Field / Pupillary Exam", "Clean medical 2-panel clinical illustration on pure white background: left panel adult ear otoscopy traction upward-backward, right panel pupillary light reflex and confrontation visual field check, navy #0B1220 and crimson #B91C1C."),
    ("gyneco_obs", "Fundal Height & Acute Pelvic / Ectopic Red-Flag Assessment", "Clean Swiss obstetrical clinical diagram on pure white background showing symphysis-fundal height tape measurement on pregnant abdomen and pelvic pain danger assessment landmarks in #0B1220 and #B91C1C."),
    ("psy_suicid", "Structured RUD Suicide Risk & Somatic Delirium Exclusion Flow", "Clean Swiss psychiatric clinical diagram on pure white background showing a structured 3-step clinical assessment flow (Somatic exclusion vitals/CAM -> Verbal Empathy -> Risk-Urgency-Danger RUD) with clean minimalist icons in #0B1220 and #B91C1C."),
    ("status_general_iml", "Systematic Head-to-Toe IML Swiss Clinical Exam Flow", "Clean minimalist Swiss medical diagram on pure white background showing an anatomical silhouette with Head-to-Toe numbered clinical exam stations (1 Head/Neuro -> 2 Neck -> 3 Thorax -> 4 Abdomen -> 5 Limbs) in dark navy #0B1220 and Swiss crimson #B91C1C."),
]


def build_maneuver_plate_and_gif(key: str, title: str, prompt: str) -> dict:
    png_path = MEDIA_DIR / f"{key}.png"
    gif_path = MEDIA_DIR / f"{key}.gif"
    if png_path.exists() and gif_path.exists():
        return {"key": key, "title": title, "png": f"../data/status_media/{key}.png", "gif": f"../data/status_media/{key}.gif"}

    log(f"[Gemini-Image] Generation {key} : {title}...")
    im1 = generate_gemini_image(prompt)
    im1.thumbnail((840, 560))
    im1.save(png_path, format="PNG", optimize=True)

    # Genere un GIF anime 2 frames (vue globale -> zoom focus clinique) ou 2eme etape legere
    w, h = im1.size
    crop_box = (int(w * 0.08), int(h * 0.08), int(w * 0.92), int(h * 0.92))
    im2 = im1.crop(crop_box).resize((w, h), Image.Resampling.LANCZOS)
    im1.save(gif_path, save_all=True, append_images=[im2], duration=1100, loop=0)
    log(f"[OK MEDIA] {key}.png + {key}.gif crees")
    return {"key": key, "title": title, "png": f"../data/status_media/{key}.png", "gif": f"../data/status_media/{key}.gif"}


def enrich_top_syndromes() -> None:
    idx_path = DATA_DIR / "atlas_asm_index.json"
    if not idx_path.exists():
        return
    idx_data = json.loads(idx_path.read_text(encoding="utf-8"))
    top_items = [it for it in idx_data.get("items", []) if it.get("top_stat_ch")][:24]
    existing = {}
    if ENRICHED_PATH.exists():
        existing = json.loads(ENRICHED_PATH.read_text(encoding="utf-8")).get("enriched", {})

    pending = [it for it in top_items if it["id"] not in existing]
    if not pending:
        log("[IML Enrich] Top 24 TOP STAT CH deja enrichis.")
        return

    sys_w = (
        "Tu es Examinateur IML Suisse. Pour UNE pathologie donnee, produis un script ultra-operationnel de 13 minutes "
        "calibre 1er jour d'assistanat suisse. Reponds en JSON strict : "
        '{"questions_cibles_exactes": [4 questions exactes a poser au patient], '
        '"gestes_status_et_verbalisation": [3 gestes precis avec phrase exacte dite au patient], '
        '"annonce_iml_verbatim": "Phrase d annonce diagnostique + bilan + filet securite exacte a dire au patient"}.'
    )
    sys_a = (
        "Tu es auditeur medical suisse (gemini-4-neon). Verifie exactitude clinique et niveau IML CH. "
        'Retourne {"ok": true, "corrige": null} ou {"ok": false, "corrige": <objet corrige>}.'
    )

    def _one(it: dict) -> tuple[str, dict]:
        res = call_text_json("gemini-4-hydrogen", sys_w, f"Pathologie : {it['titre']} ({it['ssp']} — {it['ssp_nom']}, urgence={it['urgence']}).", "medium")
        aud = call_text_json("gemini-4-neon", sys_a, f"Pathologie : {it['titre']}\nProposition : {json.dumps(res, ensure_ascii=False)}", "low")
        if isinstance(aud, dict) and not aud.get("ok", True) and isinstance(aud.get("corrige"), dict):
            res = aud["corrige"]
        return it["id"], res

    with concurrent.futures.ThreadPoolExecutor(max_workers=4) as ex:
        for uid, res in ex.map(_one, pending):
            existing[uid] = res
            ENRICHED_PATH.write_text(json.dumps({"enriched": existing}, ensure_ascii=False, indent=2), encoding="utf-8")
            log(f"[OK IML-SCRIPT] {uid} enrichi + audite Neon ({len(existing)}/{len(top_items)})")


def main() -> int:
    LOG_FILE.write_text("", encoding="utf-8")
    log("=== LANCEMENT ETAGE 2 : GEMINI IMAGE + IML ENRICHER (100% API) ===")
    manifest = {}
    if MANIFEST_PATH.exists():
        manifest = json.loads(MANIFEST_PATH.read_text(encoding="utf-8")).get("maneuvers", {})

    with concurrent.futures.ThreadPoolExecutor(max_workers=3) as ex:
        futs = [ex.submit(build_maneuver_plate_and_gif, k, t, p) for k, t, p in MANEUVER_IMAGE_SPECS]
        for f in concurrent.futures.as_completed(futs):
            entry = f.result()
            manifest[entry["key"]] = entry
            MANIFEST_PATH.write_text(json.dumps({"maneuvers": manifest}, ensure_ascii=False, indent=2), encoding="utf-8")

    enrich_top_syndromes()
    log("=== SUCCES TOTAL ETAGE 2 ===")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
