#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_qcm_xai_packs.py
Consolide et déduplique strictement tous les `*_qcm.json` par catégorie PROFILES
(`G`, `S`, `F`, `O`) sans notion de « Tour », puis génère 5 packs JSONP
100 % hors ligne (`file:///`) dans `packs/` :
  - `packs/G.js`, `packs/S.js`, `packs/F.js`, `packs/O.js`
  - `packs/manifest.js`
"""

from __future__ import annotations

import json
import re
from collections import Counter, defaultdict
from datetime import datetime, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
PACKS_DIR = HERE / "packs"
CATS = ("G", "S", "F", "O")


def normalize_ssp_code(raw: str) -> str:
    s = re.sub(r"\s+", "", str(raw or "")).upper()
    m3 = re.match(r"^([SFO])(\d)(\d{2})$", s)
    if m3:
        return f"{m3.group(1)}{int(m3.group(2))}.{int(m3.group(3))}"
    m_dot = re.match(r"^([GSFO])(\d+)\.(\d+)$", s)
    if m_dot:
        return f"{m_dot.group(1)}{int(m_dot.group(2))}.{int(m_dot.group(3))}"
    m_g = re.match(r"^([GSFO])(\d+)$", s)
    if m_g:
        return f"{m_g.group(1)}{int(m_g.group(2))}"
    return s or "AUTRE"


def ssp_sort_key(code: str) -> tuple[int, int, int, str]:
    m = re.match(r"^([GSFO])(\d+)(?:\.(\d+))?$", code)
    if not m:
        return (9, 999, 999, code)
    cat_idx = CATS.index(m.group(1)) if m.group(1) in CATS else 9
    major = int(m.group(2))
    minor = int(m.group(3)) if m.group(3) else 0
    return (cat_idx, major, minor, code)


def item_sort_key(q: dict) -> tuple[tuple[int, int, int, str], str, int, str]:
    ssp_k = ssp_sort_key(q.get("ssp_code", ""))
    seq = q.get("sequence") if isinstance(q.get("sequence"), dict) else {}
    seq_id = str(seq.get("id") or "~~~~")
    try:
        seq_step = int(seq.get("etape") or 0)
    except (TypeError, ValueError):
        seq_step = 0
    return (ssp_k, seq_id, seq_step, str(q.get("id") or ""))


def file_priority_key(p: Path) -> tuple[int, str]:
    # Traiter les fichiers complets avant les blocs _b1_/_b2_
    is_split = 1 if re.search(r"_b\d+_", p.stem, re.I) else 0
    return (is_split, p.name)


def main() -> int:
    PACKS_DIR.mkdir(parents=True, exist_ok=True)
    for old in PACKS_DIR.glob("*.js"):
        old.unlink()

    qcm_files = sorted(
        (p for p in HERE.glob("*_qcm.json") if p.is_file()),
        key=file_priority_key,
    )
    if not qcm_files:
        raise FileNotFoundError(f"Aucun fichier *_qcm.json trouvé dans {HERE}")

    seen_ids: set[str] = set()
    raw_count = 0
    duplicates_removed = 0
    by_cat_items: dict[str, list[dict]] = {c: [] for c in CATS}
    by_format: Counter[str] = Counter()

    for jf in qcm_files:
        raw_data = json.loads(jf.read_text(encoding="utf-8"))
        if isinstance(raw_data, list):
            items = raw_data
        elif isinstance(raw_data, dict):
            items = next((v for v in raw_data.values() if isinstance(v, list)), [])
        else:
            items = []

        file_cat = jf.stem.split("_")[0].upper()
        for q in items:
            raw_count += 1
            qid = str(q.get("id") or "").strip()
            if qid and qid in seen_ids:
                duplicates_removed += 1
                continue
            if qid:
                seen_ids.add(qid)

            cat = str(q.get("categorie") or file_cat).upper().strip()
            if cat not in by_cat_items:
                cat = file_cat if file_cat in by_cat_items else "O"

            raw_ssp = str(q.get("ssp") or "").strip()
            ssp_code = normalize_ssp_code(raw_ssp)
            q_copy = dict(q)
            q_copy["categorie"] = cat
            q_copy["ssp_code"] = ssp_code
            by_cat_items[cat].append(q_copy)
            by_format[str(q.get("format") or "A")] += 1

    by_cat_counts: dict[str, int] = {}
    ssps_manifest: dict[str, list[dict]] = {}

    for cat in CATS:
        items = sorted(by_cat_items[cat], key=item_sort_key)
        by_cat_counts[cat] = len(items)

        ssp_groups: dict[str, dict] = defaultdict(lambda: {"count": 0, "title": "", "formats": Counter()})
        for q in items:
            sc = q["ssp_code"]
            grp = ssp_groups[sc]
            grp["count"] += 1
            if not grp["title"] and q.get("ssp_titre_fr"):
                grp["title"] = str(q["ssp_titre_fr"]).strip()
            grp["formats"][str(q.get("format") or "A")] += 1

        ssps_manifest[cat] = [
            {
                "code": sc,
                "title": grp["title"],
                "count": grp["count"],
                "formats": dict(grp["formats"]),
            }
            for sc, grp in sorted(ssp_groups.items(), key=lambda kv: ssp_sort_key(kv[0]))
        ]

        pack_path = PACKS_DIR / f"{cat}.js"
        payload = json.dumps(items, ensure_ascii=False, separators=(",", ":"))
        pack_path.write_text(
            f"window.__QCM_XAI_PACK({json.dumps(cat)},{payload});\n",
            encoding="utf-8",
            newline="\n",
        )

    total_mcqs = sum(by_cat_counts.values())
    manifest = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "total_mcqs": total_mcqs,
        "raw_count": raw_count,
        "duplicates_removed": duplicates_removed,
        "by_cat": by_cat_counts,
        "by_format": dict(by_format),
        "ssps": ssps_manifest,
    }
    (PACKS_DIR / "manifest.js").write_text(
        "window.__QCM_XAI_MANIFEST = "
        + json.dumps(manifest, ensure_ascii=False, separators=(",", ":"))
        + ";\n",
        encoding="utf-8",
        newline="\n",
    )

    print(
        f"[OK] 4 packs G/S/F/O + manifest.js generes -> {total_mcqs} QCM uniques "
        f"(raw={raw_count}, doublons_supprimes={duplicates_removed}) | by_cat={by_cat_counts} | by_format={dict(by_format)}"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
