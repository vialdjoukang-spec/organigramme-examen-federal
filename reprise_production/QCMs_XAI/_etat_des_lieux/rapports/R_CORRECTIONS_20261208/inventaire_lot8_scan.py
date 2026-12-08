# Inventaire exhaustif des mentions de traitement (lot 8)
import json,re,sys,csv,collections
import os
Q=os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)),'../../..'))+'/'
def load():
    it=[]
    for v in '01 02 03 04 05'.split(): it+=json.load(open(Q+f'G/tour9/vague{v}_qcm.json'))
    it+=json.load(open(Q+'F/tour9/qcm.json'))
    return it
MOL=r"""amoxicilline|clavulan\w*|ceftriaxone|céfuroxime|cefuroxime|céfazoline|cefazoline|céfépime|ceftazidime|pipéracilline|tazobactam|méropénème|imipénème|vancomycine|clindamycine|doxycycline|azithromycine|clarithromycine|érythromycine|ciprofloxacine|lévofloxacine|moxifloxacine|cotrimoxazole|triméthoprime|sulfaméthoxazole|nitrofurantoïne|fosfomycine|métronidazole|tinidazole|gentamicine|amikacine|rifampicine|isoniazide|pyrazinamide|éthambutol|flucloxacilline|pénicilline|benzathine|aciclovir|valaciclovir|ganciclovir|oseltamivir|ivermectine|albendazole|mébendazole|praziquantel|fluconazole|amphotéricine|artésunate|artéméther|atovaquone|chloroquine|hydroxychloroquine|paracétamol|ibuprofène|naproxène|diclofénac|métamizole|kétorolac|morphine|oxycodone|fentanyl|tramadol|codéine|naloxone|kétamine|propofol|midazolam|lorazépam|diazépam|clonazépam|lévétiracétam|valproate|acide valproïque|phénytoïne|fosphénytoïne|carbamazépine|lamotrigine|halopéridol|quétiapine|olanzapine|rispéridone|lithium|sertraline|escitalopram|citalopram|fluoxétine|venlafaxine|mirtazapine|trazodone|zolpidem|méthylphénidate|buprénorphine|méthadone|thiamine|cyanocobalamine|hydroxocobalamine|vitamine [A-Z0-9]+|acide folique|folate|fer|sulfate ferreux|carboxymaltose|calcitriol|cholécalciférol|calcium|gluconate de calcium|phosphate|potassium|KCl|chlorure de potassium|magnésium|sulfate de magnésium|bicarbonate|glucose|glucosé|insuline|metformine|gliclazide|empagliflozine|dapagliflozine|sémaglutide|liraglutide|lévothyroxine|carbimazole|méthimazole|propylthiouracile|PTU|iodure|lugol|hydrocortisone|prednisone|prednisolone|méthylprednisolone|dexaméthasone|fludrocortisone|budésonide|bétaméthasone|clobétasol|adrénaline|épinéphrine|noradrénaline|dobutamine|dopamine|atropine|amiodarone|adénosine|digoxine|vérapamil|diltiazem|métoprolol|bisoprolol|carvédilol|propranolol|esmolol|labétalol|aténolol|nébivolol|amlodipine|nifédipine|nicardipine|urapidil|hydralazine|nitroglycérine|trinitrine|dinitrate|ramipril|énalapril|lisinopril|périndopril|losartan|valsartan|candesartan|sacubitril|spironolactone|éplérénone|furosémide|torasémide|hydrochlorothiazide|chlortalidone|indapamide|acétazolamide|mannitol|aspirine|acide acétylsalicylique|clopidogrel|prasugrel|ticagrélor|héparine|énoxaparine|nadroparine|daltéparine|fondaparinux|rivaroxaban|apixaban|edoxaban|dabigatran|warfarine|acénocoumarol|phenprocoumone|vitamine K|protamine|idarucizumab|andexanet|alteplase|altéplase|ténectéplase|tranexamique|fibrinogène|PPSB|plasma frais|concentré plaquettaire|concentrés? érythrocytaires?|immunoglobulines?|IgIV|albumine|terlipressine|octréotide|somatostatine|pantoprazole|ésoméprazole|oméprazole|IPP|ondansétron|métoclopramide|dompéridone|lactulose|rifaximine|loperamide|lopéramide|mésalazine|infliximab|adalimumab|vedolizumab|ustékinumab|azathioprine|méthotrexate|ciclosporine|tacrolimus|mycophénolate|cyclophosphamide|rituximab|tocilizumab|colchicine|allopurinol|fébuxostat|rasburicase|bisphosphonate|zolédronate|alendronate|dénosumab|calcitonine|cinacalcet|salbutamol|ipratropium|tiotropium|formotérol|salmétérol|fluticasone|montélukast|omalizumab|cétirizine|lévocétirizine|loratadine|desloratadine|fexofénadine|clémastine|antihistaminique\w*|icatibant|ATRA|trétinoïne|imatinib|tamoxifène|létrozole|anastrozole|leuproréline|cabergoline|bromocriptine|desmopressine|ocytocine|misoprostol|mifépristone|progestatif|œstrogène|estradiol|lévonorgestrel|ulipristal|testostérone|finastéride|tamsulosine|sildénafil|botulique|toxine botulique|dantrolène|bromazépam|neostigmine|néostigmine|pyridostigmine|lidocaïne|bupivacaïne|tétracaïne|charbon activé|N-acétylcystéine|acétylcystéine|flumazénil|fomépizole|hydroxocobalamine|sugammadex|oxygène|O2|antibiothérapie|antibiotiques?|antalgi\w*|analgési\w*|antipyrétique|corticothérapie|corticoïdes?|dermocorticoïde|anticoagulation|anticoagulant|thrombolyse|fibrinolyse|bêtabloquant|IEC|sartan|ARNI|iSGLT2|diurétique|remplissage|cristalloïde|Ringer|NaCl|sérum physiologique|soluté|transfusion|vaccin\w*|anatoxine|immunothérapie|chimiothérapie|antiviral|antifongique|antiémétique|laxatif|neuroleptique|antipsychotique|benzodiazépine|anticonvulsivant|antiépileptique|antidépresseur|anxiolytique|substitution|supplémentation|vasopresseur|inotrope|bronchodilatateur|aérosol|nébulisation|immunosuppresseur|biothérapie|statine|atorvastatine|rosuvastatine|simvastatine|ézétimibe|plasmaphérèse|dialyse|hémodialyse|oxygénothérapie|VNI|ventilation"""
TERM=re.compile(r"(?<![\w-])("+MOL.replace('\n','')+r")(?![\w])",re.I)
DOSE=re.compile(r"\d+([,.]\d+)?\s?(?:(?:à|-|–)\s?\d+([,.]\d+)?\s?)?(mg|µg|mcg|g|ml|mL|l/min|L/min|UI|U|mmol|mEq|gouttes|kJ|kcal|ml/h|unités?|comprimés?|bouffées|puffs?|j|jours|semaines|cp)(?![a-zA-Zé])(?!\s?/\s?(?:l|dl|L)\b)",re.I)
SAT=re.compile(r"SpO2|saturation|FiO2|\d+\s?l/min|\d+\s?%",re.I)
SENT=re.compile(r"(?<=[.;!?])\s+")
def fields(i):
    c=i['correction']
    for o in i.get('options',[]):
        role = 'option_vraie' if (o.get('vrai') is True or o.get('lettre')==i.get('correct')) else 'option_fausse'
        yield 'option '+o['lettre'], role, o['texte']
    for k in ['reponse','pourquoi_juste','mecanisme','piege','conduite_suisse','plus_fausse','lecture_examen']:
        if c.get(k): yield k, 'explication', c[k]
    for l,t in (c.get('pourquoi_pas') or {}).items(): yield 'pourquoi_pas '+l,'rejet',t
    for n,r in enumerate(i.get('rappels') or []):
        for k in ['survol','fenetre']: yield f'R{n+1} {k}','rappel',r[k]
    lm=i.get('long_menu')
    if lm: yield 'long_menu','option_vraie',lm['reponse_attendue']
def scan(it):
    rows=[]
    for i in it:
        for f,role,t in fields(i):
            for s in SENT.split(t):
                ts=set(m.group(1).lower() for m in TERM.finditer(s))
                if not ts: continue
                for m in TERM.finditer(s):
                    w=s[max(0,m.start()-40):m.end()+90]
                    t=m.group(1).lower()
                    ok=bool(DOSE.search(w)) or (t in ('oxygène','o2','oxygénothérapie') and bool(SAT.search(w)))
                    rows.append(dict(id=i['id'],champ=f,role=role,termes=t,dose=ok,phrase=s.strip()))
    return rows
OUT='/tmp/l8/inv_raw.json'
if __name__=='__main__':
    it=load(); rows=scan(it)
    print(len(rows), 'mentions;', sum(r['dose'] for r in rows),'avec dose')
    print(collections.Counter((r['role'],r['dose']) for r in rows))
    json.dump(rows,open(OUT,'w'),ensure_ascii=False,indent=0)
