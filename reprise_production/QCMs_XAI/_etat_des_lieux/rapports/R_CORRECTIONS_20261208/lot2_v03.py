# Lot 2, vague03 : GT9-058 (anti-clone). Repart de la sauvegarde. Fond et clé inchangés.
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from lot2_lib import mod, run

def g058(i): mod(i, car_sans=[63],
 v="Un homme de 73 ans, dialysé trois fois par semaine pour une néphropathie diabétique, est amené par le 144 aux urgences de l'Hôpital de Soleure : il a manqué deux séances après un séjour à l'étranger et se plaint de jambes gonflées, d'une prise de 3,5 kg et d'une faiblesse musculaire. À l'examen, la pression artérielle est à 158/92 mmHg, le pouls à 52/min, la SpO2 à 95 % ; les jambes gardent le godet jusqu'aux genoux et l'auscultation révèle quelques crépitants aux bases. Le potassium plasmatique est à 7,1 mmol/l, la glycémie à 6,2 mmol/l. L'ECG montre des ondes T amples et pointues et des QRS à 130 ms.",
 q="Quelle mesure faut-il administrer en premier ?",
 o={"A": "Perfusion lente de 10 ml de chlorure de calcium (solution à 10 %) sous monitorage ECG", "B": "Cyclosilicate de zirconium et sodium 10 g par voie orale, avec nouveau dosage dans 4 heures",
    "C": "Bicarbonate de sodium 50 mmol par voie veineuse, avec gazométrie de contrôle", "D": "Salbutamol nébulisé (10 à 20 mg) en monothérapie, en attendant le néphrologue", "E": "Séance d'hémodialyse en urgence, avant tout médicament"},
 rep="Perfusion lente de 10 ml de chlorure de calcium (solution à 10 %) sous monitorage ECG.",
 diff={"cible": "toxicité cardiaque du potassium chez un patient en insuffisance rénale terminale", "cible_nom": "hémodialysé non observant, avec surcharge hydrique et retentissement électrique de la kaliémie"})

FIX = {"GT9-058": g058}
if __name__ == "__main__":
    print(run(None, "G/tour9/avant_corrections_20261208c_vague03_qcm.json", "G/tour9/vague03_qcm.json", FIX))
