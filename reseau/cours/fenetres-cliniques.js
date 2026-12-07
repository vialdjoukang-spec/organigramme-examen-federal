/* fenetres-cliniques.js — Comité 3 : Moteur de Fenêtres d'Extension Substantielle à Onglets Symétriques (#17–#20)
 * 100 % rétro-compatible avec les fiches 14 points de lecteur.html (Claude).
 * Zéro régression visuelle (/obsession) : Atkinson Hyperlegible Next, fonds clairs, variables CSS originelles.
 * Jamais de SVG pour les images médicales : superpositions CSS/HTML 2px dashed #b00020.
 */
(function (root, factory) {
  const api = factory();
  if (typeof module !== "undefined" && module.exports) {
    module.exports = api;
  }
  if (root && typeof root === "object") {
    root.FenetresCliniques = api;
  }
})(typeof window !== "undefined" ? window : globalThis, function () {
  "use strict";

  const VERSION = "1.1.0";
  const COULEUR_ANNOTATION = "#b00020";

  let _imagerieIndex = null;
  let _imageriePromise = null;

  function setImagerieIndex(idx) {
    _imagerieIndex = idx && typeof idx === "object" ? idx : null;
    return _imagerieIndex;
  }

  function getImagerieIndex() {
    return _imagerieIndex;
  }

  function chargerImagerieIndex(url) {
    if (_imagerieIndex) return Promise.resolve(_imagerieIndex);
    if (_imageriePromise) return _imageriePromise;
    if (typeof fetch !== "function") return Promise.resolve(null);
    const targetUrl = url || "imagerie_ssp_index.json";
    _imageriePromise = fetch(targetUrl)
      .then(function (r) {
        if (!r || !r.ok) return null;
        return r.json();
      })
      .then(function (data) {
        if (data && typeof data === "object" && data.ssp) {
          _imagerieIndex = data;
          return _imagerieIndex;
        }
        return null;
      })
      .catch(function () {
        return null;
      });
    return _imageriePromise;
  }

  const STOPWORDS_FR = new Set([
    "avec", "sans", "pour", "dans", "chez", "plus", "sous", "entre",
    "aigu", "aigue", "chronique", "syndrome", "maladie", "trouble", "phase"
  ]);

  function tokenizeDiag(text) {
    return normText(text)
      .replace(/[^a-z0-9]+/g, " ")
      .split(/\s+/)
      .filter(function (w) { return w.length >= 4 && !STOPWORDS_FR.has(w); });
  }

  function scoreImagerieMatch(textHaystack, diagTokens, diagNorm, hasUrl, hasReperes, isExactPair, hasNormUrl) {
    const hay = normText(textHaystack);
    let score = 0;
    if (diagNorm && diagNorm.length >= 5 && hay.includes(diagNorm)) score += 30;
    for (const tok of diagTokens) {
      if (hay.includes(tok)) score += 10;
    }
    if (hasUrl) score += 8;
    if (hasReperes) score += 6;
    if (isExactPair) score += 4;
    if (hasNormUrl) score += 3;
    return score;
  }

  function getSspImagerieEntry(d) {
    if (!_imagerieIndex || !_imagerieIndex.ssp) return null;
    const code = String((d && d.meta && d.meta.code_profiles) || "").trim();
    if (!code) return null;
    return _imagerieIndex.ssp[code] || null;
  }

  function selectBestLesionForFiche(d) {
    const entry = getSspImagerieEntry(d);
    const list = (entry && entry.lesions_ippa) || [];
    if (!list.length) return null;
    const titreDiag = String((d && d.meta && d.meta.titre) || "").split(" — ")[0].trim();
    const diagNorm = normText(titreDiag);
    const diagTokens = tokenizeDiag(titreDiag);
    let best = list[0];
    let bestScore = -1;
    for (const item of list) {
      const hay = (item.titre || "") + " " + ((item.diagnostics || []).join(" "));
      const sc = scoreImagerieMatch(hay, diagTokens, diagNorm, Boolean(item.url), false, false, false);
      if (sc > bestScore) {
        bestScore = sc;
        best = item;
      }
    }
    return best;
  }

  function selectRankedPairsForFiche(d) {
    const entry = getSspImagerieEntry(d);
    const list = (entry && entry.paires_imagerie) || [];
    if (!list.length) return [];
    const titreDiag = String((d && d.meta && d.meta.titre) || "").split(" — ")[0].trim();
    const diagNorm = normText(titreDiag);
    const diagTokens = tokenizeDiag(titreDiag);
    return list
      .map(function (pair, idx) {
        const patho = pair.patho || {};
        const norm = pair.normal || {};
        const hay = (patho.titre || "") + " " + ((patho.diagnostics || []).join(" ")) + " " + (pair.modalite || "");
        const sc = scoreImagerieMatch(
          hay,
          diagTokens,
          diagNorm,
          Boolean(patho.url),
          Boolean(pair.reperes && pair.reperes.length),
          pair.type_pair === "exact_pair_id",
          Boolean(norm.url)
        );
        return { pair: pair, score: sc, idx: idx };
      })
      .sort(function (a, b) {
        if (b.score !== a.score) return b.score - a.score;
        return a.idx - b.idx;
      })
      .map(function (x) { return x.pair; });
  }

  function pairToEntrainementVisuel(pair, fallbackTitre) {
    const norm = (pair && pair.normal) || {};
    const patho = (pair && pair.patho) || {};
    const reps = Array.isArray(pair && pair.reperes) ? pair.reperes : [];
    const lect = Array.isArray(pair && pair.lecture_guidee) && pair.lecture_guidee.length
      ? pair.lecture_guidee
      : [
          "1. Vérifier la qualité technique et la symétrie globale par rapport au cliché normal.",
          "2. Identifier le signe direct principal puis les signes indirects / complications.",
          "3. Confronter l'image à la probabilité clinique pré-test avant de décider la suite."
        ];
    const diagAttendu =
      (Array.isArray(patho.diagnostics) && patho.diagnostics.length
        ? patho.diagnostics.join(" · ")
        : patho.titre) || fallbackTitre || "Corrélation radio-clinique";

    return {
      couleur_annotation: COULEUR_ANNOTATION,
      pair_id: pair.pair_id || pair.id || "",
      modalite_cliche: pair.modalite || "Imagerie",
      cliche_normal: {
        src: norm.url || "",
        local_ref: norm.local_ref || "",
        titre: norm.titre || "Cliché normal de référence",
        legende: norm.legende || "Référence anatomique saine à comparer point par point avant toute conclusion.",
        source: norm.source || "Banque normale Comité 4"
      },
      cliche_pathologique_brut: {
        src: patho.url || "",
        local_ref: patho.local_ref || "",
        titre: patho.titre || "Cliché pathologique — observation libre",
        legende_neutre: "Observer d'abord systématiquement sans annotation puis cliquer sur « Observer puis voir l'annotation ».",
        source: patho.source || "Banque imagerie Comité 4"
      },
      cliche_pathologique_annote: {
        reperes: reps
      },
      lecture_guidee: lect,
      diagnostic_attendu: diagAttendu
    };
  }

  function enrichirIPPAAvecIndex(ippa, d) {
    const lesion = selectBestLesionForFiche(d);
    if (!lesion || !ippa || !ippa.onglets) return ippa;
    const ongs = ippa.onglets;
    // Ne pas écraser une URL de lésion déjà renseignée dans la fiche
    for (const k of Object.keys(ongs)) {
      if (ongs[k] && ongs[k].image_lesion && ongs[k].image_lesion.src) return ippa;
    }
    let targetKey = lesion.temps_ippa === "manoeuvres_speciales" ? "manoeuvres_speciales" : "inspection";
    if (!ongs[targetKey] || ongs[targetKey].non_discriminant) {
      if (ongs.inspection && !ongs.inspection.non_discriminant) {
        targetKey = "inspection";
      } else {
        ongs[targetKey] = Object.assign(
          {
            titre_onglet: targetKey === "manoeuvres_speciales" ? "5. Manœuvres spéciales" : "1. Inspection",
            non_discriminant: false,
            positionnement_patient: "Positionnement adapté et exposition respectueuse pour l'observation de la lésion.",
            geste_semiologique: "Observation systématique de la lésion clinique et comparaison bilatérale.",
            signes_positifs: [{ signe: lesion.titre }],
            signes_negatifs: [{ signe: "Absence de signe de gravité locale ou de surinfection." }],
            pieges: ["Toujours corréler l'aspect visuel à l'anamnèse complète."]
          },
          ongs[targetKey] || {},
          { non_discriminant: false }
        );
      }
    }
    ongs[targetKey].image_lesion = {
      src: lesion.url || "",
      local_ref: lesion.local_ref || "",
      comite4_id: lesion.id || "",
      legende: lesion.titre || "Photographie clinique de la lésion",
      repere: (lesion.diagnostics || []).slice(0, 2).join(" · "),
      source: lesion.source || lesion.licence || "Banque Comité 4"
    };
    return ippa;
  }

  function enrichirExplorationsAvecIndex(explorations, d) {
    const rankedPairs = selectRankedPairsForFiche(d);
    if (!rankedPairs.length || !explorations) return explorations;
    const modalites = Array.isArray(explorations.fenetres_modalites) ? explorations.fenetres_modalites : [];
    explorations.fenetres_modalites = modalites;

    let imgMod = modalites.find(function (m) { return m.type_modalite === "imagerie"; });
    const fallbackTitre = String((d && d.meta && d.meta.titre) || "Corrélation radio-clinique");

    if (!imgMod) {
      imgMod = {
        id: "synth-imagerie",
        titre: "Imagerie & Morphologie comparée",
        type_modalite: "imagerie",
        mots_cles: ["radiographie", "scanner", "CT", "IRM", "échographie", "imagerie", "endoscopie"],
        imagerie: {
          indication_hierarchie: "Choix guidé par la hiérarchie 1re intention → Gold standard → 2e/3e intention (Smarter Medicine CH).",
          technique_semiologie: "Lecture systématique plan par plan en comparant systématiquement au cliché normal de référence.",
          syndromes_radiologiques: [
            {
              syndrome: "Orientation morphologique du SSP",
              signes: "Identifier les signes directs puis indirects en corrélation avec l'anamnèse et le status.",
              etiologies: fallbackTitre
            }
          ],
          entrainement_visuel_compare: {}
        }
      };
      modalites.push(imgMod);
    }

    imgMod.imagerie = imgMod.imagerie || {};
    const evExist = imgMod.imagerie.entrainement_visuel_compare || {};
    const hasExistingSrc = Boolean(evExist.cliche_pathologique_brut && evExist.cliche_pathologique_brut.src);

    if (!hasExistingSrc) {
      const generatedEv = pairToEntrainementVisuel(rankedPairs[0], fallbackTitre);
      // Conserver d'éventuels repères natifs si la paire choisie n'en a pas
      if (
        (!generatedEv.cliche_pathologique_annote.reperes || !generatedEv.cliche_pathologique_annote.reperes.length) &&
        evExist.cliche_pathologique_annote &&
        Array.isArray(evExist.cliche_pathologique_annote.reperes) &&
        evExist.cliche_pathologique_annote.reperes.length &&
        explorations._source === "natif"
      ) {
        generatedEv.cliche_pathologique_annote.reperes = evExist.cliche_pathologique_annote.reperes;
      }
      imgMod.imagerie.entrainement_visuel_compare = generatedEv;
    }

    imgMod.imagerie.paires_disponibles = rankedPairs.slice(0, 15);
    return explorations;
  }

  const IPPA_ORDRE = [
    { cle: "inspection", label: "1. Inspection" },
    { cle: "palpation", label: "2. Palpation" },
    { cle: "percussion", label: "3. Percussion" },
    { cle: "auscultation", label: "4. Auscultation" },
    { cle: "manoeuvres_speciales", label: "5. Manœuvres spéciales" }
  ];

  const MODALITE_TABS = {
    fonctionnel: [
      "1. Indication & Hiérarchie",
      "2. Technologie & Principe",
      "3. Tracé normal & Sémiologie",
      "4. Anomalies, Courbes & Syndromes"
    ],
    biologie: [
      "1. Indication & Pré-analytique",
      "2. Technique & Seuils suisses",
      "3. Tableau des Syndromes biologiques"
    ],
    imagerie: [
      "1. Indication & Hiérarchie",
      "2. Technique & Sémiologie",
      "3. Syndromes radiologiques",
      "4. Entraînement Visuel Comparé"
    ]
  };

  const PEC_TABS = [
    "1. Filière & Buts majeurs",
    "2. Mesures générales & Pharma CH",
    "3. Non-Pharma, Social & Droit CH",
    "4. Surveillance Clinique+Bio & Escalade",
    "5. Critères & Checklist de Sortie CH"
  ];

  function esc(s) {
    return String(s ?? "").replace(/[&<>"]/g, function (c) {
      return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" }[c];
    });
  }

  function normText(s) {
    return String(s || "")
      .toLowerCase()
      .normalize("NFD")
      .replace(/[\u0300-\u036f]/g, "");
  }

  function splitSentences(paras) {
    const out = [];
    for (const p of paras || []) {
      const parts = String(p || "")
        .split(/(?<=[.!?»])\s+(?=[A-ZÉÈÊËÀÂÎÏÔÙÛÇ«0-9])/)
        .map((x) => x.trim())
        .filter(Boolean);
      out.push(...parts);
    }
    return out;
  }

  function findSection(d, points, keywords) {
    const secs = (d && d.sections) || [];
    for (const pt of points || []) {
      const s = secs.find((x) => Number(x.point) === pt);
      if (s) return s;
    }
    if (keywords && keywords.length) {
      for (const s of secs) {
        const t = normText(s.titre);
        if (keywords.some((k) => t.includes(k))) return s;
      }
    }
    return null;
  }

  /* =========================================================================
   * 1. NORMALISATION & SYNTHÈSE RÉTRO-COMPATIBLE (NATIF vs 14 POINTS)
   * ========================================================================= */

  function synthetiserAnamnese(d) {
    const natif = d && d.fenetres_cliniques && d.fenetres_cliniques.anamnese_syndromes;
    if (natif && typeof natif === "object") {
      return Object.assign({ _source: "natif" }, natif);
    }

    const s4 = findSection(d, [4], ["anamnese", "clinique"]);
    const s6 = findSection(d, [6], ["drapeau", "urgence"]);
    const s5 = findSection(d, [5], ["examen physique", "status"]);
    const s7 = findSection(d, [7], ["diagnostic positif"]);
    const s8 = findSection(d, [8], ["diagnostic differentiel"]);

    const whys4 = ((d && d.infobulles_why) || []).filter((w) => Number(w.section) === (s4 ? Number(s4.point) : 4));
    const sentences4 = splitSentences((s4 && s4.paragraphes) || []);
    const questionsDetectees = [];
    for (const sent of sentences4) {
      const m = sent.match(/«[^»]+\?\s*»/g);
      if (m) questionsDetectees.push(...m);
    }
    for (const tab of (d && d.tableaux_cliniques) || []) {
      for (const row of tab.lignes || []) {
        for (const cell of row || []) {
          const m = String(cell || "").match(/«[^»]+\?\s*»/g);
          if (m) {
            for (const q of m) {
              if (!questionsDetectees.includes(q)) questionsDetectees.push(q);
            }
          }
        }
      }
    }

    const triplets = [];
    whys4.forEach(function (w, idx) {
      const terme = String(w.terme || "").replace(/^Terme\s*/i, "").trim();
      const q =
        questionsDetectees[idx] ||
        `« Pouvez-vous me décrire si vous ressentez ou avez remarqué : ${terme.toLowerCase()} ? »`;
      triplets.push({
        id: "synth-why-" + idx,
        categorie: "plainte_actuelle",
        signe: terme,
        mecanisme: w.explication || "Signe sémiologique ciblé extrait de la section Anamnèse.",
        valeur_semiologique: "Élément sémiologique discriminant de la fiche SSP.",
        piege: "Ne pas formuler en jargon médical brut face au patient en station ECOS.",
        question_patient: q,
        justification: "Oriente l'hypothèse diagnostique principale et affine le tri clinique.",
        presentation: "typique"
      });
    });

    if (!triplets.length && s4) {
      ((s4.points_cles || []).length ? s4.points_cles : sentences4.slice(0, 4)).slice(0, 5).forEach(function (item, idx) {
        const qMatch = String(item).match(/«[^»]+\?\s*»/);
        const label = String(item).split(/[:.—]/)[0].trim().slice(0, 65) || "Symptôme clé " + (idx + 1);
        triplets.push({
          id: "synth-s4-" + idx,
          categorie: "plainte_actuelle",
          signe: label,
          mecanisme: String(item),
          valeur_semiologique: "Issu de l'anamnèse orientée (Section 4).",
          piege: "Toujours préciser le début, l'évolution, les facteurs aggravants/calmants (OPQRST).",
          question_patient: qMatch
            ? qMatch[0]
            : `« Pouvez-vous me préciser comment cela a commencé et ce qui aggrave ou soulage ce symptôme ? »`,
          justification: "Précise le profil sémiologique et guide le diagnostic différentiel.",
          presentation: "typique"
        });
      });
    }

    const drapeaux = [];
    if (s6) {
      const src = (s6.points_cles && s6.points_cles.length ? s6.points_cles : splitSentences(s6.paragraphes).slice(0, 4));
      src.slice(0, 5).forEach(function (line) {
        const clean = String(line).trim();
        const qMatch = clean.match(/«[^»]+\?\s*»/);
        drapeaux.push({
          signe: clean.split(/[:.—]/)[0].trim().slice(0, 80),
          question_patient: qMatch
            ? qMatch[0]
            : `« Avez-vous présenté récemment un signe d'alerte brutal (fièvre élevée, déficit neurologique, malaise, douleur brutale) ? »`,
          justification: clean,
          conduite_immediate: "Exclusion immédiate d'une urgence vitale avant poursuite du bilan ambulatoire."
        });
      });
    }

    const pos = [];
    if (s4 && s4.points_cles) pos.push(...s4.points_cles.slice(0, 3));
    if (s5 && s5.points_cles) pos.push(...s5.points_cles.slice(0, 3));
    const neg = s6 && s6.points_cles ? s6.points_cles.slice(0, 2).map((x) => "Absence de : " + x) : [];

    const titrePrincipal = String((d && d.meta && d.meta.titre) || "Hypothèse principale").split(" — ")[0];
    const hypotheses = [{ rang: 1, diagnostic: titrePrincipal, probabilite: "Hypothèse centrale", argument_cle: (s7 && s7.points_cles && s7.points_cles[0]) || "Convergence anamnèse + status." }];
    if (s8 && s8.points_cles && s8.points_cles.length) {
      s8.points_cles.slice(0, 3).forEach(function (dd, i) {
        hypotheses.push({ rang: i + 2, diagnostic: String(dd).slice(0, 120), probabilite: "Diagnostic différentiel", argument_cle: "À discriminer par les examens complémentaires." });
      });
    }

    return {
      _source: "synthese",
      cadre_plainte: "OPQRST / SOCRATES adapté au SSP",
      triplets_anamnese: triplets,
      drapeaux_rouges_vitaux: drapeaux,
      synthese_syndromes: [
        {
          nom_syndrome: "Synthèse syndromique — " + titrePrincipal,
          signes_positifs: pos.length ? pos : ["Voir éléments positifs de l'anamnèse (section 4) et du status (section 5)."],
          signes_negatifs_pertinents: neg.length ? neg : ["Absence de drapeau rouge vital immédiat (section 6)."],
          hypotheses_hierarchisees: hypotheses,
          note_transition_paraclinique: "Cette synthèse clôture l'examen clinique et oriente le bilan paraclinique hiérarchisé (Section 9)."
        }
      ]
    };
  }

  function synthetiserIPPA(d) {
    const natif = d && d.fenetres_cliniques && d.fenetres_cliniques.examen_physique_ippa;
    if (natif && natif.onglets) {
      const cloneNatif = JSON.parse(JSON.stringify(natif));
      cloneNatif._source = "natif";
      return enrichirIPPAAvecIndex(cloneNatif, d);
    }

    const s5 = findSection(d, [5], ["examen physique", "status"]);
    const items = [];
    if (s5) {
      items.push(...splitSentences(s5.paragraphes));
      for (const pc of s5.points_cles || []) {
        if (!items.includes(pc)) items.push(pc);
      }
    }

    const buckets = {
      inspection: [],
      palpation: [],
      percussion: [],
      auscultation: [],
      manoeuvres_speciales: []
    };

    const RE_MAP = {
      inspection: /\b(inspect|aspect|constante|parametre|vital|attitude|scoliose|deform|asymetr|erytheme|lesion|peau|cyanose|ictere|paleur|oedeme|detresse|respirat|marche|posture|cicatrice|tumefaction)\b/i,
      palpation: /\b(palp|douleur provoquee|defense|contracture|organomegalie|hepatomegalie|splenomegalie|adenopath|pouls|masse|crepitation|temperature|fremissement|choc de pointe|epanchement|sensibilite)\b/i,
      percussion: /\b(percuss|matite|tympanisme|sonorite|giordano|ebranlement|niveau liquidien|delimitation|fleche hepatique)\b/i,
      auscultation: /\b(auscult|souffle|murmure|vesiculaire|crepitant|sibilant|ronchi|frottement|bruit|hydro-aerique|b1|b2|galop|rythme|tachycard|bradycard)\b/i,
      manoeuvres_speciales: /\b(manoeuvre|test|signe de|lasegue|murphy|kernig|brudzinski|dix-hallpike|homans|wells|allen|phalen|tinel|reflexe|force|sensibilite|babinski|romberg|schober|patrick|faber|nerf|neurolog|orthoped|vestibul|fond d'oeil|otoscop|toucher)\b/i
    };

    for (const phrase of items) {
      const n = normText(phrase);
      let matched = false;
      for (const cle of ["manoeuvres_speciales", "auscultation", "percussion", "palpation", "inspection"]) {
        if (RE_MAP[cle].test(n)) {
          buckets[cle].push(phrase);
          matched = true;
          break;
        }
      }
      if (!matched && phrase.length > 15) {
        buckets.inspection.push(phrase);
      }
    }

    const onglets = {};
    const defaultsPos = {
      inspection: "Patient installé confortablement, exposition bilatérale symétrique et respectueuse, constantes vitales relevées d'emblée.",
      palpation: "Décubitus dorsal ou position adaptée à la région examinée, mains réchauffées, palpation douce puis profonde en surveillant le faciès.",
      percussion: "Patient assis ou en décubitus dorsal selon l'organe ciblé, percussion comparative bilatérale.",
      auscultation: "Patient assis ou en décubitus dorsal/latéral à 30–45°, environnement calme, stéthoscope appliqué directement sur la peau.",
      manoeuvres_speciales: "Positionnement reproductible ECOS avec explication préalable du geste au patient."
    };

    for (const { cle, label } of IPPA_ORDRE) {
      const arr = buckets[cle];
      if (!arr.length) {
        onglets[cle] = {
          titre_onglet: label,
          non_discriminant: true,
          motif_non_discriminant: "Temps sémiologique non discriminant pour cette fiche (synthèse automatique depuis Section 5 — aucun remplissage creux)."
        };
      } else {
        onglets[cle] = {
          titre_onglet: label,
          non_discriminant: false,
          positionnement_patient: defaultsPos[cle],
          geste_semiologique: arr[0],
          signes_positifs: arr.slice(0, 6).map((x) => ({ signe: x })),
          signes_negatifs: [{ signe: "Absence de signe de gravité ou de localisation controlatérale.", dd_elimine: "Exclut une atteinte multifocale ou compliquée." }],
          pieges: ["Toujours comparer de manière bilatérale et symétrique avant de conclure."]
        };
      }
    }

    return enrichirIPPAAvecIndex(
      {
        _source: "synthese",
        resume_synthetique: (s5 && s5.titre) || "Examen physique structuré IPPA + Manœuvres",
        onglets: onglets
      },
      d
    );
  }

  function synthetiserExplorations(d) {
    const natif = d && d.fenetres_cliniques && d.fenetres_cliniques.explorations_paracliniques;
    if (natif && typeof natif === "object") {
      const cloneNatif = JSON.parse(JSON.stringify(natif));
      cloneNatif._source = "natif";
      return enrichirExplorationsAvecIndex(cloneNatif, d);
    }

    const s9 = findSection(d, [9], ["examen", "complementaire", "paraclinique", "bilan"]);
    const sents = s9 ? splitSentences(s9.paragraphes) : [];
    const pcs = (s9 && s9.points_cles) || [];
    const allLines = [...pcs, ...sents];

    const prem = [];
    const gold = [];
    const alts = [];
    const retent = [];
    const compl = [];

    for (const line of allLines) {
      const n = normText(line);
      if (/\b(gold standard|etalon[- ]or|reference|certitude|confirme formellement)\b/.test(n)) {
        gold.push({ examen: line.slice(0, 95), critere_recherche: line });
      } else if (/\b(2e intention|3e intention|alternative|grossesse|allergie|insuffisance renale|contre-indiqu|instabilite)\b/.test(n)) {
        alts.push({ rang: /3e/.test(n) ? "3e_intention" : "2e_intention", examen: line.slice(0, 85), limitation_clinique: "Limitation clinique / contre-indication", critere_recherche: line });
      } else if (/\b(retentissement|organe cible|gravite|bilan d'extension|fonction renale|hepatique)\b/.test(n)) {
        retent.push({ examen: line.slice(0, 95), critere_recherche: line });
      } else if (/\b(complication|pre-therapeutique|etiologique)\b/.test(n)) {
        compl.push({ examen: line.slice(0, 95), critere_recherche: line });
      } else if (prem.length < 4 && line.length > 20) {
        prem.push({ examen: line.slice(0, 95), critere_recherche: line });
      }
    }

    const full9 = normText(allLines.join(" "));
    const modalites = [];

    if (/\b(ecg|electrocardiogram|eeg|enmg|emg|spirometr|efr|polysomnograph|audiometr|holter)\b/.test(full9)) {
      modalites.push({
        id: "synth-fonctionnel",
        titre: "Exploration fonctionnelle (ECG / EFR / EEG / ENMG)",
        type_modalite: "fonctionnel",
        mots_cles: ["ECG", "électrocardiogramme", "EEG", "ENMG", "spirométrie", "EFR"],
        fonctionnel: {
          indication_hierarchie: "Examen fonctionnel de 1re intention ou de caractérisation mentionné en Section 9.",
          technologie_principe: "Enregistrement non invasif d'un signal bioélectrique ou mécanique reproductible selon les standards suisses.",
          trace_normal_semiologie: "Vérifier calibration, artéfacts, rythme/amplitude de référence et symétrie avant d'interpréter une anomalie.",
          anomalies_courbes_syndromes: sents.filter((x) => /\b(ecg|eeg|efr|spirom|enmg|trace|onde|segment|courbe)\b/i.test(normText(x))).slice(0, 4).join(" ") || "Corrélation systématique du tracé avec le tableau clinique."
        }
      });
    }

    if (/\b(biolog|nfs|crp|troponin|d-dimer|gazometr|bilan|creatinin|transaminas|ionogram|hemocultur|lactate|procalcitonin|tsh|glycem)\b/.test(full9)) {
      modalites.push({
        id: "synth-biologie",
        titre: "Bilan biologique & Syndromes biologiques",
        type_modalite: "biologie",
        mots_cles: ["CRP", "NFS", "troponine", "D-dimères", "créatinine", "gazométrie", "hémocultures", "bilan biologique"],
        biologie: {
          indication_preanalytique: "Prélèvement ciblé selon la probabilité pré-test (Smarter Medicine CH) ; respecter les conditions pré-analytiques (tube, délai, hémolyse, antibiothérapie après hémocultures).",
          technique_seuils_suisses: "Interprétation selon les unités SI suisses (mmol/L, µmol/L, g/L, U/L) et les seuils décisionnels du laboratoire.",
          syndromes_biologiques: [
            {
              syndrome: "Syndrome inflammatoire / infectieux",
              parametres_constitutifs: "CRP, leucocytes (PNN), PCT si indiqué, VS",
              diagnostics_associes: "Infection bactérienne, poussée inflammatoire, nécrose tissulaire",
              pieges: "CRP normale aux toutes premières heures (< 6–12 h) ; leucopénie sévère dans le sepsis grave."
            },
            {
              syndrome: "Retentissement organique (rénal / hépatique / métabolique)",
              parametres_constitutifs: "Créatinine/DFGe, Na+/K+, ASAT/ALAT/PAL/GGT, bilirubine, lactates",
              diagnostics_associes: "Insuffisance rénale aiguë, cytolyse/cholestase, hypoperfusion tissulaire",
              pieges: "Créatinine retardée de 24–48 h par rapport à la chute réelle du DFG."
            }
          ]
        }
      });
    }

    if (/\b(radiograph|rx|scanner|ct|tdm|irm|echograph|ultrason|doppler|scintigraph|endoscop|imager)\b/.test(full9)) {
      modalites.push({
        id: "synth-imagerie",
        titre: "Imagerie & Morphologie comparée",
        type_modalite: "imagerie",
        mots_cles: ["radiographie", "scanner", "CT", "IRM", "échographie", "imagerie", "endoscopie"],
        imagerie: {
          indication_hierarchie: "Choix guidé par la hiérarchie 1re intention → Gold standard → 2e/3e intention (grossesse, IRC, allergie au contraste, Smarter Medicine CH).",
          technique_semiologie: "Lecture systématique ABCDE / plan par plan en vérifiant la qualité technique (incidence, centrage, injection).",
          syndromes_radiologiques: [
            {
              syndrome: "Orientation morphologique de la fiche",
              signes: sents.filter((x) => /\b(imager|rx|radiograph|ct|scanner|irm|echo)\b/i.test(normText(x))).slice(0, 3).join(" ") || "Rechercher les signes directs et indirects décrits en Section 9.",
              etiologies: "Corrélation indispensable avec l'anamnèse et le status."
            }
          ],
          entrainement_visuel_compare: {
            couleur_annotation: COULEUR_ANNOTATION,
            cliche_normal: {
              src: "",
              titre: "Cliché normal de référence (banque Comité 4)",
              legende: "Référence anatomique saine à comparer point par point avant toute conclusion.",
              source: "Index iconographique Comité 4 — en attente de liaison directe pour cette fiche"
            },
            cliche_pathologique_brut: {
              src: "",
              titre: "Cliché pathologique — observation libre",
              legende_neutre: "Observer d'abord systématiquement sans annotation puis cliquer sur « Observer puis voir l'annotation ».",
              source: "Banque imagerie Comité 4 / Jeux_45_Spec"
            },
            cliche_pathologique_annote: {
              reperes: [
                { n: 1, x_pct: 50, y_pct: 48, w_pct: 28, h_pct: 28, forme: "ellipse", texte: "Zone pathologique cible à corréler avec les critères de la Section 9." }
              ]
            },
            lecture_guidee: [
              "1. Vérifier la qualité technique et la symétrie globale par rapport au cliché normal.",
              "2. Identifier le signe direct principal puis les signes indirects / complications.",
              "3. Confronter l'image à la probabilité clinique pré-test avant de décider la suite."
            ],
            diagnostic_attendu: String((d && d.meta && d.meta.titre) || "Corrélation radio-clinique")
          }
        }
      });
    }

    return enrichirExplorationsAvecIndex(
      {
        _source: "synthese",
        visees_bilan: {
          diagnostique: {
            premiere_intention: prem.length ? prem : [{ examen: "Bilan de 1re intention", critere_recherche: "Voir Section 9 (Examens complémentaires)." }],
            gold_standard: gold,
            alternatives_2e_3e_intention: alts
          },
          retentissement: retent,
          complications: compl
        },
        fenetres_modalites: modalites
      },
      d
    );
  }

  function synthetiserPEC(d) {
    const natif = d && d.fenetres_cliniques && d.fenetres_cliniques.prise_en_charge_globale;
    if (natif && typeof natif === "object") {
      return Object.assign({ _source: "natif" }, natif);
    }

    const s10 = findSection(d, [10], ["prise en charge", "aigu", "traitement"]);
    const s11 = findSection(d, [11], ["chronique", "long cours", "suivi"]);
    const s13 = findSection(d, [13], ["surveillance", "prevention", "reseau"]);
    const pkpd = (d && d.fiches_pkpd) || [];

    const buts = [];
    if (s10 && s10.points_cles && s10.points_cles[0]) {
      buts.push({ priorite: 1, objectif: "Sauvetage vital & contrôle aigu", detail: s10.points_cles[0] });
    }
    if (s11 && s11.points_cles && s11.points_cles[0]) {
      buts.push({ priorite: 2, objectif: "Contrôle durable, fonction & prévention des récidives", detail: s11.points_cles[0] });
    }
    if (!buts.length) {
      buts.push({ priorite: 1, objectif: "Traiter la cause, soulager les symptômes et prévenir les complications", detail: "Objectifs prioritaires formulés avant toute prescription médicamenteuse." });
    }

    const urgence = String((d && d.meta && d.meta.urgence) || "variable");
    const mesuresGen = ((s10 && s10.points_cles) || []).slice(0, 3).map((x) => ({
      categorie: "Mesure générale",
      mesure: String(x).split(/[:.—]/)[0].trim().slice(0, 80),
      detail: String(x)
    }));

    const pharmaList = pkpd.map((p) => ({
      dci: p.molecule || p.dci || p.nom || p.titre || "Molécule",
      specialite_ch: p.nom_commercial_suisse || "",
      dose_posologie: typeof p.posologie_suisse === "string" ? p.posologie_suisse : JSON.stringify(p.posologie_suisse || "Voir fiche PK/PD"),
      voie: "",
      duree: "",
      adaptations_ch: typeof p.adaptations_posologiques === "string" ? p.adaptations_posologiques : "",
      ref_aips: p.aips_numero || ""
    }));

    const survClin = ((s13 && s13.points_cles) || []).slice(0, 3).map((x) => ({
      parametre: String(x).split(/[:.—]/)[0].trim().slice(0, 70),
      frequence: "Selon stabilité clinique",
      signe_alerte: String(x)
    }));

    return {
      _source: "synthese",
      filiere_et_buts: {
        buts_majeurs: buts,
        filiere_orientation: {
          ambulatoire_criteres: urgence === "immediate"
            ? ["Uniquement après stabilisation hospitalière et levée de tout critère de gravité."]
            : ["Stabilité hémodynamique et respiratoire", "Absence de drapeau rouge vital", "Tolérance orale et suivi ambulatoire fiable"],
          hospitalisation_criteres: [
            "Instabilité des constantes vitales ou détresse d'organe",
            "Échec du traitement ambulatoire ou impossibilité de prise orale",
            "Comorbidités décompensées ou isolement social empêchant la sécurité à domicile"
          ],
          unite_cible: urgence === "immediate" ? "Urgences / Soins continus ou USI selon gravité" : "Cabinet / Policlinique ou Médecine interne hospitalière"
        }
      },
      mesures_generales_et_pharma: {
        mesures_generales: mesuresGen.length ? mesuresGen : [{ categorie: "Mise en condition", mesure: "Sécurisation ABCDE, éducation thérapeutique et éviction des facteurs déclenchants", detail: "Voir Sections 10 et 11." }],
        pharmacologie_suisse: {
          ambulatoire: pharmaList,
          hospitalier: urgence === "immediate" ? pharmaList : []
        }
      },
      non_pharma_social_droit_ch: {
        reeducation_therapies_opas: [
          { article_opas: "OPAS RS 832.112.31 (art. 5/6/9b/11b)", discipline: "Physiothérapie, ergothérapie, diététique ASDD ou psychothérapie prescrite LPPsy selon indication", indication: "Prise en charge fonctionnelle et biopsychosociale remboursée LAMal." }
        ],
        aide_sociale_reseau: [
          { acteur: "Spitex / CMS (OPAS art. 7) & Service social", role: "Soins à domicile, maintien de l'autonomie, ligues de patients, Pro Senectute / Pro Infirmis." }
        ],
        assurances_sociales_ch: [
          { regime: "LAMal / LAA-SUVA / AI (OIC-DFI)", demarche: "Vérifier la couverture maladie vs accident/maladie professionnelle ; détection précoce AI dès > 30 jours d'incapacité." }
        ],
        droit_ethique_suisse: [
          { base_legale: "CC art. 16 & 370–378 · CP art. 321 · OAC RS 741.51", application: "Capacité de discernement, directives anticipées, secret médical, aptitude à la conduite routière et déclaration LEp si applicable." }
        ]
      },
      surveillance_et_escalade: {
        surveillance_clinique: survClin.length ? survClin : [{ parametre: "Constantes vitales & symptômes cibles", frequence: "Réévaluation structurée", signe_alerte: "Aggravation ou absence de réponse attendue." }],
        surveillance_bio_paraclinique: [
          { marqueur: "Paramètres biologiques de suivi et toxicité médicamenteuse", cinetique_attendue: "Amélioration progressive selon la cinétique de la pathologie", toxicite_a_guetter: "Fonction rénale, électrolytes, bilan hépatique selon traitement." }
        ],
        trajectoire_favorable: "Régression progressive des symptômes, normalisation des paramètres vitaux et reprise de l'autonomie.",
        seuils_escalade_usi: [
          { seuil_objectif: "Dégradation hémodynamique, respiratoire ou neurologique (ou non-réponse au palier initial)", action_escalade: "Réévaluation médicale urgente, changement de palier thérapeutique et transfert USI/spécialisé." }
        ]
      },
      criteres_et_checklist_sortie_ch: {
        criteres_objectifs_sortie: [
          "Stabilité hémodynamique, respiratoire et thermique depuis ≥ 24 h",
          "Tolérance orale satisfaisante et relais per os opérationnel",
          "Autonomie ou encadrement à domicile (Spitex/CMS/proches) sécurisé"
        ],
        checklist_sortie_ch: [
          { id: "chk-ord", categorie: "Médication", item: "Ordonnance et plan de médication actualisé remis et expliqués au patient" },
          { id: "chk-mt", categorie: "Continuité", item: "Lettre de sortie transmise au médecin traitant avec résultats clés" },
          { id: "chk-spitex", categorie: "Réseau CH", item: "Relais Spitex/CMS, physiothérapie (OPAS art. 5) ou réadaptation organisé si nécessaire" },
          { id: "chk-at", categorie: "Assurances", item: "Certificat d'incapacité de travail / annonce LAA-SUVA ou détection précoce AI vérifiés" },
          { id: "chk-oac", categorie: "Conduite", item: "Consignes d'aptitude à la conduite routière (OAC RS 741.51) documentées" },
          { id: "chk-red", categorie: "Sécurité", item: "Signes de reconsultation urgente expliqués et date du 1er contrôle fixée" }
        ],
        signes_reconsultation_urgente: [
          "Fièvre récurrente, aggravation brutale de la douleur ou dyspnée nouvelle",
          "Confusion, malaise, intolérance alimentaire ou effet indésirable grave du traitement"
        ],
        premier_controle: "Contrôle chez le médecin traitant sous 48–72 h (ou consultation spécialisée programmée)."
      }
    };
  }

  function preparerModele(d) {
    return {
      anamnese: synthetiserAnamnese(d),
      ippa: synthetiserIPPA(d),
      explorations: synthetiserExplorations(d),
      pec: synthetiserPEC(d),
      meta: (d && d.meta) || {}
    };
  }

  /* =========================================================================
   * 2. RENDU HTML DES FENÊTRES MODALES À ONGLETS SYMÉTRIQUES
   * ========================================================================= */

  function renderTabsShell(opts) {
    // opts: { idPrefix, titre, sousTitre, badge, tabs: [{label, disabled, html}] }
    const n = opts.tabs.length;
    const firstActive = Math.max(0, opts.tabs.findIndex((t) => !t.disabled));
    const tabButtons = opts.tabs
      .map(function (t, i) {
        const active = i === firstActive;
        const cls = "fc-tab" + (active ? " is-active" : "") + (t.disabled ? " is-disabled" : "");
        return `<button type="button" role="tab" class="${cls}" id="${opts.idPrefix}-t-${i}" aria-selected="${active ? "true" : "false"}" aria-controls="${opts.idPrefix}-p-${i}" tabindex="${active ? "0" : "-1"}" data-fc-tab="${i}"${t.disabled ? ' data-fc-disabled="1" title="Temps non discriminant pour cette pathologie"' : ""}><span>${esc(t.label)}</span>${t.disabled ? '<small class="fc-nd">Non discriminant</small>' : ""}</button>`;
      })
      .join("");

    const panels = opts.tabs
      .map(function (t, i) {
        const active = i === firstActive;
        return `<div role="tabpanel" class="fc-panel${active ? " is-active" : ""}" id="${opts.idPrefix}-p-${i}" aria-labelledby="${opts.idPrefix}-t-${i}"${active ? "" : " hidden"}>${t.html}</div>`;
      })
      .join("");

    return `
      <div class="fc-tete">
        <div>
          <div class="fc-badge">${esc(opts.badge)}</div>
          <h3>${esc(opts.titre)}</h3>
          ${opts.sousTitre ? `<div class="fc-sous">${esc(opts.sousTitre)}</div>` : ""}
        </div>
        <button type="button" class="x fc-close" aria-label="Fermer la fenêtre">×</button>
      </div>
      <div class="fc-tablist" role="tablist" aria-orientation="horizontal" style="--fc-n:${n}">${tabButtons}</div>
      <div class="fc-corps">${panels}</div>`;
  }

  /* --- #17 Fenêtre Anamnèse ECOS & Signe mécanistique --- */
  function renderAnamneseModal(anamnese, focusIndex) {
    const triplets = anamnese.triplets_anamnese || [];
    const drapeaux = anamnese.drapeaux_rouges_vitaux || [];
    const syndromes = anamnese.synthese_syndromes || [];

    const htmlTriplets = triplets.length
      ? triplets
          .map(function (t, i) {
            const hl = focusIndex === i ? " is-focus" : "";
            const atyp = t.presentation === "atypique" ? '<span class="fc-pill-red">Atypique</span>' : "";
            return `<div class="fc-card${hl}" id="fc-trip-${i}">
              <div class="fc-card-top"><b>${esc(t.signe)}</b>${atyp}</div>
              <div class="fc-q-patient"><span class="fc-lbl">Question exacte au patient (ECOS)</span><p>${esc(t.question_patient)}</p></div>
              <div class="fc-grid2">
                <div><span class="fc-lbl">Mécanisme physiopathologique</span><p>${esc(t.mecanisme)}</p></div>
                <div><span class="fc-lbl">Justification clinique</span><p>${esc(t.justification)}</p></div>
              </div>
              ${t.valeur_semiologique || t.piege ? `<div class="fc-meta-row">${t.valeur_semiologique ? `<span><b>Valeur sémiologique :</b> ${esc(t.valeur_semiologique)}</span>` : ""}${t.piege ? `<span class="fc-warn"><b>Piège :</b> ${esc(t.piege)}</span>` : ""}</div>` : ""}
            </div>`;
          })
          .join("")
      : "<p>Aucun triplet d'anamnèse renseigné.</p>";

    const htmlDrapeaux = drapeaux.length
      ? drapeaux
          .map(function (dr) {
            return `<div class="fc-card fc-card-red">
              <div class="fc-card-top"><b>🚨 ${esc(dr.signe)}</b></div>
              <div class="fc-q-patient"><span class="fc-lbl">Question fermée d'exclusion</span><p>${esc(dr.question_patient)}</p></div>
              <p><b>Justification :</b> ${esc(dr.justification)}</p>
              ${dr.conduite_immediate ? `<p class="fc-warn"><b>Conduite immédiate :</b> ${esc(dr.conduite_immediate)}</p>` : ""}
            </div>`;
          })
          .join("")
      : "<p>Aucun drapeau rouge vital spécifique listé.</p>";

    const htmlSyndromes = renderSyndromesHtml(syndromes);

    return renderTabsShell({
      idPrefix: "fc-anamn",
      badge: anamnese._source === "natif" ? "#17 Anamnèse ECOS & Syndromes" : "#17 Anamnèse ECOS (synthèse Section 4)",
      titre: "Anamnèse ciblée, Questions Patient & Syndromes",
      sousTitre: anamnese.cadre_plainte || "Pont contractuel CK ↔ CS ECOS",
      tabs: [
        { label: "1. Questions & Mécanismes", html: htmlTriplets },
        { label: "2. Drapeaux rouges vitaux", html: htmlDrapeaux },
        { label: "3. Synthèse des syndromes", html: htmlSyndromes }
      ]
    });
  }

  function renderSyndromesHtml(syndromes) {
    if (!syndromes || !syndromes.length) return "<p>Aucune synthèse syndromique renseignée.</p>";
    return syndromes
      .map(function (syn) {
        const hyps = (syn.hypotheses_hierarchisees || [])
          .map(
            (h) =>
              `<li><span class="fc-rang">#${esc(h.rang)}</span> <b>${esc(h.diagnostic)}</b>${h.probabilite ? ` <small>(${esc(h.probabilite)})</small>` : ""}${h.argument_cle ? ` — ${esc(h.argument_cle)}` : ""}</li>`
          )
          .join("");
        return `<div class="fc-card fc-card-syn">
          <h4>${esc(syn.nom_syndrome)}</h4>
          <div class="fc-grid2">
            <div><span class="fc-lbl">Signes positifs (Anamnèse + Status)</span><ul>${(syn.signes_positifs || []).map((x) => `<li>${esc(x)}</li>`).join("")}</ul></div>
            <div><span class="fc-lbl">Signes négatifs pertinents</span><ul>${(syn.signes_negatifs_pertinents || []).map((x) => `<li>${esc(x)}</li>`).join("")}</ul></div>
          </div>
          <div class="fc-hyps"><span class="fc-lbl">Hypothèses diagnostiques hiérarchisées</span><ol>${hyps}</ol></div>
          ${syn.note_transition_paraclinique ? `<p class="fc-note">→ ${esc(syn.note_transition_paraclinique)}</p>` : ""}
        </div>`;
      })
      .join("");
  }

  /* --- #18 Fenêtre Examen Physique IPPA (5 onglets symétriques) --- */
  function renderIPPAModal(ippa) {
    const ongs = ippa.onglets || {};
    const tabs = IPPA_ORDRE.map(function ({ cle, label }) {
      const o = ongs[cle] || { non_discriminant: true };
      const isND = Boolean(o.non_discriminant);
      if (isND) {
        return {
          label: o.titre_onglet || label,
          disabled: true,
          html: `<div class="fc-empty"><b>Non discriminant</b><p>${esc(o.motif_non_discriminant || "Ce temps de l'examen physique n'apporte pas d'élément discriminant pour cette pathologie.")}</p></div>`
        };
      }
      const posHtml = (o.signes_positifs || [])
        .map(function (s) {
          if (typeof s === "string") return `<li>${esc(s)}</li>`;
          return `<li><b>${esc(s.signe)}</b>${s.critere_quantitatif ? ` <span class="fc-pill">${esc(s.critere_quantitatif)}</span>` : ""}${s.mecanisme ? `<br><small>${esc(s.mecanisme)}</small>` : ""}</li>`;
        })
        .join("");

      const negHtml = (o.signes_negatifs || [])
        .map(function (s) {
          if (typeof s === "string") return `<li>${esc(s)}</li>`;
          return `<li><b>${esc(s.signe)}</b>${s.dd_elimine ? ` → <span class="fc-muted">${esc(s.dd_elimine)}</span>` : ""}</li>`;
        })
        .join("");

      const piegesHtml = (o.pieges || []).length
        ? `<div class="fc-box-warn"><span class="fc-lbl">Pièges d'interprétation</span><ul>${o.pieges.map((p) => `<li>${esc(p)}</li>`).join("")}</ul></div>`
        : "";

      let imgHtml = "";
      if (o.image_lesion && (o.image_lesion.src || o.image_lesion.legende || o.image_lesion.local_ref)) {
        const im = o.image_lesion;
        const placeholderText =
          "Photographie clinique (Comité 4)" +
          (im.comite4_id ? " · ID " + esc(im.comite4_id) : "") +
          (im.local_ref ? "<br><small>Référence locale : " + esc(im.local_ref) + "</small>" : "");
        imgHtml = `<div class="fc-lesion-box">
          <span class="fc-lbl">Photographie clinique de la lésion</span>
          ${
            im.src
              ? `<img class="fc-clin-img" src="${esc(im.src)}" alt="${esc(im.legende || "Lésion clinique")}" loading="lazy" onerror="this.style.display='none';if(this.nextElementSibling)this.nextElementSibling.removeAttribute('hidden');"><div class="fc-img-placeholder" hidden>${placeholderText}</div>`
              : `<div class="fc-img-placeholder">${placeholderText}</div>`
          }
          <p class="fc-legende">${esc(im.legende || "")}${im.repere ? ` <b>Repère :</b> ${esc(im.repere)}` : ""}</p>
          ${im.source ? `<small class="fc-src-img">Source : ${esc(im.source)}</small>` : ""}
        </div>`;
      }

      const html = `
        <div class="fc-grid2">
          <div class="fc-box"><span class="fc-lbl">Positionnement du patient & préparation</span><p>${esc(o.positionnement_patient || "—")}</p></div>
          <div class="fc-box"><span class="fc-lbl">Geste sémiologique reproductible (ECOS)</span><p>${esc(o.geste_semiologique || "—")}</p></div>
        </div>
        <div class="fc-grid2" style="margin-top:12px">
          <div class="fc-box-ok"><span class="fc-lbl">Signes positifs recherchés</span><ul>${posHtml || "<li>—</li>"}</ul></div>
          <div class="fc-box"><span class="fc-lbl">Signes négatifs discriminants</span><ul>${negHtml || "<li>—</li>"}</ul></div>
        </div>
        ${piegesHtml}
        ${imgHtml}`;

      return { label: o.titre_onglet || label, disabled: false, html: html };
    });

    return renderTabsShell({
      idPrefix: "fc-ippa",
      badge: ippa._source === "natif" ? "#18 Examen physique IPPA" : "#18 Examen physique IPPA (synthèse Section 5)",
      titre: "Examen physique structuré — 5 temps symétriques",
      sousTitre: ippa.resume_synthetique || "Inspection · Palpation · Percussion · Auscultation · Manœuvres spéciales",
      tabs: tabs
    });
  }

  /* --- #19 Fenêtre Bilan par But --- */
  function renderBilanParButModal(explorations) {
    const v = (explorations && explorations.visees_bilan) || {};
    const diag = v.diagnostique || {};

    function renderExamList(list) {
      if (!list || !list.length) return "<p class='fc-muted'>Non applicable / non renseigné.</p>";
      return `<ul class="fc-exam-list">${list
        .map(function (item) {
          const btn = item.modalite_ref
            ? ` <button type="button" class="fc-mini-btn" data-fc-open-mod="${esc(item.modalite_ref)}">Ouvrir la fenêtre de modalité →</button>`
            : "";
          return `<li><b>${esc(item.examen)}</b>${btn}${item.seuil_ou_signe ? ` <span class="fc-pill">${esc(item.seuil_ou_signe)}</span>` : ""}${item.critere_recherche ? `<br>${esc(item.critere_recherche)}` : ""}${item.justification_smarter_medicine ? `<br><small class="fc-muted">Smarter Medicine CH : ${esc(item.justification_smarter_medicine)}</small>` : ""}</li>`;
        })
        .join("")}</ul>`;
    }

    const altHtml = (diag.alternatives_2e_3e_intention || []).length
      ? `<div class="fc-tab-wrap"><table><tr><th>Palier</th><th>Examen alternatif</th><th>Limitation clinique</th><th>Critère recherché</th></tr>${diag.alternatives_2e_3e_intention
          .map(
            (a) =>
              `<tr><td><b>${esc(a.rang === "3e_intention" ? "3e intention" : "2e intention")}</b></td><td>${esc(a.examen)}${a.modalite_ref ? ` <button type="button" class="fc-mini-btn" data-fc-open-mod="${esc(a.modalite_ref)}">Modalité</button>` : ""}</td><td>${esc(a.limitation_clinique)}</td><td>${esc(a.critere_recherche || "—")}</td></tr>`
          )
          .join("")}</table></div>`
      : "<p class='fc-muted'>Aucune alternative de 2e/3e intention listée.</p>";

    const tabDiag = `
      <div class="fc-box-ok"><span class="fc-lbl">1re intention (triage / accès / Smarter Medicine CH)</span>${renderExamList(diag.premiere_intention)}</div>
      <div class="fc-box" style="margin-top:10px"><span class="fc-lbl">Gold standard (diagnostic de certitude)</span>${renderExamList(diag.gold_standard)}</div>
      <div class="fc-box-warn" style="margin-top:10px"><span class="fc-lbl">Alternatives 2e & 3e intention (grossesse, IRC, allergie, instabilité)</span>${altHtml}</div>`;

    const tabRetent = `<div class="fc-box"><span class="fc-lbl">Extension & Retentissement sur organes cibles</span>${renderExamList(v.retentissement)}</div>`;
    const tabCompl = `
      <div class="fc-box-warn"><span class="fc-lbl">Recherche de complications</span>${renderExamList(v.complications)}</div>
      ${(v.etiologique || []).length ? `<div class="fc-box" style="margin-top:10px"><span class="fc-lbl">Bilan étiologique</span>${renderExamList(v.etiologique)}</div>` : ""}
      ${(v.therapeutique || []).length ? `<div class="fc-box" style="margin-top:10px"><span class="fc-lbl">Bilan pré-thérapeutique</span>${renderExamList(v.therapeutique)}</div>` : ""}`;

    return renderTabsShell({
      idPrefix: "fc-but",
      badge: "#19 Explorations — Axe 1 (Par But)",
      titre: "Structuration du bilan paraclinique par visée clinique",
      sousTitre: "Aligné sur visees_bilan.json (Jeux_45_Spec) · Hiérarchie 1re intention → Gold standard → 2e/3e intention",
      tabs: [
        { label: "1. Visée Diagnostique", html: tabDiag },
        { label: "2. Retentissement", html: tabRetent },
        { label: "3. Complications & Étiologie", html: tabCompl }
      ]
    });
  }

  /* --- #19 Fenêtre de Modalité (Fonctionnel / Biologie / Imagerie comparée #b00020) --- */
  function computeRepereStyle(rep, refW, refH) {
    let left, top, width, height;
    if (rep.x_pct != null && rep.y_pct != null) {
      width = rep.w_pct || 18;
      height = rep.h_pct || 18;
      left = Math.max(0, Math.min(100 - width, rep.x_pct - width / 2));
      top = Math.max(0, Math.min(100 - height, rep.y_pct - height / 2));
    } else if (rep.x != null && rep.y != null) {
      const W = refW || 3000;
      const H = refH || 2500;
      const rx = rep.rx || 140;
      const ry = rep.ry || 140;
      width = Math.max(6, Math.min(80, ((rx * 2) / W) * 100));
      height = Math.max(6, Math.min(80, ((ry * 2) / H) * 100));
      left = Math.max(0, Math.min(100 - width, (rep.x / W) * 100 - width / 2));
      top = Math.max(0, Math.min(100 - height, (rep.y / H) * 100 - height / 2));
    } else {
      left = 35;
      top = 35;
      width = 26;
      height = 26;
    }
    const radius = rep.forme === "rect" ? "8px" : "50%";
    return `left:${left.toFixed(1)}%;top:${top.toFixed(1)}%;width:${width.toFixed(1)}%;height:${height.toFixed(1)}%;border-radius:${radius};`;
  }

  function renderModaliteModal(mod, selectedPairIdx) {
    const type = mod.type_modalite || "fonctionnel";

    if (type === "fonctionnel") {
      const f = mod.fonctionnel || {};
      const anom = Array.isArray(f.anomalies_courbes_syndromes)
        ? `<div class="fc-tab-wrap"><table><tr><th>Anomalie / Courbe</th><th>Critère</th><th>Signification</th></tr>${f.anomalies_courbes_syndromes
            .map((a) => `<tr><td><b>${esc(a.anomalie)}</b></td><td>${esc(a.critere)}</td><td>${esc(a.signification)}</td></tr>`)
            .join("")}</table></div>`
        : `<p>${esc(f.anomalies_courbes_syndromes || "—")}</p>`;

      return renderTabsShell({
        idPrefix: "fc-mod-f",
        badge: "#19 Fenêtre Fonctionnelle (4 onglets)",
        titre: mod.titre,
        sousTitre: mod.ref_jeux_45_spec ? "Pont Jeux_45_Spec : " + mod.ref_jeux_45_spec : "Exploration fonctionnelle",
        tabs: [
          { label: MODALITE_TABS.fonctionnel[0], html: `<div class="fc-box"><p>${esc(f.indication_hierarchie || "—")}</p></div>` },
          { label: MODALITE_TABS.fonctionnel[1], html: `<div class="fc-box"><p>${esc(f.technologie_principe || "—")}</p></div>` },
          { label: MODALITE_TABS.fonctionnel[2], html: `<div class="fc-box-ok"><p>${esc(f.trace_normal_semiologie || "—")}</p></div>` },
          { label: MODALITE_TABS.fonctionnel[3], html: anom }
        ]
      });
    }

    if (type === "biologie") {
      const b = mod.biologie || {};
      const syns = (b.syndromes_biologiques || []).length
        ? `<div class="fc-tab-wrap"><table><tr><th>Syndrome biologique</th><th>Paramètres constitutifs</th><th>Diagnostics associés</th><th>Pièges</th></tr>${b.syndromes_biologiques
            .map(
              (s) =>
                `<tr><td><b>${esc(s.syndrome)}</b></td><td>${esc(s.parametres_constitutifs)}</td><td>${esc(s.diagnostics_associes)}</td><td>${esc(s.pieges || "—")}</td></tr>`
            )
            .join("")}</table></div>`
        : "<p>Aucun syndrome biologique renseigné.</p>";

      return renderTabsShell({
        idPrefix: "fc-mod-b",
        badge: "#19 Fenêtre Biologie (3 onglets)",
        titre: mod.titre,
        sousTitre: "Indications, seuils suisses SI et syndromes biologiques",
        tabs: [
          { label: MODALITE_TABS.biologie[0], html: `<div class="fc-box"><p>${esc(b.indication_preanalytique || "—")}</p></div>` },
          { label: MODALITE_TABS.biologie[1], html: `<div class="fc-box-ok"><p>${esc(b.technique_seuils_suisses || "—")}</p></div>` },
          { label: MODALITE_TABS.biologie[2], html: syns }
        ]
      });
    }

    // Imagerie (4 onglets dont 4. Entraînement Visuel Comparé #b00020)
    const im = mod.imagerie || {};
    const synsRad = (im.syndromes_radiologiques || [])
      .map(function (s) {
        if (typeof s === "string") return `<div class="fc-box"><p>${esc(s)}</p></div>`;
        return `<div class="fc-card"><b>${esc(s.syndrome)}</b><p>${esc(s.signes)}</p>${s.etiologies ? `<small class="fc-muted">Étiologies : ${esc(s.etiologies)}</small>` : ""}</div>`;
      })
      .join("") || "<p>Aucun syndrome radiologique renseigné.</p>";

    const pairesDisp = Array.isArray(im.paires_disponibles) ? im.paires_disponibles : [];
    const activePairIdx =
      typeof selectedPairIdx === "number" && selectedPairIdx >= 0 && selectedPairIdx < pairesDisp.length
        ? selectedPairIdx
        : 0;
    const ev =
      typeof selectedPairIdx === "number" && pairesDisp[activePairIdx]
        ? pairToEntrainementVisuel(pairesDisp[activePairIdx], mod.titre)
        : im.entrainement_visuel_compare || {};
    const cNorm = ev.cliche_normal || {};
    const cBrut = ev.cliche_pathologique_brut || {};
    const cAnn = ev.cliche_pathologique_annote || {};
    const reperes = cAnn.reperes || [];
    const lesions = ev.lesions || [];
    const lecture = ev.lecture_guidee || [];

    const pairPickerHtml =
      pairesDisp.length > 1
        ? `<div class="fc-pair-picker">
            <label for="fc-pair-sel"><b>Cas d'imagerie du SSP (${pairesDisp.length} paires disponibles) :</b></label>
            <select id="fc-pair-sel" class="fc-pair-select" data-fc-pair-select>
              ${pairesDisp
                .map(function (p, i) {
                  const tagAnnot = p.reperes && p.reperes.length ? " [Annoté " + p.reperes.length + " repères]" : "";
                  const lbl = (p.modalite || "Imagerie") + " — " + ((p.patho && p.patho.titre) || p.id || "Cas " + (i + 1)) + tagAnnot;
                  return `<option value="${i}"${i === activePairIdx ? " selected" : ""}>${esc(lbl.slice(0, 115))}</option>`;
                })
                .join("")}
            </select>
          </div>`
        : "";

    const normPlaceholder = `Cliché normal de référence<br><small>${esc(cNorm.local_ref || cNorm.source || "Banque Comité 4")}</small>`;
    const pathoPlaceholder = `Cliché pathologique brut<br><small>${esc(cBrut.local_ref || cBrut.source || "Banque Comité 4")}</small>`;

    const overlaysHtml = reperes
      .map(function (rep) {
        const st = computeRepereStyle(rep, cBrut.largeur_ref, cBrut.hauteur_ref);
        return `<div class="fc-repere" style="${st}" title="${esc(rep.texte)}"><span class="fc-rep-num">${esc(rep.n)}</span></div>`;
      })
      .join("");

    const reperesListHtml = reperes
      .map((r) => `<li><span class="fc-rep-badge">${esc(r.n)}</span> ${esc(r.texte)}</li>`)
      .join("");

    const lesionsHtml = lesions.length
      ? `<div class="fc-tab-wrap" style="margin-top:10px"><table><tr><th>#</th><th>Siège</th><th>Taille</th><th>Aspect</th><th>Signes associés</th></tr>${lesions
          .map(
            (l) =>
              `<tr><td><b>${esc(l.n)}</b></td><td>${esc(l.siege || "—")}</td><td>${esc(l.taille || "—")}</td><td>${esc(l.aspect || "—")}</td><td>${esc(l.signesAssocies || "—")}</td></tr>`
          )
          .join("")}</table></div>`
      : "";

    const lectureHtml = lecture.length
      ? `<div class="fc-box-ok" style="margin-top:10px"><span class="fc-lbl">Lecture guidée étape par étape</span><ol>${lecture.map((x) => `<li>${esc(x)}</li>`).join("")}</ol></div>`
      : "";

    const tabCompare = `
      ${pairPickerHtml}
      <div class="fc-compare-head">
        <p><b>Auto-exercice comparé :</b> observez d'abord le cliché pathologique <b>non annoté</b> à droite en le comparant au cliché sain à gauche, puis cliquez sur le bouton ci-dessous pour révéler les repères en trait interrompu rouge (<code>#b00020</code>).</p>
        <button type="button" class="fc-btn-annot" data-fc-toggle-annot aria-pressed="false" data-src-brut="${esc(cBrut.src || "")}" data-src-annote="${esc(cAnn.src || cBrut.src || "")}">👁 Observer puis voir l'annotation</button>
      </div>
      <div class="fc-compare-grid">
        <figure class="fc-cliche-card">
          <figcaption><b>Cliché Normal / Sain</b> — ${esc(cNorm.titre || "Référence saine")}</figcaption>
          <div class="fc-cliche-frame">
            ${
              cNorm.src
                ? `<img src="${esc(cNorm.src)}" alt="${esc(cNorm.titre || "Cliché normal")}" loading="lazy" onerror="this.style.display='none';if(this.nextElementSibling)this.nextElementSibling.removeAttribute('hidden');"><div class="fc-img-placeholder fc-img-dark" hidden>${normPlaceholder}</div>`
                : `<div class="fc-img-placeholder fc-img-dark">${normPlaceholder}</div>`
            }
          </div>
          <p class="fc-legende">${esc(cNorm.legende || "")}</p>
          ${cNorm.source ? `<small class="fc-src-img">Source : ${esc(cNorm.source)}</small>` : ""}
        </figure>
        <figure class="fc-cliche-card fc-cliche-patho" data-fc-patho-box>
          <figcaption><b>Cliché Pathologique</b> — <span data-fc-patho-state>Non annoté (auto-exercice)</span></figcaption>
          <div class="fc-cliche-frame fc-overlay-host">
            ${
              cBrut.src
                ? `<img data-fc-patho-img src="${esc(cBrut.src)}" alt="${esc(cBrut.titre || "Cliché pathologique")}" loading="lazy" onerror="this.style.display='none';if(this.nextElementSibling)this.nextElementSibling.removeAttribute('hidden');"><div class="fc-img-placeholder fc-img-dark" hidden>${pathoPlaceholder}</div>`
                : `<div class="fc-img-placeholder fc-img-dark">${pathoPlaceholder}</div>`
            }
            <div class="fc-overlay-layer" data-fc-overlay hidden>${overlaysHtml}</div>
          </div>
          <p class="fc-legende">${esc(cBrut.legende_neutre || "")}</p>
          ${cBrut.source ? `<small class="fc-src-img">Source : ${esc(cBrut.source)}</small>` : ""}
        </figure>
      </div>
      <div class="fc-annot-reveal" data-fc-annot-reveal hidden>
        ${ev.diagnostic_attendu ? `<div class="fc-diag-banner">Diagnostic attendu : <b>${esc(ev.diagnostic_attendu)}</b></div>` : ""}
        ${reperesListHtml ? `<div class="fc-box-annot"><span class="fc-lbl">Repères annotés (#b00020)</span><ul class="fc-rep-list">${reperesListHtml}</ul></div>` : ""}
        ${lesionsHtml}
        ${lectureHtml}
        ${ev.conduite_immediate ? `<p class="fc-warn" style="margin-top:8px"><b>Conduite immédiate :</b> ${esc(ev.conduite_immediate)}</p>` : ""}
      </div>`;

    return renderTabsShell({
      idPrefix: "fc-mod-i",
      badge: "#19 Fenêtre Imagerie (4 onglets · Auto-exercice #b00020)",
      titre: mod.titre,
      sousTitre: mod.ref_jeux_45_spec ? "Pont Jeux_45_Spec : " + mod.ref_jeux_45_spec : "Imagerie comparée Normal vs Pathologique",
      tabs: [
        { label: MODALITE_TABS.imagerie[0], html: `<div class="fc-box"><p>${esc(im.indication_hierarchie || "—")}</p></div>` },
        { label: MODALITE_TABS.imagerie[1], html: `<div class="fc-box"><p>${esc(im.technique_semiologie || "—")}</p></div>` },
        { label: MODALITE_TABS.imagerie[2], html: synsRad },
        { label: MODALITE_TABS.imagerie[3], html: tabCompare }
      ]
    });
  }

  /* --- #20 Fenêtre Prise en Charge Globale CH (5 onglets symétriques) --- */
  function renderPECModal(pec, ficheKey) {
    const fb = pec.filiere_et_buts || {};
    const mp = pec.mesures_generales_et_pharma || {};
    const np = pec.non_pharma_social_droit_ch || {};
    const se = pec.surveillance_et_escalade || {};
    const cs = pec.criteres_et_checklist_sortie_ch || {};

    // Onglet 1 : BUTS MAJEURS TOUJOURS EN TÊTE + Filière Amb. vs Hosp.
    const butsHtml = (fb.buts_majeurs || [])
      .map(
        (b, i) =>
          `<li><span class="fc-rang">${esc(b.priorite || i + 1)}</span> <b>${esc(b.objectif)}</b>${b.detail ? ` — ${esc(b.detail)}` : ""}</li>`
      )
      .join("");
    const fo = fb.filiere_orientation || {};
    const t1 = `
      <div class="fc-buts-head">
        <span class="fc-lbl">Buts majeurs du traitement (TOUJOURS EN TÊTE avant toute molécule)</span>
        <ol>${butsHtml || "<li>Définir les objectifs thérapeutiques prioritaires.</li>"}</ol>
      </div>
      <div class="fc-grid2" style="margin-top:12px">
        <div class="fc-box-ok"><span class="fc-lbl">Orientation Ambulatoire (Cabinet / Policlinique)</span><ul>${(fo.ambulatoire_criteres || []).map((x) => `<li>${esc(x)}</li>`).join("") || "<li>—</li>"}</ul></div>
        <div class="fc-box-warn"><span class="fc-lbl">Critères d'Hospitalisation</span><ul>${(fo.hospitalisation_criteres || []).map((x) => `<li>${esc(x)}</li>`).join("") || "<li>—</li>"}</ul></div>
      </div>
      ${fo.unite_cible ? `<p class="fc-note"><b>Unité cible :</b> ${esc(fo.unite_cible)}</p>` : ""}`;

    // Onglet 2 : Mesures générales séparées + Pharma CH Amb. vs Hosp.
    const mgHtml = (mp.mesures_generales || [])
      .map((m) => `<li>${m.categorie ? `<span class="fc-pill">${esc(m.categorie)}</span> ` : ""}<b>${esc(m.mesure)}</b>${m.detail ? ` — ${esc(m.detail)}` : ""}</li>`)
      .join("");

    function renderPharmaTable(rows) {
      if (!rows || !rows.length) return "<p class='fc-muted'>Aucune prescription spécifique dans cette filière.</p>";
      return `<div class="fc-tab-wrap"><table><tr><th>DCI & Spécialité CH</th><th>Posologie / Voie / Durée</th><th>Adaptations CH & AIPS</th></tr>${rows
        .map(
          (r) =>
            `<tr><td><b>${esc(r.dci)}</b>${r.specialite_ch ? `<br><small>${esc(r.specialite_ch)}</small>` : ""}</td><td class="fc-dose">${esc(r.dose_posologie)}${r.voie ? ` · ${esc(r.voie)}` : ""}${r.duree ? ` · ${esc(r.duree)}` : ""}</td><td>${esc(r.adaptations_ch || "—")}${r.ref_aips ? `<br><small class="fc-muted">AIPS : ${esc(r.ref_aips)}</small>` : ""}</td></tr>`
        )
        .join("")}</table></div>`;
    }

    const ph = mp.pharmacologie_suisse || {};
    const t2 = `
      <div class="fc-box-ok"><span class="fc-lbl">Mesures générales (explicitement séparées des médicaments)</span><ul>${mgHtml || "<li>—</li>"}</ul></div>
      <h4 class="fc-subh">Pharmacologie suisse — Conduite Ambulatoire</h4>
      ${renderPharmaTable(ph.ambulatoire)}
      <h4 class="fc-subh">Pharmacologie suisse — Conduite Hospitalière</h4>
      ${renderPharmaTable(ph.hospitalier)}`;

    // Onglet 3 : Non-Pharma, Social, Assurances & Droit CH
    const t3 = `
      <div class="fc-grid2">
        <div class="fc-box"><span class="fc-lbl">Rééducation & Thérapies (OPAS RS 832.112.31)</span><ul>${(np.reeducation_therapies_opas || []).map((x) => `<li><b>${esc(x.article_opas || "OPAS")}</b> — ${esc(x.discipline)} : ${esc(x.indication)}</li>`).join("") || "<li>—</li>"}</ul></div>
        <div class="fc-box"><span class="fc-lbl">Aide sociale & Réseau communautaire CH</span><ul>${(np.aide_sociale_reseau || []).map((x) => `<li><b>${esc(x.acteur)}</b> : ${esc(x.role)}</li>`).join("") || "<li>—</li>"}</ul></div>
      </div>
      <div class="fc-grid2" style="margin-top:12px">
        <div class="fc-box"><span class="fc-lbl">Assurances sociales suisses (LAMal · LAA-SUVA · AI · PC/APG)</span><ul>${(np.assurances_sociales_ch || []).map((x) => `<li><b>${esc(x.regime)}</b> : ${esc(x.demarche)}</li>`).join("") || "<li>—</li>"}</ul></div>
        <div class="fc-box-warn"><span class="fc-lbl">Droit médical & Éthique suisse (CC · CP · OAC · LEp)</span><ul>${(np.droit_ethique_suisse || []).map((x) => `<li><b>${esc(x.base_legale)}</b> : ${esc(x.application)}</li>`).join("") || "<li>—</li>"}</ul></div>
      </div>`;

    // Onglet 4 : Surveillance Clinique + Bio & Escalade USI
    const t4 = `
      <div class="fc-grid2">
        <div class="fc-box"><span class="fc-lbl">Surveillance clinique</span><ul>${(se.surveillance_clinique || []).map((x) => `<li><b>${esc(x.parametre)}</b> (${esc(x.frequence || "régulier")}) — <span class="fc-warn">Alerte :</span> ${esc(x.signe_alerte)}</li>`).join("") || "<li>—</li>"}</ul></div>
        <div class="fc-box"><span class="fc-lbl">Surveillance biologique & paraclinique</span><ul>${(se.surveillance_bio_paraclinique || []).map((x) => `<li><b>${esc(x.marqueur)}</b> — Cinétique : ${esc(x.cinetique_attendue)}${x.toxicite_a_guetter ? ` · Toxicité : ${esc(x.toxicite_a_guetter)}` : ""}</li>`).join("") || "<li>—</li>"}</ul></div>
      </div>
      ${se.trajectoire_favorable ? `<p class="fc-note"><b>Trajectoire favorable attendue :</b> ${esc(se.trajectoire_favorable)}</p>` : ""}
      <div class="fc-box-warn" style="margin-top:10px"><span class="fc-lbl">Seuils objectifs d'escalade / transfert USI</span><ul>${(se.seuils_escalade_usi || []).map((x) => `<li><b>${esc(x.seuil_objectif)}</b> → ${esc(x.action_escalade)}</li>`).join("") || "<li>—</li>"}</ul></div>`;

    // Onglet 5 : Critères & Checklist interactive de sortie CH
    const chkItems = cs.checklist_sortie_ch || [];
    const saved = loadChecklistState(ficheKey);
    const doneCount = chkItems.filter((c) => saved[c.id]).length;
    const chkHtml = chkItems
      .map(function (c) {
        const checked = saved[c.id] ? " checked" : "";
        return `<label class="fc-chk-row"><input type="checkbox" data-fc-chk="${esc(c.id)}" data-fc-fkey="${esc(ficheKey)}"${checked}><span>${c.categorie ? `<span class="fc-pill">${esc(c.categorie)}</span> ` : ""}<b>${esc(c.item)}</b>${c.base_ch ? ` <small class="fc-muted">(${esc(c.base_ch)})</small>` : ""}${c.detail ? `<br><small>${esc(c.detail)}</small>` : ""}</span></label>`;
      })
      .join("");

    const t5 = `
      <div class="fc-box-ok"><span class="fc-lbl">Critères objectifs autorisant la sortie</span><ul>${(cs.criteres_objectifs_sortie || []).map((x) => `<li>${esc(x)}</li>`).join("") || "<li>—</li>"}</ul></div>
      <div class="fc-chk-box" style="margin-top:12px">
        <div class="fc-chk-top"><span class="fc-lbl">Checklist concrète de sortie en Suisse (interactive)</span><span class="fc-chk-score" data-fc-chk-score>${doneCount} / ${chkItems.length} validés</span></div>
        ${chkHtml || "<p>—</p>"}
      </div>
      <div class="fc-grid2" style="margin-top:12px">
        <div class="fc-box-warn"><span class="fc-lbl">Signes de reconsultation urgente</span><ul>${(cs.signes_reconsultation_urgente || []).map((x) => `<li>${esc(x)}</li>`).join("") || "<li>—</li>"}</ul></div>
        <div class="fc-box"><span class="fc-lbl">Date & modalité du 1er contrôle</span><p>${esc(cs.premier_controle || "—")}</p></div>
      </div>`;

    return renderTabsShell({
      idPrefix: "fc-pec",
      badge: pec._source === "natif" ? "#20 Prise en charge globale CH (5 onglets)" : "#20 Prise en charge globale CH (synthèse)",
      titre: "Prise en charge globale, disciplines transversales & sortie CH",
      sousTitre: "Filière & Buts en tête · Mesures générales & Pharma CH · OPAS/Social/Droit · Surveillance · Sortie",
      tabs: [
        { label: PEC_TABS[0], html: t1 },
        { label: PEC_TABS[1], html: t2 },
        { label: PEC_TABS[2], html: t3 },
        { label: PEC_TABS[3], html: t4 },
        { label: PEC_TABS[4], html: t5 }
      ]
    });
  }

  /* =========================================================================
   * 3. PERSISTANCE CHECKLIST & INTERACTIONS DOM
   * ========================================================================= */

  function loadChecklistState(ficheKey) {
    try {
      if (typeof sessionStorage === "undefined") return {};
      return JSON.parse(sessionStorage.getItem("fc_chk_" + ficheKey) || "{}");
    } catch (_) {
      return {};
    }
  }

  function saveChecklistState(ficheKey, state) {
    try {
      if (typeof sessionStorage === "undefined") return;
      sessionStorage.setItem("fc_chk_" + ficheKey, JSON.stringify(state));
    } catch (_) {}
  }

  function injectStyles() {
    if (typeof document === "undefined" || document.getElementById("fc-styles")) return;
    const st = document.createElement("style");
    st.id = "fc-styles";
    st.textContent = `
.fc-hub{display:flex;flex-wrap:wrap;gap:8px;justify-content:center;margin:14px 0 6px}
.fc-btn,.fc-barre button{font:800 13.5px/1.2 var(--titre);color:var(--noir);background:linear-gradient(180deg,#fff,var(--vifclair));border:1px solid var(--pale2);border-radius:12px;padding:8px 13px;cursor:pointer;box-shadow:0 2px 0 var(--pale2);transition:transform .14s,background .14s}
.fc-btn:hover,.fc-barre button:hover{transform:translateY(-2px);background:linear-gradient(135deg,var(--pale),var(--vifclair))}
.fc-barre{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 14px;padding:10px 12px;border-radius:14px;background:#f5f8fc;border:1px solid var(--bord);align-items:center}
.fc-barre .fc-barre-lbl{font:800 12px "Atkinson Hyperlegible Mono",monospace;text-transform:uppercase;color:var(--fonce);letter-spacing:.05em;margin-right:4px}
.fc-exam-link{border-bottom:2px solid var(--bleu);color:var(--bleu);font-weight:800;cursor:pointer;background:none;padding:0 1px;border-top:0;border-left:0;border-right:0;font-family:inherit;font-size:inherit}
.fc-exam-link:hover{background:#eef5ff;border-radius:4px}
.fc-syn-inline{background:linear-gradient(135deg,#fff,var(--vifclair));border:1px solid var(--pale2);border-left:6px solid var(--noir);border-radius:20px;padding:20px 26px;margin:22px 0;box-shadow:0 14px 28px -22px rgba(11,18,32,.35)}
.fc-syn-inline h3{margin:0 0 10px;font:800 20px/1.25 var(--titre);color:var(--noir);font-style:normal}
dialog.fc-dlg{border:0;border-radius:22px;padding:0;max-width:1060px;width:95vw;max-height:92vh;background:#fff;color:var(--texte);box-shadow:0 32px 90px rgba(11,18,32,.42);overflow:hidden}
dialog.fc-dlg[open]{display:flex;flex-direction:column}
dialog.fc-dlg::backdrop{background:rgba(11,18,32,.62);backdrop-filter:blur(3px)}
.fc-tete{padding:16px 22px;background:linear-gradient(135deg,#fff,var(--vifclair));border-bottom:1px solid var(--pale2);display:flex;justify-content:space-between;gap:12px;align-items:flex-start}
.fc-tete h3{margin:2px 0 0;font:800 22px/1.2 var(--titre);color:var(--noir);font-style:normal}
.fc-badge{font:800 11.5px "Atkinson Hyperlegible Mono",monospace;text-transform:uppercase;letter-spacing:.06em;color:var(--fonce)}
.fc-sous{font-size:13.5px;color:var(--n3);margin-top:3px;font-weight:600}
.fc-tablist{display:grid;grid-template-columns:repeat(var(--fc-n,5),minmax(0,1fr));gap:6px;padding:10px 16px;background:#f5f8fc;border-bottom:1px solid var(--bord)}
.fc-tab{font:800 12.5px/1.25 var(--titre);color:var(--n2);background:#fff;border:1px solid var(--bord);border-radius:11px;padding:9px 8px;cursor:pointer;text-align:center;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;transition:background .15s,border-color .15s}
.fc-tab:hover:not(.is-disabled){border-color:var(--vif);background:var(--vifclair)}
.fc-tab.is-active{background:var(--noir);color:#fff;border-color:var(--noir);box-shadow:0 6px 14px -8px rgba(11,18,32,.55)}
.fc-tab.is-disabled{background:#eef2f7;color:#7b8798;border-style:dashed;opacity:.75}
.fc-tab .fc-nd{font:700 10px "Atkinson Hyperlegible Mono",monospace;text-transform:uppercase;color:#7b8798}
.fc-tab.is-active .fc-nd{color:#dbe4f0}
.fc-corps{padding:18px 22px 24px;overflow-y:auto;flex:1;background:#fff}
.fc-panel[hidden]{display:none}
.fc-grid2{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.fc-box,.fc-box-ok,.fc-box-warn,.fc-box-annot,.fc-buts-head,.fc-card{border-radius:14px;padding:12px 15px;border:1px solid var(--bord);background:#fcfdff}
.fc-box-ok{background:#f3fbf7;border-color:#bfe5d1;border-left:5px solid #0f7a4b}
.fc-box-warn{background:#fff7f5;border-color:#f6c7be;border-left:5px solid var(--rouge)}
.fc-box-annot{background:#fff5f7;border-color:#f2b8c4;border-left:5px solid #b00020}
.fc-buts-head{background:linear-gradient(135deg,var(--vifclair),#fff);border-color:var(--pale2);border-left:6px solid var(--vif)}
.fc-card{margin-bottom:12px}.fc-card.is-focus{outline:2px solid var(--vif);background:var(--vifclair)}
.fc-card-red{border-left:5px solid var(--rouge);background:#fff8f8}
.fc-card-syn{border-left:5px solid var(--noir)}
.fc-card-top{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;font-size:16px;color:var(--noir)}
.fc-q-patient{background:#eef5ff;border:1px solid #c9dffb;border-radius:11px;padding:9px 12px;margin-bottom:10px}
.fc-q-patient p{margin:3px 0 0;font-weight:700;color:var(--noir);text-align:left}
.fc-lbl{display:block;font:800 11.5px "Atkinson Hyperlegible Mono",monospace;text-transform:uppercase;letter-spacing:.05em;color:var(--fonce);margin-bottom:5px}
.fc-meta-row{display:flex;flex-wrap:wrap;gap:12px;font-size:13.5px;margin-top:8px;padding-top:8px;border-top:1px dashed var(--bord)}
.fc-warn{color:var(--rouge)}
.fc-muted{color:#4b5d6e;font-size:13.5px}
.fc-pill{display:inline-block;font:700 11.5px "Atkinson Hyperlegible Mono",monospace;background:var(--vifclair);border:1px solid var(--pale2);color:var(--noir);border-radius:999px;padding:1px 8px}
.fc-pill-red{display:inline-block;font:800 11px "Atkinson Hyperlegible Mono",monospace;background:#fde7e9;border:1px solid #f6b8bf;color:var(--rouge);border-radius:999px;padding:2px 8px}
.fc-rang{display:inline-grid;place-items:center;min-width:24px;height:24px;padding:0 6px;border-radius:7px;background:var(--noir);color:#fff;font:800 12px "Atkinson Hyperlegible Mono",monospace;margin-right:4px}
.fc-note{margin:10px 0 0;padding:8px 12px;border-radius:10px;background:#f5f8fc;border:1px solid var(--bord);font-size:14px}
.fc-subh{font:800 15px var(--titre);color:var(--noir);margin:14px 0 6px;text-transform:uppercase;letter-spacing:.03em}
.fc-tab-wrap{overflow-x:auto;border:1px solid var(--bord);border-radius:12px;margin:6px 0}
.fc-tab-wrap table{width:100%;border-collapse:collapse;font-size:13.5px}
.fc-tab-wrap th{background:#11192a;color:#fff;padding:7px 10px;text-align:left}
.fc-tab-wrap td{padding:7px 10px;border-bottom:1px solid var(--bord);vertical-align:top}
.fc-dose{color:var(--bleu);font-weight:700}
.fc-mini-btn{font:800 12px var(--titre);color:var(--bleu);background:#eef5ff;border:1px solid #c5dcfb;border-radius:8px;padding:3px 8px;cursor:pointer;margin-left:4px}
.fc-mini-btn:hover{background:#dcebff}
.fc-empty{text-align:center;padding:28px 18px;background:#f7f9fc;border:1px dashed var(--bord);border-radius:16px;color:#4b5d6e}
.fc-lesion-box{margin-top:12px;padding:12px;border:1px solid var(--bord);border-radius:14px;background:#f9fbfe}
.fc-clin-img{max-width:100%;max-height:260px;border-radius:10px;display:block;margin:6px auto;border:1px solid var(--bord)}
.fc-pair-picker{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-bottom:10px;padding:8px 12px;background:#fff;border:1px solid var(--pale2);border-radius:12px;font-size:13.5px}
.fc-pair-select{flex:1;min-width:220px;font:700 13.5px var(--titre);color:var(--noir);background:#f9fbfe;border:1px solid var(--bord);border-radius:9px;padding:6px 10px}
.fc-compare-head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-bottom:12px;padding:10px 14px;background:#f5f8fc;border:1px solid var(--bord);border-radius:14px}
.fc-compare-head p{margin:0;flex:1;min-width:220px;font-size:14px;text-align:left}
.fc-btn-annot{font:800 14px var(--titre);color:#fff;background:#b00020;border:2px solid #8a0018;border-radius:12px;padding:9px 15px;cursor:pointer;box-shadow:0 4px 12px -4px rgba(176,0,32,.55);transition:transform .12s,background .12s}
.fc-btn-annot:hover{transform:translateY(-1px);background:#94001b}
.fc-btn-annot[aria-pressed="true"]{background:var(--noir);border-color:var(--noir)}
.fc-compare-grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.fc-cliche-card{margin:0;border:1px solid var(--bord);border-radius:14px;padding:10px;background:#fcfdff}
.fc-cliche-card figcaption{font-size:13.5px;margin-bottom:8px;color:var(--noir)}
.fc-cliche-frame{position:relative;border-radius:10px;overflow:hidden;background:#0e1522;min-height:220px;display:grid;place-items:center}
.fc-cliche-frame img{width:100%;height:auto;max-height:340px;object-fit:contain;display:block}
.fc-img-placeholder{padding:26px 14px;text-align:center;color:#5a6b82;font-weight:700;font-size:13.5px;border:1px dashed #cbd5e1;border-radius:10px;width:100%}
.fc-img-dark{color:#d2dceb;border-color:#3b4a62;background:#131c2b;min-height:200px;display:grid;place-content:center}
.fc-overlay-layer{position:absolute;inset:0;pointer-events:none}
.fc-overlay-layer[hidden]{display:none}
.fc-repere{position:absolute;border:2px dashed #b00020;background:rgba(176,0,32,.09);box-shadow:0 0 0 1px rgba(255,255,255,.55)}
.fc-rep-num{position:absolute;top:-11px;left:-11px;width:22px;height:22px;border-radius:50%;background:#b00020;color:#fff;font:800 12px "Atkinson Hyperlegible Mono",monospace;display:grid;place-items:center;border:2px solid #fff}
.fc-annot-reveal{margin-top:14px}
.fc-annot-reveal[hidden]{display:none}
.fc-diag-banner{padding:9px 14px;border-radius:11px;background:#fde7ec;border:1px solid #f2b8c4;color:#7a0016;margin-bottom:10px;font-size:14.5px}
.fc-rep-list{list-style:none;padding:0;margin:6px 0 0}
.fc-rep-list li{margin:6px 0;display:flex;gap:8px;align-items:flex-start}
.fc-rep-badge{flex:none;width:22px;height:22px;border-radius:50%;background:#b00020;color:#fff;font:800 12px "Atkinson Hyperlegible Mono",monospace;display:grid;place-items:center}
.fc-legende{font-size:13px;color:var(--n2);margin:8px 0 2px;text-align:left}
.fc-src-img{font-size:11.5px;color:#5a6b82}
.fc-chk-box{border:1px solid var(--bord);border-radius:14px;padding:12px 15px;background:#fcfdff}
.fc-chk-top{display:flex;justify-content:space-between;align-items:center;margin-bottom:8px}
.fc-chk-score{font:800 12.5px "Atkinson Hyperlegible Mono",monospace;color:#0f7a4b;background:#e8f7ef;padding:3px 9px;border-radius:999px}
.fc-chk-row{display:flex;gap:10px;align-items:flex-start;padding:7px 8px;border-radius:10px;cursor:pointer;border-bottom:1px solid #eef2f7}
.fc-chk-row:hover{background:#f5f8fc}
.fc-chk-row input{margin-top:3px;width:17px;height:17px;accent-color:#0f7a4b;flex:none}
@media (max-width:860px){
  .fc-tablist{grid-template-columns:repeat(auto-fit,minmax(130px,1fr))}
  .fc-grid2,.fc-compare-grid{grid-template-columns:1fr}
  dialog.fc-dlg{width:98vw;max-height:94vh;border-radius:16px}
  .fc-corps{padding:14px}
}
@media print{
  .fc-hub,.fc-barre,dialog.fc-dlg{display:none!important}
  .fc-syn-inline{box-shadow:none;break-inside:avoid-page}
}`;
    document.head.appendChild(st);
  }

  function getOrCreateDialog() {
    let dlg = document.getElementById("fc-dlg");
    if (!dlg) {
      dlg = document.createElement("dialog");
      dlg.id = "fc-dlg";
      dlg.className = "fc-dlg";
      document.body.appendChild(dlg);
    }
    return dlg;
  }

  function bindDialogInteractions(dlg, modele, ficheKey, currentMod) {
    const closeBtn = dlg.querySelector(".fc-close");
    if (closeBtn) closeBtn.onclick = () => dlg.close();

    // Navigation onglets (clic + clavier ArrowLeft / ArrowRight / Home / End)
    const tabs = Array.from(dlg.querySelectorAll('[role="tab"]'));
    const panels = Array.from(dlg.querySelectorAll('[role="tabpanel"]'));

    function activateTab(idx, focusTab) {
      tabs.forEach(function (t, i) {
        const on = i === idx;
        t.classList.toggle("is-active", on);
        t.setAttribute("aria-selected", on ? "true" : "false");
        t.setAttribute("tabindex", on ? "0" : "-1");
      });
      panels.forEach(function (p, i) {
        const on = i === idx;
        p.classList.toggle("is-active", on);
        if (on) p.removeAttribute("hidden");
        else p.setAttribute("hidden", "");
      });
      if (focusTab && tabs[idx]) tabs[idx].focus();
    }

    tabs.forEach(function (t, i) {
      t.onclick = () => activateTab(i, false);
      t.onkeydown = function (e) {
        if (e.key === "ArrowRight") {
          e.preventDefault();
          activateTab((i + 1) % tabs.length, true);
        } else if (e.key === "ArrowLeft") {
          e.preventDefault();
          activateTab((i - 1 + tabs.length) % tabs.length, true);
        } else if (e.key === "Home") {
          e.preventDefault();
          activateTab(0, true);
        } else if (e.key === "End") {
          e.preventDefault();
          activateTab(tabs.length - 1, true);
        }
      };
    });

    // Bouton auto-exercice Imagerie : « Observer puis voir l'annotation »
    const btnAnnot = dlg.querySelector("[data-fc-toggle-annot]");
    if (btnAnnot) {
      btnAnnot.onclick = function () {
        const active = btnAnnot.getAttribute("aria-pressed") === "true";
        const next = !active;
        btnAnnot.setAttribute("aria-pressed", next ? "true" : "false");
        btnAnnot.textContent = next ? "🙈 Masquer l'annotation (mode auto-exercice)" : "👁 Observer puis voir l'annotation";
        const overlay = dlg.querySelector("[data-fc-overlay]");
        const reveal = dlg.querySelector("[data-fc-annot-reveal]");
        const stateLbl = dlg.querySelector("[data-fc-patho-state]");
        const img = dlg.querySelector("[data-fc-patho-img]");
        if (overlay) {
          if (next) overlay.removeAttribute("hidden");
          else overlay.setAttribute("hidden", "");
        }
        if (reveal) {
          if (next) reveal.removeAttribute("hidden");
          else reveal.setAttribute("hidden", "");
        }
        if (stateLbl) stateLbl.textContent = next ? "Annoté (#b00020)" : "Non annoté (auto-exercice)";
        if (img) {
          const targetSrc = next ? btnAnnot.dataset.srcAnnote : btnAnnot.dataset.srcBrut;
          if (targetSrc && img.getAttribute("src") !== targetSrc) img.setAttribute("src", targetSrc);
        }
      };
    }

    // Sélecteur de paire d'imagerie multi-cas du SSP (#19)
    const pairSel = dlg.querySelector("[data-fc-pair-select]");
    if (pairSel && currentMod) {
      pairSel.onchange = function () {
        const nextIdx = Number(pairSel.value) || 0;
        ouvrirModalite(currentMod, modele, ficheKey, nextIdx, 3);
      };
    }

    // Boutons internes ouvrant une fenêtre de modalité depuis le bilan par But
    dlg.querySelectorAll("[data-fc-open-mod]").forEach(function (btn) {
      btn.onclick = function () {
        const modId = btn.dataset.fcOpenMod;
        const mod = (modele.explorations.fenetres_modalites || []).find((m) => m.id === modId);
        if (mod) ouvrirModalite(mod, modele, ficheKey);
      };
    });

    // Checklist interactive de sortie CH
    const chks = Array.from(dlg.querySelectorAll("[data-fc-chk]"));
    if (chks.length) {
      chks.forEach(function (inp) {
        inp.onchange = function () {
          const st = loadChecklistState(ficheKey);
          st[inp.dataset.fcChk] = inp.checked;
          saveChecklistState(ficheKey, st);
          const done = chks.filter((c) => c.checked).length;
          const sc = dlg.querySelector("[data-fc-chk-score]");
          if (sc) sc.textContent = `${done} / ${chks.length} validés`;
        };
      });
    }
  }

  function openModal(html, modele, ficheKey, currentMod, initialTabIdx) {
    const dlg = getOrCreateDialog();
    dlg.innerHTML = html;
    bindDialogInteractions(dlg, modele, ficheKey, currentMod);
    if (typeof initialTabIdx === "number" && initialTabIdx > 0) {
      const targetTab = dlg.querySelector('[data-fc-tab="' + initialTabIdx + '"]');
      if (targetTab) targetTab.click();
    }
    if (typeof dlg.showModal === "function") {
      if (!dlg.open) dlg.showModal();
    } else {
      dlg.setAttribute("open", "");
    }
  }

  function ouvrirModalite(mod, modele, ficheKey, selectedPairIdx, initialTabIdx) {
    openModal(renderModaliteModal(mod, selectedPairIdx), modele, ficheKey, mod, initialTabIdx);
  }

  function linkExamTermsInSection(secEl, modalites, onOpen) {
    if (!secEl || !modalites || !modalites.length) return;
    const paras = secEl.querySelectorAll("p");
    for (const mod of modalites) {
      const kws = (mod.mots_cles || []).filter((k) => String(k).length >= 2);
      for (const kw of kws) {
        const re = new RegExp("\\b(" + String(kw).replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ")\\b", "i");
        let done = false;
        for (const p of paras) {
          if (done) break;
          // Parcourir uniquement les nœuds texte pour ne jamais casser .why
          const walker = document.createTreeWalker(p, NodeFilter.SHOW_TEXT);
          let node;
          while ((node = walker.nextNode())) {
            if (node.parentElement && node.parentElement.closest(".why,.fc-exam-link")) continue;
            const m = re.exec(node.nodeValue);
            if (m) {
              const before = node.nodeValue.slice(0, m.index);
              const matchTxt = m[1];
              const after = node.nodeValue.slice(m.index + matchTxt.length);
              const frag = document.createDocumentFragment();
              if (before) frag.appendChild(document.createTextNode(before));
              const btn = document.createElement("button");
              btn.type = "button";
              btn.className = "fc-exam-link";
              btn.textContent = matchTxt;
              btn.title = "Ouvrir la fenêtre de modalité : " + mod.titre;
              btn.onclick = () => onOpen(mod);
              frag.appendChild(btn);
              if (after) frag.appendChild(document.createTextNode(after));
              node.parentNode.replaceChild(frag, node);
              done = true;
              break;
            }
          }
        }
      }
    }
  }

  /* =========================================================================
   * 4. MONTAGE NON-INTRUSIF DANS lecteur.html
   * ========================================================================= */

  function monter(d, fi) {
    if (typeof document === "undefined" || !d) return null;
    injectStyles();

    const art = document.getElementById("art");
    if (!art) return null;

    const modele = preparerModele(d);
    const ficheKey = ((d.meta && d.meta.code_profiles) || "SSP") + "_" + ((fi && fi.id) || "fiche");

    // Chargement non bloquant de l'index imagerie Comité 4 (cache singleton)
    if (!_imagerieIndex) {
      chargerImagerieIndex().then(function (idx) {
        if (!idx) return;
        const fresh = preparerModele(d);
        modele.ippa = fresh.ippa;
        modele.explorations = fresh.explorations;
      });
    }

    // 1) Hub discret sous l'en-tête .ent
    const ent = art.querySelector(".ent");
    if (ent) {
      const hub = document.createElement("div");
      hub.className = "fc-hub";
      hub.innerHTML = `
        <button type="button" class="fc-btn" data-fc-act="anamnese">💬 Anamnèse ECOS (#17)</button>
        <button type="button" class="fc-btn" data-fc-act="ippa">🩺 Status IPPA · 5 onglets (#18)</button>
        <button type="button" class="fc-btn" data-fc-act="bilan">🧪 Explorations par But (#19)</button>
        <button type="button" class="fc-btn" data-fc-act="pec">🏥 Prise en charge globale CH · 5 onglets (#20)</button>`;
      ent.insertAdjacentElement("afterend", hub);
      hub.querySelector('[data-fc-act="anamnese"]').onclick = () => openModal(renderAnamneseModal(modele.anamnese), modele, ficheKey);
      hub.querySelector('[data-fc-act="ippa"]').onclick = () => openModal(renderIPPAModal(modele.ippa), modele, ficheKey);
      hub.querySelector('[data-fc-act="bilan"]').onclick = () => openModal(renderBilanParButModal(modele.explorations), modele, ficheKey);
      hub.querySelector('[data-fc-act="pec"]').onclick = () => openModal(renderPECModal(modele.pec, ficheKey), modele, ficheKey);
    }

    // 2) Section 4 : barre Anamnèse ECOS + signes cliquables
    const s4El = document.getElementById("p4");
    if (s4El) {
      const b4 = document.createElement("div");
      b4.className = "fc-barre";
      const topTriplets = (modele.anamnese.triplets_anamnese || []).slice(0, 4);
      b4.innerHTML = `<span class="fc-barre-lbl">CS ECOS</span><button type="button" data-fc-open-anamn>💬 Questions patient « … ? » & Mécanismes</button>` +
        topTriplets.map((t, i) => `<button type="button" data-fc-trip="${i}">ⓘ ${esc(t.signe)}</button>`).join("");
      const h2 = s4El.querySelector("h2");
      if (h2) h2.insertAdjacentElement("afterend", b4);
      b4.querySelector("[data-fc-open-anamn]").onclick = () => openModal(renderAnamneseModal(modele.anamnese), modele, ficheKey);
      b4.querySelectorAll("[data-fc-trip]").forEach((btn) => {
        btn.onclick = () => openModal(renderAnamneseModal(modele.anamnese, Number(btn.dataset.fcTrip)), modele, ficheKey);
      });
    }

    // 3) Section 5 : barre IPPA 5 onglets + Synthèse des syndromes en clôture Anamnèse + Status
    const s5El = document.getElementById("p5");
    if (s5El) {
      const b5 = document.createElement("div");
      b5.className = "fc-barre";
      b5.innerHTML = `<span class="fc-barre-lbl">Status IPPA</span><button type="button" data-fc-open-ippa>🩺 Ouvrir la fenêtre Examen physique (5 onglets symétriques)</button>`;
      const h2 = s5El.querySelector("h2");
      if (h2) h2.insertAdjacentElement("afterend", b5);
      b5.querySelector("[data-fc-open-ippa]").onclick = () => openModal(renderIPPAModal(modele.ippa), modele, ficheKey);

      const syns = modele.anamnese.synthese_syndromes || [];
      if (syns.length) {
        const synBox = document.createElement("div");
        synBox.className = "fc-syn-inline";
        synBox.id = "fc-synthese-syndromes";
        synBox.innerHTML = `<h3>🧩 Synthèse des syndromes cliniques (avant examens complémentaires)</h3>${renderSyndromesHtml(syns)}`;
        s5El.insertAdjacentElement("afterend", synBox);
      }
    }

    // 4) Section 9 : barre Bilan par But + puces de modalités + mots cliquables dans le texte
    const s9El = document.getElementById("p9");
    if (s9El) {
      const mods = modele.explorations.fenetres_modalites || [];
      const b9 = document.createElement("div");
      b9.className = "fc-barre";
      const iconFor = { fonctionnel: "⚡", biologie: "🧬", imagerie: "🩻" };
      b9.innerHTML = `<span class="fc-barre-lbl">Paraclinique</span><button type="button" data-fc-open-but>🧪 Bilan structuré par But</button>` +
        mods.map((m, i) => `<button type="button" data-fc-mod-idx="${i}">${iconFor[m.type_modalite] || "🔬"} ${esc(m.titre)}</button>`).join("");
      const h2 = s9El.querySelector("h2");
      if (h2) h2.insertAdjacentElement("afterend", b9);
      b9.querySelector("[data-fc-open-but]").onclick = () => openModal(renderBilanParButModal(modele.explorations), modele, ficheKey);
      b9.querySelectorAll("[data-fc-mod-idx]").forEach((btn) => {
        btn.onclick = () => {
          const curMods = (modele.explorations && modele.explorations.fenetres_modalites) || mods;
          const target = curMods[Number(btn.dataset.fcModIdx)] || mods[Number(btn.dataset.fcModIdx)];
          if (target) ouvrirModalite(target, modele, ficheKey);
        };
      });
      linkExamTermsInSection(s9El, mods, (mod) => {
        const curMods = (modele.explorations && modele.explorations.fenetres_modalites) || mods;
        const live = curMods.find((m) => m.id === mod.id) || mod;
        ouvrirModalite(live, modele, ficheKey);
      });
    }

    // 5) Section 10 (ou 11) : barre Prise en charge globale CH (5 onglets)
    const s10El = document.getElementById("p10") || document.getElementById("p11");
    if (s10El) {
      const b10 = document.createElement("div");
      b10.className = "fc-barre";
      b10.innerHTML = `<span class="fc-barre-lbl">PEC Globale CH</span><button type="button" data-fc-open-pec>🏥 Ouvrir la Prise en charge globale CH (5 onglets · Social/Droit/Sortie)</button>`;
      const h2 = s10El.querySelector("h2");
      if (h2) h2.insertAdjacentElement("afterend", b10);
      b10.querySelector("[data-fc-open-pec]").onclick = () => openModal(renderPECModal(modele.pec, ficheKey), modele, ficheKey);
    }

    return modele;
  }

  return {
    VERSION: VERSION,
    COULEUR_ANNOTATION: COULEUR_ANNOTATION,
    IPPA_ORDRE: IPPA_ORDRE,
    MODALITE_TABS: MODALITE_TABS,
    PEC_TABS: PEC_TABS,
    setImagerieIndex: setImagerieIndex,
    getImagerieIndex: getImagerieIndex,
    chargerImagerieIndex: chargerImagerieIndex,
    preparerModele: preparerModele,
    renderAnamneseModal: renderAnamneseModal,
    renderIPPAModal: renderIPPAModal,
    renderBilanParButModal: renderBilanParButModal,
    renderModaliteModal: renderModaliteModal,
    renderPECModal: renderPECModal,
    monter: monter
  };
});
