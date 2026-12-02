#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_atlas_asm_cs.py — Etage 1 (0-token LLM)
Clonage localise en LECTURE SEULE des blocs A (Anamnese), S (Status & Technique),
M (Management IML), Infobulles et Sources Suisses depuis tous les DX.*.json
de 01_Partie_Théorique_CK/01_Cours_SSP_Raisonnement/JSON_sources/SSPs_rédigé_json_copie/
Ne modifie JAMAIS les cours SSP sources.
Produit :
  - data/atlas_asm_index.json (catalogue leger recherche/tri pour la bande laterale)
  - data/atlas_shards/shard_<systeme>.json (donnees A-S-M detaillees sharded par systeme)
  - data/atlas_top_maneuvers.json (liste ciblee des manoeuvres Status TOP STAT CH a illustrer par Gemini Image)
"""

from __future__ import annotations

import hashlib
import json
import re
import unicodedata
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
WORKSPACE = ROOT.parent
SSP_COPIE_DIR = (
    WORKSPACE
    / "01_Partie_Théorique_CK"
    / "01_Cours_SSP_Raisonnement"
    / "JSON_sources"
    / "SSPs_rédigé_json_copie"
)
DATA_DIR = ROOT / "data"
SHARDS_DIR = DATA_DIR / "atlas_shards"
DATA_DIR.mkdir(parents=True, exist_ok=True)
SHARDS_DIR.mkdir(parents=True, exist_ok=True)

SYSTEM_LABELS = {
    "tete_neuro": "1. Tête · Neuro · Ophtalmo",
    "orl_stomato": "2. Tête · ORL · Stomato",
    "cardio_vasc": "3. Thorax · Cardiovasculaire",
    "pneumo": "4. Thorax · Pneumologie",
    "digestif": "5. Abdomen · Digestif · Hépatologie",
    "nephro_uro": "6. Abdomen/Pelvis · Néphro · Urologie",
    "endo_metab": "7. Systémique · Endocrinologie · Métabolisme",
    "gyneco_obs": "8. Pelvis · Gynécologie · Obstétrique",
    "loco_rhumato": "9. Membres/Rachis · Locomoteur · Ortho",
    "hemato_onco_imm": "10. Systémique · Hémato · Onco · Immuno",
    "dermato_infect": "11. Téguments & Infectiologie",
    "ped_psy_autre": "12. Pédiatrie · Psychiatrie · Droit/Éthique",
}

TOPO_ORDER = {
    "tete": (1, "1. Tête (Neuro · ORL · Ophtalmo · Psych)"),
    "cou": (2, "2. Cou & Voies Aériennes / Thyroïde"),
    "thorax": (3, "3. Thorax (Cardio · Pneumo)"),
    "abdomen": (4, "4. Abdomen & Flancs (Digestif · Néphro)"),
    "pelvis": (5, "5. Pelvis & Périnée (Gynéco-Obs · Uro)"),
    "membres": (6, "6. Rachis & Membres (Locomoteur · Vasculaire)"),
    "systemique": (7, "7. Systémique · Peau · Pédiatrie · Transversal"),
}

TOP_STAT_CH_KEYWORDS = (
    "syndrome coronarien", "infarctus", "embolie pulmonaire", "avc", "ait", "accident vasculaire",
    "pneumothorax", "dissection aortique", "bpco", "asthme", "pneumonie", "insuffisance cardiaque",
    "appendicite", "cholecystite", "pancreatite", "occlusion", "peritonite", "diverticulite",
    "pyelonephrite", "colique nephretique", "sepsis", "meningite", "ketoacidose", "acido-cetose",
    "hypoglycemie", "diabete", "hypertension", "fibrillation auriculaire", "pre-eclampsie",
    "grossesse extra-uterine", "torsion testiculaire", "arterite a cellules geantes", "horton",
    "suicid", "depression", "delirium", "confusion", "anaphylaxie", "polytrauma", "epiglottite",
    "croup", "bronchiolite", "kawasaki", "embolie", "thrombose veineuse", "glaucome",
    "decollement de retine", "lombosciatique", "queue de cheval", "fracture du col",
)

MANEUVER_RULES = [
    ("neuro_hints", r"avc|ait|vertige|vestibul|cervelet|nerf cranien|paresie|deficit|mening", "Examen neurologique focal, NIHSS & test HINTS / nerfs crâniens", "« Je vais tester votre vision, l'oculomotricité, votre symétrie faciale, la force aux 4 membres et l'équilibre pour écarter un AVC ou un syndrome vestibulaire central. »"),
    ("cardio_ausc", r"coronar|infarctus|insuffisance cardiaque|valvul|fibrillation|dissection|syncope|thorac", "Auscultation des 4 foyers cardiaques, recherche de turgescence jugulaire, reflux hépato-jugulaire & pouls périphériques", "« Je vais écouter les 4 foyers du cœur, vérifier vos veines du cou et palper vos pouls aux deux bras et aux chevilles. »"),
    ("pneumo_thorax", r"pneumo|bpco|asthme|embolie|pneumothorax|dyspnee|pleur|toux|hemoptysie", "Inspection/ampliation thoracique, percussion comparée, palpation des vibrations vocales & auscultation pulmonaire bilatérale + SpO2/FR", "« Respirez profondément par la bouche ; je vais comparer la ventilation, la percussion et les bruits respiratoires de vos deux poumons. »"),
    ("abdo_murphy", r"abdom|appendic|cholecyst|pancreat|periton|diverticul|icter|ascite|occlusion|ulcere", "Inspection, auscultation des bruits hydro-aériques (avant palpation !), palpation douce puis recherche de défense/détente/signe de Murphy/McBurney", "« Je commence par écouter votre ventre avant de palper doucement ; dites-moi immédiatement où cela déclenche une douleur. »"),
    ("uro_nephro", r"pyelo|nephr|uro|renal|hematur|testicul|prostat|dysur|proteinur", "Percussion lombaire (signe de Giordano / loges rénales), palpation hypogastrique (globe vésical) et examen uro-génital ciblé si indiqué", "« Je vais percuter doucement le bas du dos de chaque côté et palper le bas-ventre pour vérifier vos reins et votre vessie. »"),
    ("loco_lasegue", r"rachis|lomb|sciat|hanche|genou|epaule|fracture|entorse|arthrit|monoarthrit", "Inspection, palpation osseuse/articulaire, amplitudes actives/passives comparatives & manœuvre de Lasègue / examen périnéal si queue de cheval", "« Je vais examiner votre colonne et tester vos réflexes ainsi que l'élévation de la jambe tendue ; prévenez-moi si une irradiation apparaît. »"),
    ("orl_ophtalmo", r"otit|angin|pharyng|sinus|stridor|oeil|glaucome|retine|baisse d'acuit", "Otoscopie bilatérale, examen oropharyngé, palpation ganglionnaire cervicale / examen pupillaire, acuité visuelle & champ visuel par confrontation", "« Je vais examiner vos tympans / votre gorge et vos pupilles à la lumière ; indiquez-moi toute asymétrie visuelle ou douleur. »"),
    ("gyneco_obs", r"grossesse|geu|eclamps|metrorrag|pelv|accouchement|placenta|post-partum", "Constantes maternelles, palpation abdominale douce (hauteur utérine / défense), examen spéculum/bimanuel respectueux avec chaperon selon contexte", "« Avec votre accord, je vais évaluer votre ventre et procéder à un examen gynécologique ciblé en présence d'un(e) collègue si vous le souhaitez. »"),
    ("psy_suicid", r"suicid|depress|psych|delir|mania|anxiet|sevrage|hallucin|bipolar|schizo", "Évaluation structurée de l'humeur, cognition (MMSE/CAM), risque suicidaire explicite (RUD : Risque-Urgence-Danger) et élimination d'une cause somatique", "« Pour assurer votre sécurité, je vais vous poser quelques questions directes sur votre moral, vos pensées et d'éventuelles idées noires. »"),
]


def norm(txt: str) -> str:
    s = unicodedata.normalize("NFD", (txt or "").lower())
    s = "".join(c for c in s if unicodedata.category(c) != "Mn")
    return re.sub(r"\s+", " ", s).strip()


def infer_system_and_topo(titre: str, ssp_nom: str, ssp_code: str, full_txt: str) -> tuple[str, str]:
    t = norm(f"{titre} {ssp_nom} {ssp_code}")
    t_ext = norm(f"{titre} {ssp_nom}")
    if re.search(r"grossesse|accouchement|post-partum|pelvi|metrorrag|uter|ovair|vaginal|seins|mastit|eclamps|placenta", t) or ssp_code.startswith("O1."):
        return "gyneco_obs", "pelvis"
    if re.search(r"pediatr|nourrisson|nouveau-ne|enfant|prematur|bronchiolit|croup|kawasaki|vaccination", t) or ssp_code.startswith("O2."):
        return "ped_psy_autre", "systemique"
    if re.search(r"suicid|depress|psych|anxiet|schizo|bipolar|delirium|demence|cognit|addict|alcool|sommeil|violence|deuil|certificat|ethique", t) or ssp_code.startswith(("O5.", "O6.", "O7.")):
        if re.search(r"cephalee|avc|ait|convuls|epileps|demence|delirium|coma|vertige", t_ext):
            return "tete_neuro", "tete"
        return "ped_psy_autre", "tete" if "psy" in t else "systemique"
    if re.search(r"coronar|infarctus|myocard|angine de poitrine|arythm|fibrillation|valvul|endocard|pericard|aorte|dissection|hta|hypertension|thrombose|embolie pulmonaire|syncope|varice|arteriopath", t_ext):
        return ("cardio_vasc", "membres" if re.search(r"thrombose veineuse|arteriopath|varice|jambe", t_ext) else "thorax")
    if re.search(r"pneum|bpco|asthme|bronch|pleur|pneumothorax|dyspnee|toux|hemoptysie|apnee|tuberculose", t_ext):
        return "pneumo", "thorax"
    if re.search(r"oeil|ocul|retine|glaucome|conjunctiv|uv[eé]ite|avc|ait|mening|encephal|cephalee|migraine|epileps|parkinson|sclerose en plaques|myasthen|neuropath|guillain|nerf cranien", t_ext):
        return "tete_neuro", "tete"
    if re.search(r"otit|angin|pharyng|laryng|sinus|rhinit|epistaxis|vertige|acouphene|surdite|dent|bouche|parotide|amygdal", t_ext):
        return "orl_stomato", "tete"
    if re.search(r"abdom|estomac|ulcer|gastr|oesophag|reflux|foie|cirrhos|hepat|biliair|cholecyst|pancrea|colon|diverticul|appendic|diarrh|constipat|melena|hematemes|ascite|ileus|occlusion", t_ext):
        return "digestif", "abdomen"
    if re.search(r"rein|renal|nephr|glomerul|pyelo|cystit|urinaire|proteinur|hematur|prostat|testicul|scrot|incontinence|lithiase", t_ext):
        return "nephro_uro", "pelvis" if re.search(r"cystit|prostat|testicul|scrot|vessie", t_ext) else "abdomen"
    if re.search(r"diabet|thyroid|surrenal|cushing|addison|hypophys|hypercalc|hyponatr|hyperkal|dyslipid|goutte|osteopor|obesite", t_ext):
        return "endo_metab", "cou" if "thyroid" in t_ext else "systemique"
    if re.search(r"anem|polyglobul|thrombopen|thrombocyt|leucem|lymphom|myelom|coagul|hemophil|splen|adenopath|cancer|carcinome|immunodep", t_ext):
        return "hemato_onco_imm", "systemique"
    if re.search(r"arthrit|arthros|rachis|lomb|cervic|sciat|fracture|entorse|luxation|tendin|muscle|fibromyalg|lupus|vascularite|sclero", t_ext):
        return "loco_rhumato", "membres"
    if re.search(r"cutane|peau|rash|exanthem|eczema|psoriasis|melanome|urticaire|zona|sepsis|fievre|vih|paludisme|infection", t_ext):
        return "dermato_infect", "systemique"
    # Fallback via code / texte complet
    if re.search(r"thorax|poumon|coeur", norm(full_txt[:800])):
        return "cardio_vasc", "thorax"
    return "endo_metab", "systemique"


def detect_maneuver(titre: str, status_txt: str) -> tuple[str, str, str]:
    blob = norm(f"{titre} {status_txt}")
    for key, pat, label, phrase in MANEUVER_RULES:
        if re.search(pat, blob):
            return key, label, phrase
    return (
        "status_general_iml",
        "Signes vitaux complets + examen clinique structuré Tête → Pieds ciblé sur l'appareil symptomatique",
        "« Je vais d'abord prendre vos constantes vitales puis réaliser un examen clinique ciblé étape par étape en vous expliquant chaque geste. »",
    )


def extract_section_text(sections: list[dict], pattern: str, fallback_idx: list[int]) -> list[str]:
    out = []
    rx = re.compile(pattern, re.I)
    for sec in sections:
        if not isinstance(sec, dict):
            continue
        title = norm(sec.get("titre", ""))
        if rx.search(title):
            for p in sec.get("paragraphes") or []:
                if isinstance(p, str) and p.strip():
                    out.append(p.strip())
            for pc in sec.get("points_cles") or []:
                if isinstance(pc, str) and pc.strip():
                    out.append(f"Point clé : {pc.strip()}")
    if not out:
        for i in fallback_idx:
            if 0 <= i < len(sections) and isinstance(sections[i], dict):
                for p in sections[i].get("paragraphes") or []:
                    if isinstance(p, str) and p.strip():
                        out.append(p.strip())
    return out


def first_sentences(texts: list[str], max_chars: int = 520) -> str:
    joined = " ".join(texts).strip()
    if len(joined) <= max_chars:
        return joined
    cut = joined[:max_chars]
    last_dot = max(cut.rfind("."), cut.rfind("!"))
    if last_dot > 180:
        return cut[: last_dot + 1]
    return cut.rstrip() + "…"


def build() -> int:
    if not SSP_COPIE_DIR.exists():
        raise FileNotFoundError(f"Introuvable: {SSP_COPIE_DIR}")

    records = []
    shards: dict[str, list[dict]] = {k: [] for k in SYSTEM_LABELS}
    maneuver_counts: dict[str, dict] = {}

    ssp_dirs = sorted([d for d in SSP_COPIE_DIR.iterdir() if d.is_dir()])
    for sdir in ssp_dirs:
        m = re.match(r"^(\d{3})_([^_]+)_(.+)$", sdir.name)
        ssp_num = int(m.group(1)) if m else 0
        ssp_code = m.group(2) if m else ""
        ssp_nom = m.group(3) if m else sdir.name

        dx_files = sorted(
            sdir.glob("DX.*.json"),
            key=lambda p: int(m2.group(1)) if (m2 := re.match(r"DX\.(\d+)\.json$", p.name)) else 999,
        )
        for dxf in dx_files:
            try:
                data = json.loads(dxf.read_text(encoding="utf-8"))
            except Exception:
                continue
            meta = data.get("meta") or {}
            sections = data.get("sections") or []
            notions = data.get("notions_couvertes") or []

            titre = (meta.get("titre") or dxf.stem).strip()
            cim = (meta.get("cim") or "").strip()
            urgence = (meta.get("urgence") or "variable").strip()

            full_blob = " ".join(str(x) for x in notions) + " " + " ".join(str(s.get("titre", "")) for s in sections if isinstance(s, dict))
            systeme, topo = infer_system_and_topo(titre, ssp_nom, ssp_code, full_blob)
            is_top_stat = any(kw in norm(f"{titre} {ssp_nom}") for kw in TOP_STAT_CH_KEYWORDS)

            # A : Anamnese + Red Flags
            anam_list = extract_section_text(sections, r"anamnes|interrogatoire|facteurs|declench|symptomes", [2, 3, 4])
            rf_list = extract_section_text(sections, r"drapeau|gravite|urgence|alarme|red flag|signes de choc", [4, 6])
            a_questions = first_sentences(anam_list, 560) or (notions[0] if notions else "Explorer début, durée, facteurs déclenchants, antécédents et traitements.")
            a_redflags = first_sentences(rf_list, 340) or "Instabilité hémodynamique, hypoxémie, fièvre élevée, déficit neurologique aigu ou douleur réfractaire."

            # S : Status + Technique + Verbalisation IML
            stat_list = extract_section_text(sections, r"examen physique|status|semiologie|inspection|palpation|auscultation", [4, 5])
            s_cible = first_sentences(stat_list, 560) or "Constantes vitales complètes puis examen clinique systématique ciblé selon l'organe."
            m_key, m_label, m_phrase = detect_maneuver(titre, s_cible)
            maneuver_counts.setdefault(m_key, {"media_key": m_key, "label": m_label, "phrase": m_phrase, "count": 0, "exemple_dx": titre})
            maneuver_counts[m_key]["count"] += 1

            # M : Hypothese, Bilan, Conduite & Annonce IML
            dd_list = extract_section_text(sections, r"differentiel|critere|positif|orientation diag", [3, 7])
            bilan_list = extract_section_text(sections, r"bilan|paraclinique|gold standard|imagerie|laboratoire|explorat", [6, 8])
            pec_list = extract_section_text(sections, r"conduite|prise en charge|therapeutique|traitement|suivi|synthese|smarter", [9, 10, 12])
            piege_list = extract_section_text(sections, r"piege|iatrogen|erreur", [13])

            m_hypothese = first_sentences(dd_list, 320) or f"Hypothèse principale : {titre} (intégrée au diagnostic différentiel de {ssp_nom})."
            m_bilan = first_sentences(bilan_list, 440) or (notions[1] if len(notions) > 1 else "Bilan biologique et imagerie gradués selon recommandations suisses (Smarter Medicine).")
            m_suite = first_sentences(pec_list, 500) or (notions[2] if len(notions) > 2 else "Stabilisation, traitement étiologique conforme au Compendium CH et coordination interdisciplinaire.")
            m_piege = first_sentences(piege_list, 260) or ""
            m_annonce_iml = (
                f"« Monsieur/Madame, au vu de votre tableau et de mon examen clinique, mon hypothèse principale est {titre}. "
                f"Pour le confirmer rapidement et en toute sécurité, je vous propose de réaliser dès maintenant un bilan ciblé, "
                f"tout en vous expliquant chaque étape et les signes qui doivent faire reconsulter sans délai. »"
            )

            # Infobulles interactives (depuis infobulles_why + notions)
            infobulles = []
            for inf in (data.get("infobulles_why") or [])[:4]:
                if isinstance(inf, dict) and inf.get("terme"):
                    infobulles.append({
                        "terme": str(inf["terme"]).strip(),
                        "contexte": str(inf.get("contexte") or "Sémiologie / Raisonnement IML").strip(),
                        "explication": str(inf.get("explication") or "").strip(),
                    })
            if not infobulles and notions:
                infobulles.append({
                    "terme": titre,
                    "contexte": f"{ssp_code} — {ssp_nom}",
                    "explication": " ".join(str(x) for x in notions[:2])[:500],
                })

            sources = []
            for s in (data.get("sources_suisses") or [])[:3]:
                if isinstance(s, dict):
                    org = s.get("organisation", "")
                    ref = s.get("reference", "")
                    tit = s.get("titre", "")
                    sources.append(f"{org} — {tit} ({ref})".strip(" —()"))

            uid = f"ASM-{ssp_num:03d}-{dxf.stem.replace('.', '_')}"
            item = {
                "id": uid,
                "ssp_num": ssp_num,
                "ssp_code": ssp_code,
                "ssp_nom": ssp_nom,
                "dx_file": dxf.name,
                "titre": titre,
                "cim": cim,
                "urgence": urgence,
                "systeme": systeme,
                "systeme_label": SYSTEM_LABELS[systeme],
                "topographie": topo,
                "topo_label": TOPO_ORDER[topo][1],
                "top_stat_ch": is_top_stat,
                "A": {
                    "questions_cibles": a_questions,
                    "drapeaux_rouges": a_redflags,
                },
                "S": {
                    "status_cible": s_cible,
                    "technique_cle": m_label,
                    "verbalisation_iml": m_phrase,
                    "media_key": m_key,
                },
                "M": {
                    "hypothese_dd": m_hypothese,
                    "bilan_confirmation": m_bilan,
                    "conduite_suite": m_suite,
                    "piege_efmh": m_piege,
                    "annonce_iml": m_annonce_iml,
                },
                "infobulles": infobulles,
                "sources_suisses": sources,
            }
            shards[systeme].append(item)

            # Entree ultra-legere pour index_recherche
            records.append({
                "id": uid,
                "titre": titre,
                "ssp": f"SSP {ssp_num:03d} · {ssp_code}",
                "ssp_nom": ssp_nom,
                "cim": cim,
                "urgence": urgence,
                "systeme": systeme,
                "topographie": topo,
                "top_stat_ch": is_top_stat,
            })

    # Ecriture shards par systeme
    shard_counts = {}
    for sys_key, items in shards.items():
        shard_path = SHARDS_DIR / f"shard_{sys_key}.json"
        shard_path.write_text(
            json.dumps({"systeme": sys_key, "label": SYSTEM_LABELS[sys_key], "items": items}, ensure_ascii=False, separators=(",", ":")),
            encoding="utf-8",
        )
        shard_counts[sys_key] = len(items)

    # Ecriture index leger
    records.sort(key=lambda r: (0 if r["top_stat_ch"] else 1, TOPO_ORDER[r["topographie"]][0], r["titre"].lower()))
    index_obj = {
        "total_diagnostics": len(records),
        "nb_ssp_sources": len(ssp_dirs),
        "nb_top_stat_ch": sum(1 for r in records if r["top_stat_ch"]),
        "system_labels": SYSTEM_LABELS,
        "topo_order": {k: {"rang": v[0], "label": v[1]} for k, v in TOPO_ORDER.items()},
        "shard_counts": shard_counts,
        "items": records,
    }
    (DATA_DIR / "atlas_asm_index.json").write_text(
        json.dumps(index_obj, ensure_ascii=False, separators=(",", ":")),
        encoding="utf-8",
    )

    # Liste des manoeuvres a illustrer par Gemini Image
    top_maneuvers = sorted(maneuver_counts.values(), key=lambda x: -x["count"])
    (DATA_DIR / "atlas_top_maneuvers.json").write_text(
        json.dumps({"maneuvers": top_maneuvers}, ensure_ascii=False, indent=2) + "\n",
        encoding="utf-8",
    )

    print(f"[OK ATLAS A-S-M] {len(records)} diagnostics clones depuis {len(ssp_dirs)} SSPs (TOP STAT CH={index_obj['nb_top_stat_ch']})")
    print(f"[OK SHARDS] {len(shard_counts)} shards systeme | Index={(DATA_DIR / 'atlas_asm_index.json').stat().st_size // 1024} Ko")
    print(f"[OK MANOEUVRES] {len(top_maneuvers)} familles de gestes Status")
    return 0


if __name__ == "__main__":
    raise SystemExit(build())
