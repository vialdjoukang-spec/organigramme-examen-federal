#!/usr/bin/env python3
"""Lot 9 (RE5 M1) : relecture manuelle de chaque mention classée X dans un champ de prescription
(clé, correction, conduite suisse, R2 Traitement). Entrée : /tmp/l9/rev2.txt (lignes relues une à une, dédoublonnées) ;
sortie : revue_manuelle_hors_sujet_lot9.csv et inventaire_traitements_lot9.csv (lot 8 + colonnes de revue, colonne de source nettoyée)."""
import csv, re, sys, collections
LIB = {"BIO":"valeur ou examen biologique","CAUSE":"médicament cité comme cause, facteur de risque, antécédent ou examen, pas comme prescription",
 "ABS":"abstention, arrêt ou contre-indication","GESTE":"geste ou procédure, sans posologie","HS":"hors du sujet de la question (diagnostic, antécédent ou classe citée)",
 "DIAG":"question diagnostique : traitement cité en complément, hors du sujet de la question","COND":"option discutée, conditionnelle ou écartée dans le texte, sans prescription"}
# D* vérifiés à la main : la dose du même médicament figure ailleurs dans l'item (vérification par motif, lot 9)
DSTAR = {("GT9-044","potassium"),("GT9-044","insuline"),("GT9-054","vitamine b12"),("GT9-071","potassium"),("GT9-071","chlorure de potassium"),
 ("FT9-027","glucosé"),("FT9-028","glucose"),("FT9-035","hydroxocobalamine"),("GT9-059","corticoïde"),("GT9-073","fer"),("GT9-043","dantrolène"),
 ("FT9-097","antihistaminique"),("FT9-051","fer"),("GT9-070","halopéridol"),("GT9-005","fibrinogène"),("GT9-005","atra"),("FT9-039","vitamine d")}
# lignes sans dose, justifiées par le texte (option évoquée, pas une prescription) ; à relire par le contre-audit (A11)
LIMITES = {("GT9-023","corticoïdes"):"« peuvent être discutés » : option évoquée, non retenue comme conduite",
           ("GT9-073","supplémentation"):"fer IV : posologie individualisée (Ganzoni), hors programme de l'item",
           ("FT9-079","fer"):"question sur la stratégie diagnostique, pas sur la dose de fer"}
rev=[]
for l in open("/tmp/l9/rev2.txt",encoding="utf-8"):
    m=re.match(r"(\S+) (\S+) <(.+?)> (\w+) \| (.*)$",l.rstrip("\n"))
    if m: rev.append(m.groups())
rows=[]; cle={}
for it,ch,terme,cl,txt in rev:
    v="justifié X"; just=LIB.get(cl,cl)
    if (it,terme) in DSTAR: v="D* confirmé (dose du même médicament ailleurs dans l'item)"; just="dose présente ailleurs dans l'item"
    if (it,terme) in LIMITES: v="justifié X (limite, à contre-auditer)"; just=LIMITES[(it,terme)]
    rows.append([it,ch,terme,cl,v,just,txt]); cle[(it,terme.lower(),txt[:60])]=(v,just)
with open("revue_manuelle_hors_sujet_lot9.csv","w",encoding="utf-8",newline="") as f:
    w=csv.writer(f); w.writerow(["id","champ_code","terme","classe_relue","verdict","justification","phrase"]); w.writerows(rows)
R=list(csv.DictReader(open("inventaire_traitements_lot8.csv",encoding="utf-8")))
n_rel=n_lib=0
for r in R:
    r["source_item_citant_le_terme"]="" if r["source_item_citant_le_terme"].startswith("aucune source de la correction") else r["source_item_citant_le_terme"]
    k=(r["id"],r["terme"].lower(),r["phrase"][:60]); r["revue_lot9"]="non relu ligne à ligne (hors champ de prescription ou dose présente)"; r["justification_lot9"]=r["justification"]
    if r["statut"]=="X" and k in cle:
        v,j=cle[k]; r["revue_lot9"]="relu à la main : "+v; r["justification_lot9"]=j; n_rel+=1
        if j!=r["justification"]: n_lib+=1
    if r["statut"]=="D": r["revue_lot9"]="dose dans la mention (vérifiée au contrôle des extraits, voir controle_doses_extraits_lot9.txt)"
with open("inventaire_traitements_lot9.csv","w",encoding="utf-8",newline="") as f:
    w=csv.DictWriter(f,fieldnames=list(R[0].keys())); w.writeheader(); w.writerows(R)
c=collections.Counter(r[4] for r in rows)
print(f"lignes relues (dédoublonnées) : {len(rows)} ; appariées à l'inventaire : {n_rel} ; libellés modifiés : {n_lib}"); print(dict(c))
