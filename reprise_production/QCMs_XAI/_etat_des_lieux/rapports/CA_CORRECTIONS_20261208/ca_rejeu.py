# Contre-audit mécanique rejoué (n'utilise aucun chiffre du rapport sans le recalculer).
import json, hashlib, subprocess, sys, re, os
sys.path.insert(0, '.'); sys.path.insert(0, '_outils')
from _outils.controle_autodesignation import verifier_items
import controle_75 as C
R = '_etat_des_lieux/rapports/R_CORRECTIONS_20261208'; CA = '_etat_des_lieux/rapports/CA_CORRECTIONS_20261208'
sh = lambda b: hashlib.sha256(b).hexdigest(); si = lambda it: sh(json.dumps(it, sort_keys=True, ensure_ascii=False).encode())
out = []; ko = []
def ok(c, m): out.append(('OK ' if c else 'KO ') + m); (None if c else ko.append(m))
rap = json.load(open(R + '/rapport.json')); out.append('sha rapport.json = ' + sh(open(R + '/rapport.json', 'rb').read()))
# 1. intégrité
for f, s in rap['fichiers_apres'].items(): ok(sh(open(f, 'rb').read()) == s, f'sha {f}')
bk = {'F/tour9/qcm.json': 'F/tour9/avant_corrections_20261208_qcm.json', 'G/tour9/vague03_qcm.json': 'G/tour9/avant_corrections_20261208_vague03.json'}
decl = {c['id'] for c in rap['corrections'] if c['champ'] != 'aucun'}
for f, b in bk.items():
    ok(sh(open(b, 'rb').read()) == rap['fichiers_avant'][f], f'sauvegarde {b} = état avant')
    A, B = json.load(open(b)), json.load(open(f))
    ok([i['id'] for i in A] == [i['id'] for i in B], f'{f} ids et ordre inchangés ({len(B)})')
    chg = {x['id'] for x, y in zip(A, B) if x != y}
    ok(chg <= decl, f'{f} modifs non déclarées : {sorted(chg - decl)}')
    for x, y in zip(A, B):
        if x['id'] in chg:
            ok(x['correct'] == y['correct'], f"{x['id']} lettre clé inchangée ({y['correct']})")
            ok(si(y) == rap['sha_items'][y['id']], f"{y['id']} sha item")
            ok(x['caracteristiques'] == y['caracteristiques'] and x['ssp'] == y['ssp'], f"{y['id']} ssp/caractéristiques intacts")
ok(not [c for c in decl if c not in rap['sha_items']], 'toute correction déclarée est présente')
# 2. conformité rejouée
listes = json.load(open('_referentiels/longmenu_listes.json', encoding='utf-8'))
def erreurs(items):
    e = []
    C.valider_schema(items, e)
    for it in items:
        C.coherence(it, e, listes)
        for n in C.UNIVERSELS:
            if not C.CHK[n](it): e.append(f"{it['id']} universelle {n}")
        for n in it.get('caracteristiques', []):
            g = C.CHK.get(n)
            if n not in C.PROCESSUS and not (g and g(it)): e.append(f"{it['id']} déclare {n}")
    return set(re.sub(r'(schéma : [^:]+ :).*', r'\1', x) for x in e)  # type d'erreur, sans le contenu cité
for f, b in list(bk.items()) + [('G/tour10/vague05_qcm.json', None)]:
    d = json.load(open(f)); h = verifier_items(d); ok(not h, f'{f} verifier_items hits={len(h) if h else 0}')
    if b:
        new = erreurs(d) - erreurs(json.load(open(b))); ok(not new, f'{f} controle_75 : nouvelles erreurs {sorted(new)[:3]}')
    else:
        e = [x for x in erreurs(d) if not (x.endswith('schéma : id :') or x.endswith('schéma : correction :') or 'AVERTISSEMENT' in x)]  # id GT* et credit/credit_url : erreurs kit connues; ok(not e, f'{f} controle_75 hors erreurs kit connues : {e[:3]}')
    sel = [i for i in d if (i['id'] in decl or f.startswith('G/tour10')) and i['format'] == 'A']
    nl = 0
    for it in sel:
        L = {o['lettre']: len(o['texte']) for o in it['options']}; k = it['correct']; o2 = max(v for l, v in L.items() if l != k)
        ok(L[k] / o2 <= 1.15, f"{it['id']} ratio clé/2e {L[k]/o2:.3f}"); nl += L[k] > o2
    A = [i for i in d if i['format'] == 'A']
    nla = sum(1 for it in A if (lambda L, k: L[k] > max(v for l, v in L.items() if l != k))({o['lettre']: len(o['texte']) for o in it['options']}, it['correct']))
    ok(nla / len(A) <= 0.25, f'{f} clé strictement la plus longue {nla}/{len(A)}')
# anti-clone rejoué
tmp = CA + '/_sel_corrections.json'
json.dump([i for f in bk for i in json.load(open(f)) if i['id'] in decl], open(tmp, 'w'), ensure_ascii=False)
for f, o in [(tmp, CA + '/anti_clone_corrections.json'), ('G/tour10/vague05_qcm.json', CA + '/anti_clone_G10V05.json')]:
    rc = subprocess.run(['python3', '_outils/essaim/anti_clone.py', f, '--out', o, '--quiet']).returncode
    r = json.load(open(o))
    for it in r['fichiers'][0]['items']:
        v = it['voisins'][0]
        if it['id'] in decl or it['id'] == 'GT10-085' or it['niveau'] != 'OK':
            ok(it['niveau'] != 'BLOQUANT', f"anti_clone {it['id']} {it['niveau']} max {v['score']} ({v['id']})")
    ok(rc == 0, f'anti_clone rc={rc} {os.path.basename(f)}')
# 3. fond : passages sources cités présents mot pour mot
S = R + '/sources/'
norm = lambda t: re.sub(r'\s+', ' ', t.replace('\u00ad', '').replace('­', ''))
for fic, frag in [('aips_ferinject.txt', '20 mg de fer/kg de poids corporel (administration en perfusion i.v.)'), ('aips_ferinject.txt', "séparées par un intervalle d'au moins une semaine"),
                  ('aips_ferinject.txt', '1500 mg'), ('aips_ferinject.txt', "poids corporel de la femme avant le début de la grossesse"),
                  ('sggg77.txt', 'perfusion courte de 15 à 30 minutes à une posologie de 1000mg'), ('sggg77.txt', 'Intolérance aux préparations orales'),
                  ('onko_mgus.txt', 'nach 6 Monaten'), ('onko_mgus.txt', 'keine regelmäßigen Kontrollen'), ('onko_mgus.txt', 'Stand'),
                  ('rcog_icp_2022.txt', 'planned birth at'), ('rcog_icp_2022.txt', 'Do not routinely offer ursodeoxycholic acid'),
                  ('luks_cholestase.txt', 'Empfehlung zur Geburtseinleitung ab 37 + 0 SSW'), ('luks_cholestase.txt', '500 mg 2x2 Tabletten'),
                  ('ksw_cholestase.txt', 'ab 37. SSW')]:
    ok(norm(frag) in norm(open(S + fic, encoding='utf-8').read()), f'source {fic} : « {frag} »')
os.remove(tmp)
out.append(f'BILAN : {len(ko)} écart(s)')
open(CA + '/ca_meca.txt', 'w').write('\n'.join(out) + '\n'); print('\n'.join(out))
