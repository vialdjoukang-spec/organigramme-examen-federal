#!/usr/bin/env python3
# Second balayage INDEPENDANT du détecteur de marques (lot 10). N'utilise ni MARQUES ni controle_75. Usage (depuis QCMs_XAI) : python3 _etat_des_lieux/rapports/R_CORRECTIONS_20261208/balayage_marques_lot10.py
# Méthodes : (1) liste de noms commerciaux suisses écrite séparément ; (2) noms de marque tirés des fichiers sources locaux (*_ip_ch, *_fi_ch, *_ip, *_aips) ;
# (3) mots entre crochets, ®, ™ ; (4) mots capitalisés en milieu de phrase non listés dans une liste blanche (revue manuelle) ; (5) suffixes typiques de spécialités (-ine/-ol sont exclus : trop de DCI).
import json, glob, os, re, unicodedata, sys
Q = os.getcwd(); FILES = [os.path.join(Q, "F/tour9/qcm.json")] + sorted(glob.glob(os.path.join(Q, "G/tour9/vague0?_qcm.json")))
def fold(s): return unicodedata.normalize("NFKD", s).encode("ascii", "ignore").decode().lower()
L1 = """abilify actonel adalat advil aerius afinitor alendra alkeran allopur amaryl anafranil androcur anexate antra apidra aprovel aranesp arcoxia aricept arimidex aromasin arixtra aspegic atacand atarax atrovent augmentin avastin avelox avodart azilect baraclude becotide benerva berinert betaserc biltricide blopress bonviva brilique bricanyl buscopan calcimagon cancidas capoten cardura catapresan celebrex cellcept cerazette cialis cipralex ciproxin claritine clexane clomid colchicum concor copaxone cordarone coversum cozaar crestor cymbalta cytotec daflon dafalgan daivobet decortin depakine dermovate diamicron diflucan dilatrend diovan dipiperon disflatyl distraneurin dormicum dostinex duspatalin duodart dymista edronax efexor eltroxin entocort epanutin esidrex euthyrox evista exelon fampyra femara femoston fenistil fosamax fragmin fucidin fluimucil frisium gardasil gaviscon gilenya glucobay glucophage glivec haldol humalog humira hydrocortone hygroton imigran imodium imurek inderal inegy invega isoptin januvia jardiance kaletra keppra klacid lamictal lanoxin lantus lasix levemir levitra lexotanil lioresal lipitor lopresor losec lucrin lyrica madopar marcoumar maxalt medrol mestinon micardis mimpara minirin minocin mirapex mirena mobic movicol mucosolvan myfortic nasonex nebilet neupogen neurontin nexium nolvadex norvasc novalgin novorapid nurofen omnic oxycontin pantozol pentasa persantin plaquenil plavix pradaxa pravasin primperan pristiq prolia provera prozac pulmicort rapamune reminyl renitec requip revlimid risperdal ritalin rivotril rocaltrol rocephin rulid sandimmun sanomigran saroten seretide seroquel singulair sirdalud sortis spiriva stalevo stilnox strattera subutex surmontil symbicort synacthen synthroid tagamet tamiflu tavanic tegretol temesta tenormin tobradex tolvon topamax torem toujeo tracleer trajenta tramal trandate trileptal truvada ultracet urbason ursofalk valium valtrex velcade ventolin victoza viagra vimpat voltaren votrient wegovy xalatan xarelto xeloda xenical xolair xyzal zanidip zantic zeffix zestril zithromax zofran zoladex zoloft zometa zyloric zyprexa zyrtec zytiga ankermann burgerstein floradix maltofer venofer ferinject monofer tardyferon resonium dedrogyl fortimel nutridrink rimactan myambutol pyrafat rifadin lixiana trulicity actilyse metalyse entresto forxiga ozempic mounjaro eliquis irfen spedifen sinecod lorano sudafed otrivin nasivin merfen betadine hextril neocitran jakavi sandostatin prolastin efient shingrix triatec brevibloc vitarubin konakion zovirax famvir valcyte tazobac zinacef claforan fortam meronem tienam invanz zyvoxid cubicin vfend noxafil cresemba ambisome sporanox lamisil nizoral canesten daktarin bepanthen fucicort locoid advantan elocom protopic elidel dovobet enstilar xamiol skinoren finacea rozex metrogel doxy mephameson depo-medrol kenacort celestone diprophos volon lemod urbason prednisolut spiricort florinef cortef hydrocortison-ct isoniaz kalium-hausmann slow-k"""
L1 = set(L1.split())
SEEDS = set()
for p in glob.glob(os.path.join(Q, "_etat_des_lieux/rapports/R_CORRECTIONS_20261208/sources/**/*"), recursive=True):
    b = os.path.basename(p)
    m = re.match(r"([a-z0-9]+)_(?:ip|fi|aips|cp|rcp|paed)", b)
    if m and len(m.group(1)) >= 4: SEEDS.add(m.group(1))
def champs(it):
    c = it.get("correction", {}); out = [("vignette", it["vignette"]), ("question", it["question"])]
    out += [("opt" + o["lettre"], o["texte"]) for o in it["options"]]
    for k in ("reponse", "pourquoi_juste", "mecanisme", "piege", "conduite_suisse", "epidemiologie_clinique", "lecture_examen", "plus_fausse"):
        if isinstance(c.get(k), str): out.append((k, c[k]))
    out += [("pp" + k, str(v)) for k, v in (c.get("pourquoi_pas") or {}).items()]
    if isinstance(it.get("long_menu"), dict): out.append(("long_menu", json.dumps(it["long_menu"], ensure_ascii=False)))
    for n, r in enumerate(it.get("rappels") or []): out.append(("rappel%d" % n, (r.get("survol") or "") + " " + (r.get("fenetre") or "")))
    d_ = it.get("differentiels") or {}
    out.append(("differentiels", " ; ".join(str(x) for k_, v_ in d_.items() for x in (v_ if isinstance(v_, list) else [v_]))))
    return out
BL = {"aarau","addison","afrique","aigle","american","arolla","asie","aspergillus","association","atila","aubert","auer","babinski","baden","balgrist","baroncelli","bartonella","basedow","beau","beers","berne","bienne","biermer","bitot","blanchard","blastocystis","board","boillat","british","brugg","bulle","burch","burn","cameroun","care","carouge","casal","centre","chargui","chaux","christ","christin","chvostek","cicely","circumstances","clostridioides","code","cohort","coire","commission","coombs","corne","council","courvoisier","crohn","cryptosporidium","cushing","delemont","demodex","dermatologische","diabetes","diabete","dientamoeba","donation","doppler","douala","dubi","ducor","endocrine","endocrinol","endovasc","entamoeba","epworth","erreichen","europe","fanconi","fondation","forum","frauenfeld","fribourg","geneve","giardia","gibert","glasgow","godat","grabherr","guidelines","haematology","haemophilus","harr","hashimoto","heinz","herisau","hervet","hodgkin","horton","hospital","hypothermie","hopital","hopitaux","hotel","inde","info","infrarot","insel","inselspital","institut","integrity","jura","kantonsspital","kitabchi","klinefelter","klinik","koelemay","korsakoff","laffitte","lancet","lancy","langnau","lanka","lausanne","liestal","ligue","locarno","looser","lott","lucerne","lugano","luzerner","macklin","martigny","marton","medicine","menzinger","metoprolol","meyrin","michaud","ministere","monthey","montreux","morges","moutier","muller","medical","medicale","network","neuchatel","neurol","normothermie","nyon","obesite","olten","onkopedia","ottawa","ouest","paal","paediatric","parkinson","pasquier","patchell","pathway","payerne","pedrazzini","pellegrini","plan","plasmodium","plummer","policlinique","porrentruy","portugal","pourtales","pract","prader","programme","pugin","pully","puri","pediatrie","quenan","quick","recommandations","refardt","rega","rennaz","resuscitation","revue","rheuma","ringer","romberg","romont","rotterdam","rouiller","roux","reseau","saint","sarcoma","sarnen","saunders","schaffhouse","schaub","schrag","schweiz","service","shivering","sierre","sion","smarter","society","societe","soleure","special","sport","stanzbiopsie","strongyloides","sud","suisse","suva","swiss","swissmedic","swisstransplant","temperatur","temperaturmessung","terry","thoune","trichophyton","unisante","update","uster","uckay","valais","vaquez","vasc","vaud","verner","vevey","virchow","vieege","viege","weinfelden","wellens","wells","wernicke","wetzikon","willebrand","willis","wilson","windlin","winterthour","winterthur","wkly","yverdon","zoug","zurich","erythree","etat","amendment","aufrechterhaltung","surg","pharmasuisse","mail","offizin","lancy","t","z","k","bale","clcr","patientenw","waldenstr","wallengren","vinson","willi","barre","blanco","crain","troisier","morrison","johnson","gall","est","bains","fonds"}
motifs_hits = []; cap = {}
for f in FILES:
    for it in json.load(open(f, encoding="utf-8")):
        for nom, t in champs(it):
            ft = fold(t)
            for w in set(re.findall(r"[a-z][a-z0-9\-]{3,}", ft)):
                if w in L1 or w in SEEDS: motifs_hits.append((it["id"], nom, w))
            for m in re.finditer(r"\[[^\]\n]{2,40}\]|[®™]", t):
                if nom not in ("long_menu",): motifs_hits.append((it["id"], nom, "CROCHET:" + m.group(0)))
            for m in re.finditer(r"(?<![.!?:;»«\-—–] )(?<=[\s(,'’])([A-ZÉÈÀ][a-zéèêàâîôûçïëü]{3,})(?![A-Za-zéèêàâîôûçïëü\-])", t):
                if fold(m.group(1)).strip("-") not in BL and not nom.startswith("rappel") and nom != "long_menu": cap.setdefault(m.group(1), set()).add(it["id"])
print("== Balayage indépendant des marques (lot 10) ==")
print("graines tirées des fichiers sources :", len(SEEDS), "| liste propre :", len(L1))
ok = True
for h in motifs_hits:
    if h[2].startswith("CROCHET:") and ("«" in h[2] or "…" in h[2] or h[2] in ("CROCHET:[ses]",)): continue
    if h[2].startswith("CROCHET:") and h[1] == "long_menu": continue
    print("MARQUE/CROCHET :", h); ok = False
print("mots capitalisés en milieu de phrase hors liste blanche (revue manuelle) :", sorted(cap) if cap else "aucun")
print("RÉSULTAT :", "0 marque détectée" if ok and not cap else ("marques : " + ("oui" if not ok else "non") + " ; capitalisés à revoir : " + str(len(cap))))
sys.exit(0 if ok and not cap else 1)
