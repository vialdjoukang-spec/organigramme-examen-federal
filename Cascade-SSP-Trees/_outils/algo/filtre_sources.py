"""filtre_sources.py — décision de Vial (2026-12-04) : sources SUISSES exclusivement dans les cascades.

purger(faits) retire des faits embarqués toute entrée de source non suisse (clés contenant « source »)
et renvoie la liste des autres passages qui citent encore une source étrangère, à traiter à la main.
"""
import re

ETRANGERES = re.compile(r"\b(ESC|ERC|GINA|ATS/ERS|ATS|ERS|AHA|ACC|NICE|CMAJ|EASL|EASD|EASO|ESGE|WSES|ESVS|BSG|"
                        r"ACPGBI|IDSA|KDIGO|ADA|EULAR|ACR|Surviving Sepsis|UpToDate|Lugano|CDC|WHO)\b")

def purger(faits, chemin="", restes=None):
    restes = [] if restes is None else restes
    if isinstance(faits, dict):
        for k in list(faits):
            v = faits[k]
            if "source" in k.lower() and isinstance(v, list):
                faits[k] = [s for s in v if not ETRANGERES.search(str(s))]
            else:
                purger(v, f"{chemin}.{k}", restes)
    elif isinstance(faits, list):
        for i, v in enumerate(faits):
            purger(v, f"{chemin}[{i}]", restes)
    elif isinstance(faits, str) and ETRANGERES.search(faits):
        restes.append(f"{chemin} : {faits[:90]}")
    return restes
