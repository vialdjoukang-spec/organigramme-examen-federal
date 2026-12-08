# Lot 2, vague05 : GT9-089 (anti-clone, controle_75 d3 et d6). Repart de la sauvegarde. Fond et clé inchangés.
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from lot2_lib import mod, run

def g089(i):
    v = i["vignette"]
    a = "Aucune plaie n'est visible sur les parties découvertes."
    assert a in v
    v = v.replace(a, "À l'examen externe des parties découvertes, aucune plaie n'est visible.")
    mod(i, v=v,
        diff={"cible": "décès non clair par indice de déplacement du corps", "cible_nom": "lividités non concordantes avec la position du corps chez une défunte à maladie connue : décès non clair à annoncer"},
        red={"bruit": ["lit électrique installé au salon", "poids de 41 kg", "chemise de nuit"]})

FIX = {"GT9-089": g089}
if __name__ == "__main__":
    print(run(None, "G/tour9/avant_corrections_20261208c_vague05_qcm.json", "G/tour9/vague05_qcm.json", FIX))
