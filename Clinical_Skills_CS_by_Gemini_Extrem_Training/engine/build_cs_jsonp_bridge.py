#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
build_cs_jsonp_bridge.py
Genere les miroirs JSONP (.js) des donnees CS (stations_master, socle_vial_suisse,
skills_cs_manifest, atlas_asm_index, status_media_manifest, atlas_iml_enriched,
et atlas_shards) pour une ouverture directe file:/// sans CORS de app/index.html.
"""
from __future__ import annotations

import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "data"
SHARDS_SRC = DATA / "atlas_shards"
SHARDS_JS = DATA / "atlas_shards_js"


def load_or_default(p: Path, default):
    if p.exists():
        return json.loads(p.read_text(encoding="utf-8"))
    return default


def main() -> int:
    bundle = {
        "stations": load_or_default(DATA / "stations_master.json", {"stations": []}),
        "socle": load_or_default(DATA / "socle_vial_suisse.json", {}),
        "skills": load_or_default(DATA / "skills_cs_manifest.json", {}),
        "atlas_index": load_or_default(DATA / "atlas_asm_index.json", {"items": [], "total_diagnostics": 0}),
        "atlas_media": load_or_default(DATA / "status_media_manifest.json", {"maneuvers": {}}),
        "atlas_enriched": load_or_default(DATA / "atlas_iml_enriched.json", {"enriched": {}}),
    }
    bundle_js = DATA / "cs_bundle.js"
    bundle_js.write_text(
        "window.CS_BUNDLE = " + json.dumps(bundle, ensure_ascii=False, separators=(",", ":")) + ";\n",
        encoding="utf-8",
        newline="\n",
    )

    cnt_shards = 0
    if SHARDS_SRC.exists():
        SHARDS_JS.mkdir(parents=True, exist_ok=True)
        for p in sorted(SHARDS_SRC.glob("shard_*.json")):
            sys_key = p.stem.replace("shard_", "", 1)
            txt = p.read_text(encoding="utf-8")
            (SHARDS_JS / f"{p.stem}.js").write_text(
                f"window.CS_ATLAS_SHARD_RECU({json.dumps(sys_key)}, {txt});\n",
                encoding="utf-8",
                newline="\n",
            )
            cnt_shards += 1

    print(
        f"[OK CS JSONP] {len(bundle['stations'].get('stations', []))} stations | "
        f"{cnt_shards} atlas shards -> {bundle_js.name} ({bundle_js.stat().st_size // 1024} Ko)"
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
