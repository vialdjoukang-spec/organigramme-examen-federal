#!/usr/bin/env python3
# Ajoute à EXTRAITS.md la section « Lot 10 (RE6) » : extraits verbatim vérifiés (chaque citation doit figurer, espaces normalisés, dans le fichier source local).
import re, os, sys
H = os.path.dirname(os.path.abspath(__file__)); S = os.path.join(H, "sources")
def ws(t): return re.sub(r"\s+", " ", t)
def ligne(p, c):
    cle = ws(c)[:28]
    for n, l in enumerate(open(os.path.join(S, p), encoding="utf-8", errors="ignore").read().splitlines(), 1):
        if cle in ws(l): return n
    return "?"
def lire(p): return ws(open(os.path.join(S, p), encoding="utf-8", errors="ignore").read())
SPEC = [
 ("FT9-049 FT9-050 FT9-051 FT9-079", "sulfate ferreux 200 mg = 65 mg de fer ; un comprimé par jour d'emblée, un jour sur deux seulement en cas d'intolérance (BSG 2021, Snook, Gut 2021;70:2030)", "lot7/bsg2021_pmc8515119.txt", [
   "We recommend that the initial treatment of IDA should be with one tablet per day of ferrous sulphate, fumarate or gluconate. If not tolerated, a reduced dose of one tablet every other day, alternative oral preparations or parenteral iron should be considered",
   "Based on the available literature, a once daily dose of 50–100 mg of elemental iron (eg, one ferrous sulfate 200 mg tablet a day) taken in the fasting state may be the best compromise option",
   "Ferrous sulfate Tablet 200 mg 65 mg",
   "We recommend that patients should be monitored in the first 4 weeks for an Hb response to oral iron, and treatment should be continued for a period of around 3 months after normalisation of the Hb level"]),
 ("GT9-060", "propranolol 60 à 80 mg per os toutes les 4 h (De Leo, Lancet 2016, tableau 4)", "lot10/de_leo_lancet_2016_pmc5014602_table4.txt", [
   "Propranolol 60–80 mg every 4 h, orally (it can also be given intravenously)",
   "in patients with heart failure or contraindication to β blockers, such as asthma or bronchospasm, strict monitoring and extreme caution is recommended"]),
 ("GT9-060", "propranolol 60-80 mg per os (Elmenyar 2023, revue)", "lot8/elmenyar_2023_mdpi.txt", ["Propranolol: 1. oral or NGT 60–80 mg,"]),
 ("GT9-012", "capsaïcine 0,025 % : 3 fois par jour pendant 4 semaines (S2k 2025, tableau 9 ; Wallengren 1991, notalgie)", "lot9/pmc_s2k_pruritus_2025.txt", [
   "Topical capsaicin 0.025%‒1% thrice/day for 4 weeks",
   "0.025% capsaicin is well tolerated by most patients"]),
 ("GT9-012", "capsaïcine 0,025 % dans la notalgie paresthésique : 5 fois par jour 1 semaine puis 3 fois par jour 3 à 6 semaines (Wallengren 1991)", "lot10/wallengren_1991_jaad_capsaicin_notalgia.txt", [
   "Capsaicin cream 0.025%(Zostrix, Genderm, Northbrook, Il1.) was applied five times daily for 1week and then three times daily for 3 to 6 weeks"]),
 ("FT9-047", "pyridoxine : 10-20 mg/j (notice suisse) et 50-75 mg/j (notice suisse)", "lot9/isoniaz_tb_fi_ch.txt", [
   "Zur Vermeidung unerwünschter neurologischer Wirkungen sollten täglich 10–20 mg Pyridoxin (Vitamin B6) verabreicht werden.",
   "Durch die zusätzliche Zufuhr von Pyridoxin (Vitamin B6) in einer Dosierung von 50–75 mg/Tag kann gegen Parästhesien und Polyneuritis weitgehend vorgesorgt werden."]),
 ("FT9-047", "pyridoxine : 25-50 mg/j en prévention, 100 mg/j si neuropathie (CDC)", "lot10/cdc_tb_treatment_pyridoxine_2026-12-12.txt", [
   "Pyridoxine (vitamin B6), 25–50 mg/day, is given with INH to all persons at risk of neuropathy",
   "For patients with peripheral neuropathy, experts recommend increasing pyridoxine dose to 100 mg/day."]),
 ("FT9-031 FT9-032 FT9-033", "cyanocobalamine 1000 µg IM tous les 2 jours puis 1000 µg par mois ; B12 de prophylaxie chez le végan (mediX 05/2023)", "lot7/medix_b12_2023-05.txt", [
   "Bei makrozytärer Anämie mit neurologischen Schäden : 1’000 µg Cyanocobalamin alle 2 Tage bis zur Besserung des Blutbildes, dann Erhaltungstherapie: 1’000 µg monatlich.",
   "1 ml = 19 Tropfen = 50 µg, d. h. 1 Tropfen = 2,631 µg; eine angemessene Dosierung ist 2 x täglich 1 Tropfen",
   "1’000µg Cyanocobalamin (1 Ampulle) 1 x wöchentlich bis zur Normalisierung des Blutbildes"]),
 ("GT9-008", "antihistaminique H1 de 2e génération jusqu'à 4 fois la dose standard, cétirizine incluse, hors AMM (AWMF S3 urticaire 2022)", "lot8/awmf_urtikaria_2022.txt", [
   "Studien unterstützen den Einsatz von Bilastin, Cetirizin, Deslorata- din, Ebastin (maximal 40 mg/Tag), Fexofenadin, Levocetirizin und Rupatadin in bis zu vierfacher Standarddosierung (off-label).",
   "Die Patient:innen müssen aber darüber informiert wer- den, dass eine Hochdosierung von H1-AH-2G „off-label“ ist."]),
]
out = ["", "## Lot 10 (RE6) — extraits verbatim : une ligne par valeur de dose (12.12.2026)", ""]
for items, titre, fich, cites in SPEC:
    txt = lire(fich); out.append(f"- {items} — {titre} — `{os.path.basename(fich)}`")
    for c in cites:
        assert ws(c) in txt, (fich, c[:70])
        out.append(f"  - l.{ligne(fich, c)} : « {ws(c)} »")
out.append("")
out.append("Limites : le texte intégral de l'ATA 2016 (Ross, Thyroid 2016;26:1343) n'a pas pu être récupéré (liebertpub : 403 ; thyroid.org : page HTML sans le PDF) ; la dose du propranolol repose sur De Leo 2016 (Lancet, revue) et Elmenyar 2023. La fréquence et la durée de la capsaïcine de GT9-012 viennent du tableau 9 de la S2k (prurit aquagénique, cas cliniques) et de Wallengren 1991 (notalgie, série de cas), non d'une recommandation propre à la notalgie.")
p = os.path.join(S, "EXTRAITS.md"); t = open(p, encoding="utf-8").read()
assert "## Lot 10 (RE6)" not in t
open(p, "w", encoding="utf-8").write(t.rstrip("\n") + "\n" + "\n".join(out) + "\n")
print("section Lot 10 ajoutée :", len(out), "lignes")
