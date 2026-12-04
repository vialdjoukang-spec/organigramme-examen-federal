import json, re, collections, statistics, sys
d=json.load(open(sys.argv[1])); Q=d['questions']; lots={l['id']:l for l in d['lots']}
C=collections.Counter; n=len(Q)
fmt=C(q['format'] for q in Q); ed=C(q.get('statut_editorial') for q in Q); prov=C(q.get('statut_provenance') for q in Q)
psy=C((q.get('indexation') or {}).get('statut_psychometrique') for q in Q)
cat=C((q['ssp'] or {}).get('code','?')[:1] for q in Q); ssp=set((q['ssp'] or {}).get('code') for q in Q)
nopt=C(len(q.get('propositions') or []) for q in Q if q['format']=='A')
vl=[len(q['vignette'].split()) for q in Q]
choix=C((q.get('correction') or {}).get('choix') for q in Q if q['format']=='A')
# correct answer longest?
lg=tot=0
for q in Q:
  if q['format']!='A': continue
  P=q['propositions']; c=(q['correction'] or {}).get('choix')
  L={p['id']:len(p['texte']) for p in P}
  if c in L: tot+=1; lg+= L[c]==max(L.values())
dup=C(re.sub(r'\W+',' ',q['question'].lower()).strip() for q in Q); dq=sum(v for v in dup.values() if v>1)
dupv=C(q['vignette'][:120] for q in Q); dv=sum(v for v in dupv.values() if v>1)
neg=sum(bool(re.search(r"\b(sauf|ne .* pas|n[’']est pas|faux|incorrect)\b",q['question'].lower())) for q in Q)
age=sum(bool(re.search(r'\b\d{1,3} ans\b',q['vignette'])) for q in Q)
vital=sum(bool(re.search(r'(mmHg|/min|°C|SpO2|g/l|mmol/l)',q['vignette'])) for q in Q)
refs=C(r for q in Q for r in (q.get('correction') or {}).get('references',[]))
expl=[len(((q.get('correction') or {}).get('explication') or '').split()) for q in Q]
srcs=json.dumps([l.get('sources') for l in d['lots']],ensure_ascii=False)
etr=C(m.upper() for m in re.findall(r'\b(UpToDate|NICE|AHA|ESC|ERC|IDSA|WHO|OMS|CDC|Compendium|AIPS|Swissmedic|OFSP|BAG|HUG|CHUV|SSMI|SGIM|Smarter Medicine|Insel|USZ|Medix|mediX|PubMed|Cochrane)\b',srcs,re.I))
print(json.dumps({"n":n,"formats":fmt,"cat":cat,"ssp_distincts":len(ssp),"statut_editorial":ed,"provenance":prov,"psychometrie":psy,
 "options_typeA":nopt,"lettre_juste_A":choix,"juste_est_la_plus_longue_%":round(100*lg/max(tot,1),1),
 "vignette_mots_med":statistics.median(vl),"vignette_<25mots_%":round(100*sum(v<25 for v in vl)/n,1),
 "vignettes_avec_age_%":round(100*age/n,1),"vignettes_avec_signes_vitaux_ou_bio_%":round(100*vital/n,1),
 "questions_dupliquees":dq,"debuts_vignette_dupliques":dv,"questions_negatives":neg,
 "explication_mots_med":statistics.median(expl),"references_top":refs.most_common(12),"sources_lots_mentions":etr},ensure_ascii=False,indent=0))
