"""garde_messages.py — contrôle BLOQUANT du fichier de coordination (ordre de Vial, 2026-12-04).

Règle : chaque message tient en 4 lignes au plus sous son en-tête « ### … », chaque ligne en 280 signes au plus.
  python garde_messages.py            -> code 0 = conforme ; code 1 = message(s) trop long(s), listés.
Un message refusé doit être contracté avant tout autre travail. Rien n'est écrit par ce script.
"""
import pathlib, re, sys

MAX_LIGNES, MAX_SIGNES = 4, 280
FICHIER = pathlib.Path(__file__).resolve().parent / "Cowork - Claude Code - coordination.md"

def fautes(texte):
    _, _, bloc = texte.partition("## Messages")
    out = []
    for m in re.split(r"(?m)^(?=### )", bloc):
        if not m.startswith("### "):
            continue
        tete, *corps = m.rstrip().splitlines()
        lignes = [l for l in corps if l.strip()]
        if len(lignes) > MAX_LIGNES:
            out.append(f"{tete}\n   -> {len(lignes)} lignes (max {MAX_LIGNES})")
        for l in lignes:
            if len(l) > MAX_SIGNES:
                out.append(f"{tete}\n   -> ligne de {len(l)} signes (max {MAX_SIGNES}) : {l[:60]}…")
    return out

if __name__ == "__main__":
    f = fautes(FICHIER.read_text(encoding="utf-8"))
    if f:
        print("⛔ BLOQUÉ — message trop long, à contracter avant tout autre travail :")
        print("\n".join(f))
        sys.exit(1)
    print("✅ garde_messages : tous les messages tiennent en 4 lignes de 280 signes au plus.")
