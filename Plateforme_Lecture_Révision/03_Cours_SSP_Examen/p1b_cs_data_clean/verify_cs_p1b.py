#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
verify_cs_p1b.py — Contrôle bloquant EXIT 0 des sorties assainies P1.B Clinical Skills.
"""

from __future__ import annotations

import json
import re
import subprocess
import sys
from pathlib import Path

SCRIPT_DIR = Path(__file__).resolve().parent
OUT_DIR = SCRIPT_DIR / "output"
CS_SRC_DIR = Path(
    r"c:\Users\viald\OneDrive\Documents\DOSSIER_LOCAL_Examen_Fédéral\Clinical_Skills_CS_by_Gemini_Extrem_Training"
)

EXPECTED_SYSTEMS = [
    "tete_neuro",
    "orl_stomato",
    "cardio_vasc",
    "pneumo",
    "digestif",
    "nephro_uro",
    "endo_metab",
    "gyneco_obs",
    "loco_rhumato",
    "hemato_onco_imm",
    "dermato_infect",
    "ped_psy_autre",
]

CIM_CHAPTER_SYSTEMS = {
    "A": {"dermato_infect", "digestif", "pneumo", "tete_neuro", "nephro_uro", "gyneco_obs", "orl_stomato", "ped_psy_autre", "cardio_vasc", "loco_rhumato"},
    "B": {"dermato_infect", "digestif", "pneumo", "tete_neuro", "nephro_uro", "gyneco_obs", "orl_stomato", "ped_psy_autre", "hemato_onco_imm"},
    "C": {"hemato_onco_imm", "digestif", "pneumo", "gyneco_obs", "nephro_uro", "dermato_infect", "orl_stomato", "tete_neuro", "endo_metab", "loco_rhumato", "ped_psy_autre"},
    "D": {"hemato_onco_imm", "dermato_infect", "gyneco_obs", "digestif", "endo_metab", "tete_neuro", "loco_rhumato", "nephro_uro", "orl_stomato", "pneumo"},
    "E": {"endo_metab", "ped_psy_autre", "cardio_vasc", "nephro_uro", "digestif", "hemato_onco_imm", "loco_rhumato"},
    "F": {"ped_psy_autre", "tete_neuro"},
    "G": {"tete_neuro", "loco_rhumato", "ped_psy_autre", "orl_stomato"},
    "H": {"orl_stomato", "tete_neuro"},
    "I": {"cardio_vasc", "tete_neuro", "pneumo", "digestif", "nephro_uro", "dermato_infect", "loco_rhumato"},
    "J": {"pneumo", "orl_stomato", "ped_psy_autre", "dermato_infect"},
    "K": {"digestif", "orl_stomato", "ped_psy_autre"},
    "L": {"dermato_infect", "loco_rhumato", "ped_psy_autre", "orl_stomato"},
    "M": {"loco_rhumato", "tete_neuro", "dermato_infect", "ped_psy_autre", "hemato_onco_imm"},
    "N": {"nephro_uro", "gyneco_obs", "endo_metab", "ped_psy_autre"},
    "O": {"gyneco_obs", "ped_psy_autre"},
    "P": {"ped_psy_autre", "gyneco_obs"},
    "Q": {"ped_psy_autre", "cardio_vasc", "nephro_uro", "digestif", "loco_rhumato", "tete_neuro", "gyneco_obs", "orl_stomato", "dermato_infect", "pneumo"},
    "R": set(EXPECTED_SYSTEMS),
    "S": {"loco_rhumato", "tete_neuro", "pneumo", "digestif", "cardio_vasc", "nephro_uro", "orl_stomato", "dermato_infect", "gyneco_obs", "ped_psy_autre"},
    "T": {"dermato_infect", "ped_psy_autre", "loco_rhumato", "tete_neuro", "pneumo", "digestif", "cardio_vasc", "nephro_uro", "orl_stomato", "hemato_onco_imm", "endo_metab"},
    "U": {"dermato_infect", "pneumo", "ped_psy_autre"},
    "V": {"loco_rhumato", "tete_neuro", "ped_psy_autre", "dermato_infect"},
    "W": {"loco_rhumato", "tete_neuro", "ped_psy_autre", "dermato_infect"},
    "X": {"ped_psy_autre", "dermato_infect", "tete_neuro", "loco_rhumato"},
    "Y": {"ped_psy_autre", "dermato_infect", "hemato_onco_imm", "cardio_vasc", "digestif", "nephro_uro", "endo_metab"},
    "Z": set(EXPECTED_SYSTEMS),
}


def main() -> int:
    errors: list[str] = []

    # 1. Charger les IDs sources attendus (3823)
    with (CS_SRC_DIR / "data" / "atlas_asm_index.json").open("r", encoding="utf-8") as f:
        src_index = json.load(f)
    src_ids = {it["id"] for it in src_index["items"]}
    if len(src_ids) != 3823:
        errors.append(f"Source index expected 3823 unique IDs, got {len(src_ids)}")

    # 2. Vérifier atlas_asm_index.json en sortie
    out_idx_path = OUT_DIR / "atlas_asm_index.json"
    if not out_idx_path.is_file():
        errors.append("Missing output/atlas_asm_index.json")
        print("FAIL:", errors)
        return 1

    with out_idx_path.open("r", encoding="utf-8") as f:
        out_idx_txt = f.read()
    out_idx = json.loads(out_idx_txt)

    if out_idx.get("total_diagnostics") != 3823:
        errors.append(f"total_diagnostics != 3823 ({out_idx.get('total_diagnostics')})")
    if len(out_idx.get("items", [])) != 3823:
        errors.append(f"len(index.items) != 3823 ({len(out_idx.get('items', []))})")
    idx_ids = {it["id"] for it in out_idx.get("items", [])}
    if idx_ids != src_ids:
        errors.append(f"Index ID mismatch: missing={len(src_ids - idx_ids)}, extra={len(idx_ids - src_ids)}")

    # 3. Vérifier les 12 shards JSON
    comp_rx = re.compile(r"compendium", re.I)
    raw_dx_rx = re.compile(r"^DX\.\d+$", re.I)
    hyphen_cim_rx = re.compile(r"[A-Z]\d{2}-\d")
    first_cim_rx = re.compile(r"\b([A-Z]\d{2}(?:\.[A-Z0-9]{1,3})?)\b")

    shard_ids: list[str] = []
    comp_hits_shards = 0
    raw_dx_count = 0
    hyphen_cim_count = 0
    missing_cim_count = 0
    chapter_mismatch_count = 0
    missing_q17_count = 0
    shard_counts_actual: dict[str, int] = {}

    for sys_key in EXPECTED_SYSTEMS:
        sp = OUT_DIR / "atlas_shards" / f"shard_{sys_key}.json"
        if not sp.is_file():
            errors.append(f"Missing shard_{sys_key}.json")
            continue
        txt = sp.read_text(encoding="utf-8")
        comp_hits_shards += len(comp_rx.findall(txt))
        sh = json.loads(txt)
        items = sh.get("items", [])
        shard_counts_actual[sys_key] = len(items)

        for it in items:
            shard_ids.append(it["id"])
            if it.get("systeme") != sys_key:
                errors.append(f"{it['id']} in shard_{sys_key} has systeme={it.get('systeme')}")
            titre = (it.get("titre") or "").strip()
            if raw_dx_rx.match(titre) or not titre:
                raw_dx_count += 1
            cim = (it.get("cim") or "").strip()
            if not cim or cim in ("—", "-"):
                missing_cim_count += 1
            if hyphen_cim_rx.search(cim):
                hyphen_cim_count += 1
            m = first_cim_rx.search(cim.upper())
            if m:
                chap = m.group(1)[0]
                allowed = CIM_CHAPTER_SYSTEMS.get(chap)
                if allowed and sys_key not in allowed:
                    chapter_mismatch_count += 1
            qs = (it.get("A") or {}).get("questions_patient_exactes")
            if not isinstance(qs, list) or len(qs) < 2 or not all(
                isinstance(q, str) and q.startswith("«") and q.endswith("»") and "?" in q for q in qs
            ):
                missing_q17_count += 1

    if len(shard_ids) != 3823:
        errors.append(f"Sum of 12 shards != 3823 ({len(shard_ids)})")
    if set(shard_ids) != src_ids:
        errors.append(f"Shard ID mismatch: missing={len(src_ids - set(shard_ids))}, extra={len(set(shard_ids) - src_ids)}")
    if out_idx.get("shard_counts") != shard_counts_actual:
        errors.append("index.shard_counts does not match actual shard item counts")
    if comp_hits_shards != 0:
        errors.append(f"Residual Compendium hits in shards: {comp_hits_shards}")
    if len(comp_rx.findall(out_idx_txt)) != 0:
        errors.append("Residual Compendium hits in atlas_asm_index.json")
    if raw_dx_count != 0:
        errors.append(f"Residual raw DX.n titles: {raw_dx_count}")
    if hyphen_cim_count != 0:
        errors.append(f"Residual hyphen CIM codes: {hyphen_cim_count}")
    if missing_cim_count != 0:
        errors.append(f"Residual missing CIM codes: {missing_cim_count}")
    if chapter_mismatch_count != 0:
        errors.append(f"Residual CIM chapter vs systeme mismatches: {chapter_mismatch_count}")
    if missing_q17_count != 0:
        errors.append(f"Items missing valid #17 questions_patient_exactes: {missing_q17_count}")

    # 4. Vérifier stations_master.json
    sm_path = OUT_DIR / "stations_master.json"
    if not sm_path.is_file():
        errors.append("Missing output/stations_master.json")
    else:
        sm_txt = sm_path.read_text(encoding="utf-8")
        json.loads(sm_txt)  # valid JSON
        sm_comp = len(comp_rx.findall(sm_txt))
        if sm_comp != 0:
            errors.append(f"Residual Compendium hits in stations_master.json: {sm_comp}")

    # 5. Vérifier README.md
    rm_path = OUT_DIR / "README.md"
    if not rm_path.is_file():
        errors.append("Missing output/README.md")
    else:
        rm_txt = rm_path.read_text(encoding="utf-8")
        if re.search(r"3\s*731", rm_txt):
            errors.append("Residual '3 731' in README.md")
        cnt_3823 = len(re.findall(r"3\s*823", rm_txt))
        if cnt_3823 < 3:
            errors.append(f"Expected >= 3 occurrences of '3 823' in README.md, got {cnt_3823}")
        if comp_rx.search(rm_txt):
            errors.append("Residual Compendium hit in README.md")

    # 6. Vérifier les 12 shards JS via node --check + 0 Compendium
    js_checked = 0
    for sys_key in EXPECTED_SYSTEMS:
        jp = OUT_DIR / "atlas_shards_js" / f"shard_{sys_key}.js"
        if not jp.is_file():
            errors.append(f"Missing shard_{sys_key}.js")
            continue
        jtxt = jp.read_text(encoding="utf-8")
        if comp_rx.search(jtxt):
            errors.append(f"Residual Compendium hit in shard_{sys_key}.js")
        if not jtxt.startswith(f'window.CS_ATLAS_SHARD_RECU("{sys_key}", '):
            errors.append(f"Unexpected JS wrapper prefix in shard_{sys_key}.js")
        res = subprocess.run(["node", "--check", str(jp)], capture_output=True, text=True)
        if res.returncode != 0:
            errors.append(f"node --check failed on shard_{sys_key}.js: {res.stderr.strip()}")
        else:
            js_checked += 1

    summary = {
        "verdict": "PASS" if not errors else "FAIL",
        "total_items": len(shard_ids),
        "unique_ids_match_source": set(shard_ids) == src_ids,
        "compendium_hits_shards": comp_hits_shards,
        "raw_dx_titles": raw_dx_count,
        "hyphen_cim_codes": hyphen_cim_count,
        "missing_cim_codes": missing_cim_count,
        "chapter_system_mismatches": chapter_mismatch_count,
        "missing_q17": missing_q17_count,
        "node_check_js_shards_ok": f"{js_checked}/12",
        "shard_counts": shard_counts_actual,
        "errors": errors,
    }
    print(json.dumps(summary, ensure_ascii=False, indent=2))
    return 0 if not errors else 1


if __name__ == "__main__":
    sys.exit(main())
