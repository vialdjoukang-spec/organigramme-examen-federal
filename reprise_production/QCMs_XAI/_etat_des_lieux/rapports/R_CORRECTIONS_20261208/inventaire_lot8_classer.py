import json,re,collections,sys
import subprocess, os
HERE=os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable, os.path.join(HERE,'inventaire_lot8_scan.py')], check=True, stdout=subprocess.DEVNULL)
raw=json.load(open('/tmp/l8/inv_raw.json'))
LAB=re.compile(r"normale?s?\b|\bbas(se)?s?\b|élevée?s?|calcémie|kaliémie|phosphatémie|abaiss|dosage|sérique|taux|marqueur|absorption|carence|déficit|libre|corrig|mmol/l|g/l|µmol|hypo|hyper|surcharge|ferritine|bilan|apport|alimentaire|métabolisme|ponction|numération|culture|riche en|pauvre en|bain",re.I)
LABT={'calcium','albumine','phosphate','potassium','glucose','magnésium','fer','vitamine d','vitamine b12','folate','testostérone','immunoglobulines','vitamine b6','vitamine a','vitamine c','fibrinogène','calcitriol','bicarbonate','glucosé','vitamine b1','vitamine b9','vitamine k','vitamine e','vitamine b3','iodure','oxygène','o2','glucose'}
NEG=re.compile(r"\b(pas d[e'’]|sans|s'abstien|abstention|ne pas|n'est pas|arrêt\w*|interromp\w*|suspend\w*|stopp\w*|éviter|déconseill\w*|contre-indiqu\w*|retir\w*|plutôt que|au lieu|inutile|ni )",re.I)
PROC={'dialyse','hémodialyse','plasmaphérèse','ventilation','vni','transfusion','thrombolyse','fibrinolyse','chimiothérapie','immunothérapie','biothérapie','oxygénothérapie','substitution','supplémentation'}
XF="001 009 010 017 020 027 029 032 034 037 040 048 050 054 056 059 061 064 077 085 090 095 097".split()
XG="002 004 015 024 026 028 029 030 031 040 043 044 046 056 057 061 066 069 070 072 073 082 091 092 095 097".split()
XI={"FT9-"+x for x in XF}|{"GT9-"+x for x in XG}
dosed=collections.defaultdict(set)
for r in raw:
    if r['dose']: dosed[r['id']].add(r['termes'])

DIAG='X','question diagnostique : traitement cité en complément, hors du sujet de la question'
CAUSE='X','médicament cité comme cause, facteur de risque, antécédent ou examen, pas comme prescription'
DAIL='D*','posologie donnée ailleurs dans l’item (synonyme ou classe déjà dosée)'
COND='X','option discutée, conditionnelle ou écartée dans le texte, sans prescription'
OVR={}
for k in ["GT9-013","GT9-018","GT9-036","GT9-053","GT9-063","GT9-077","FT9-058","FT9-067","FT9-047","FT9-038","FT9-019"]: OVR[k]=DIAG
for k in ["GT9-011","GT9-019","GT9-045","GT9-059","FT9-002","FT9-026","FT9-043","FT9-044","FT9-075","GT9-096","FT9-013","FT9-065","FT9-070","GT9-080","FT9-033","FT9-036","GT9-049"]: OVR[k]=CAUSE
for k in ["GT9-052","GT9-054","FT9-082","FT9-100","GT9-079","GT9-081","GT9-005"]: OVR[k]=DAIL
for k in ["GT9-023","FT9-023","FT9-028","FT9-004","GT9-038"]: OVR[k]=COND
OVR[("FT9-051","sulfate ferreux")]=('D','posologie dans la phrase (« un comprimé de sulfate ferreux par jour »)')
OVR[("FT9-051","ipp")]=CAUSE; OVR[("FT9-051","antihistaminiques")]=CAUSE
OVR[("FT9-033","fer")]=CAUSE
OVR[("GT9-058","iec")]=CAUSE
def cls0(r):
    t=r['termes'];p=r['phrase']
    if r['dose']: return 'D','dose dans la mention'
    if r['role'] in ('option_fausse','rejet'): return 'X','distracteur ou option rejetée'
    if r['champ'] in ('mecanisme','piege','plus_fausse'): return 'X','mécanisme ou piège, pas de prescription'
    if t in LABT and LAB.search(p): return 'X','valeur ou examen biologique'
    if NEG.search(p[:max(0,p.lower().find(t))+len(t)+25]): return 'X','abstention, arrêt ou contre-indication'
    if t in dosed[r['id']]: return 'D*','dose donnée ailleurs dans l’item'
    if t in PROC: return 'X','geste ou procédure, sans posologie'
    if r['id'] in XI: return 'X','hors du sujet de la question (diagnostic, antécédent ou classe citée)'
    return '?',''
def cls(r):
    st,j=cls0(r)
    if st=='?':
        o=OVR.get((r['id'],r['termes'])) or OVR.get(r['id'])
        if o: return o
    return st,j
if __name__=='__main__':
    c=collections.Counter(); res=collections.OrderedDict()
    for r in raw:
        r['statut'],r['justif']=cls(r); c[r['statut']]+=1
        if r['statut']=='?': res.setdefault((r['id'],r['termes']),[]).append(f"[{r['champ']}] {r['phrase'][:150]}")
    print(c,len(res),len({k[0] for k in res}))
    import csv
    its={}
    Q=os.path.abspath(os.path.join(HERE,'../../..'))
    for v in "01 02 03 04 05".split():
        for x in json.load(open(f"{Q}/G/tour9/vague{v}_qcm.json",encoding="utf-8")): its[x["id"]]=x
    for x in json.load(open(f"{Q}/F/tour9/qcm.json",encoding="utf-8")): its[x["id"]]=x
    sansrc=collections.Counter()
    with open(os.path.join(HERE,'inventaire_traitements_lot8.csv'),'w',newline='',encoding='utf-8') as f:
        w=csv.writer(f); w.writerow(['id','champ','role','terme','dose_dans_mention','statut','justification','source_item_citant_le_terme','phrase'])
        for r in raw:
            s0=''
            if r['statut'] in ('D','D*'):
                srcs=[x for x in its[r['id']]['correction'].get('sources',[]) if r['termes'][:6].lower() in x.lower()]
                s0=srcs[0][:160] if srcs else 'aucune source de la correction ne nomme ce terme : extrait dans EXTRAITS.md ou à vérifier'
                if not srcs and r['statut']=='D': sansrc[r['id']]+=1
            w.writerow([r['id'],r['champ'],r['role'],r['termes'],'oui' if r['dose'] else 'non',r['statut'],r['justif'],s0,r['phrase'][:400]])
    json.dump(dict(compte=dict(c),residuels=len(res),doses_sans_source_nommant_le_terme=dict(sansrc)),open(os.path.join(HERE,'inventaire_traitements_lot8_resume.json'),'w'),ensure_ascii=False,indent=1)
    json.dump(raw,open('/tmp/l8/inv_cls.json','w'),ensure_ascii=False)
    with open('/tmp/l8/res3.txt','w') as f:
        for (i,t),v in res.items(): f.write(f"{i} {t}: {v[0]}{' (+%d)'%(len(v)-1) if len(v)>1 else ''}\n")
