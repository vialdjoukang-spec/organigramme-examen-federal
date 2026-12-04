import json,glob,re,collections,statistics,sys
D=sys.argv[1]; C=collections.Counter
items=[];fich=C()
for f in sorted(glob.glob(D+'/*.json')):
  d=json.load(open(f)); L=d if isinstance(d,list) else d.get('items',[])
  fich[f.split('/')[-1]]=len(L); items+= [dict(x,_f=f.split('/')[-1]) for x in L if isinstance(x,dict)]
n=len(items); ids=C(x.get('id') for x in items)
uniq={};[uniq.setdefault(x.get('id'),x) for x in items]; U=list(uniq.values())
fmt=C(x.get('format') for x in U); cat=C((x.get('categorie') or '?') for x in U); ssp=set(x.get('ssp') for x in U)
st=C(((x.get('qualite') or {}).get('statut') if isinstance(x.get('qualite'),dict) else None) for x in U)
A=[x for x in U if x.get('format')=='A']
nopt=C(len(x.get('options') or []) for x in A); lettre=C(str(x.get('correct')).strip()[:1] for x in A)
lg=t=0
for x in A:
  O={o.get('lettre'):len(o.get('texte','')) for o in x.get('options') or []}; c=str(x.get('correct')).strip()[:1]
  if c in O: t+=1; lg+=O[c]==max(O.values())
K=[x for x in U if x.get('format')=='Kprime']; kplus=C(sum(1 for o in x.get('options') or [] if o.get('vrai')) for x in K)
vl=[len((x.get('vignette') or '').split()) for x in U]
vit=sum(bool(re.search(r'(mmHg|/min|°C|SpO2|g/l|mmol/l|µmol/l)',x.get('vignette') or '')) or bool(x.get('biologie')) for x in U)
ctx=sum(bool(re.search(r'\b(HUG|CHUV|Insel|cabinet|Suisse|Genève|Lausanne|Berne|Zurich|Bâle|Neuchâtel|Valais|Fribourg|Tessin)\b',x.get('vignette') or '')) for x in U)
dq=C(re.sub(r'\W+',' ',(x.get('question') or '').lower()).strip() for x in U); dup=sum(v for v in dq.values() if v>1)
dv=C((x.get('vignette') or '')[:150] for x in U); dupv=sum(v for v in dv.values() if v>1)
incoh=0
for x in A:
  r=str(((x.get('correction') or {}).get('reponse')) or '').strip()[:1]; c=str(x.get('correct')).strip()[:1]
  if r and c and r!=c: incoh+=1
srcs=' '.join(json.dumps((x.get('correction') or {}).get('sources',''),ensure_ascii=False) for x in U)
mot=C(m.upper() for m in re.findall(r'\b(AIPS|Swissmedic|Compendium|OFSP|BAG|HUG|CHUV|Insel|USZ|USB|SSMI|SGIM|Smarter Medicine|SwissPedDose|Tox Info|NICE|ESC|ERC|AHA|IDSA|GINA|GOLD|KDIGO|EASL|UpToDate|WHO|OMS|CDC|ESMO|NCCN)\b',srcs,re.I))
nosrc=sum(1 for x in U if not (x.get('correction') or {}).get('sources'))
expl=[len(json.dumps(x.get('correction') or {},ensure_ascii=False))//6 for x in U]
print(json.dumps({"lignes":n,"ids_uniques":len(U),"doublons_id":n-len(U),"fichiers":len(fich),"formats":fmt,"categories":cat,"ssp_distincts":len(ssp),
"statut":st,"typeA_options":nopt,"lettre_juste_A":lettre,"juste_plus_longue_%":round(100*lg/max(t,1),1),"kprime_nb_vrai":kplus,
"vignette_mots_med":statistics.median(vl),"vignette_<40_%":round(100*sum(v<40 for v in vl)/len(U),1),"vitaux_ou_bio_%":round(100*vit/len(U),1),"contexte_suisse_%":round(100*ctx/len(U),1),
"enonces_dupliques":dup,"debuts_vignette_dupliques":dupv,"A_reponse_incoherente":incoh,"sans_sources":nosrc,"sources_mentions":mot,"correction_mots_med":statistics.median(expl)},ensure_ascii=False,indent=0))
