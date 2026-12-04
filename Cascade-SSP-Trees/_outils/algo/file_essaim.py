"""file_essaim.py : file des SSP à réviser sous la porte, calculée par empreinte (0 jeton).
Un SSP est « fait » si son algo/<n>.py est validé par la porte avec cette empreinte exacte ; il n'est jamais renvoyé à un agent."""
import hashlib, json, pathlib, sys
ICI = pathlib.Path(__file__).parent
ATTENTE = {39: "gabarit caché, attend la refonte", 133: "gabarit caché, attend la refonte", 248: "gabarit caché, attend la refonte",
           60: "audit en cours", 61: "audit en cours", 62: "audit en cours", 63: "audit en cours"}
AUDITES = [1, 2, 3, 4, 34, 56, 57, 58, 59]
fait, todo = [], []
for f in sorted((x for x in ICI.glob("*.py") if x.stem.isdigit()), key=lambda x: int(x.stem)):
    n = int(f.stem); v = ICI / ".porte" / f"{n}.valide.json"
    ok = v.exists() and json.loads(v.read_text()).get(f.name) == hashlib.sha256(f.read_bytes()).hexdigest()
    (fait if ok else todo).append(n)
todo = [n for n in todo if n not in ATTENTE]
todo.sort(key=lambda n: (n not in AUDITES, n))
print(json.dumps({"fait": fait, "attente": ATTENTE, "a_faire": todo}, ensure_ascii=False))
