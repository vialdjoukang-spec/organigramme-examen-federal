/* fenetres-cliniques.js — Comité 3 v2.0 : Moteur de Fenêtres d'Extension Substantielle à Onglets Symétriques (#17–#20)
 * 100 % rétro-compatible avec les fiches 14 points de lecteur.html (Claude) ET cours_ssp_individuel.html.
 * Supporte les shards lazy-loaded <BASE>fenetres_ssp/<CODE_PROFILES>.json (schema efmh-fenetres-ssp-v2)
 * et l'index iconographique v2 imagerie_ssp_index.json (lesions_ippa[], paires_imagerie[], medias_paracliniques_v2[]).
 * Zéro régression visuelle (/obsession) : Atkinson Hyperlegible Next, fonds clairs, variables CSS originelles avec fallbacks.
 * Jamais de SVG pour les images médicales : superpositions CSS/HTML 2px dashed #b00020. Zéro balise <i>/<em>.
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

  const VERSION = "2.0.0";
  const COULEUR_ANNOTATION = "#b00020";

  let _imagerieIndex = null;
  let _imageriePromise = null;
  const _shardCache = new Map();
  const _shardPromises = new Map();

  function getBaseUrl() {
    let base = "./";
    if (typeof window !== "undefined" && typeof window.FENETRES_CLINIQUES_BASE_URL === "string" && window.FENETRES_CLINIQUES_BASE_URL.trim()) {
      base = window.FENETRES_CLINIQUES_BASE_URL.trim();
    }
    return base.endsWith("/") ? base : base + "/";
  }

  function resolveMediaUrl(url) {
    const u = String(url || "").trim();
    if (!u) return "";
    if (/^(https?:|data:|blob:|\/)/i.test(u)) return u;
    if (u.startsWith("./media_clinique_fenetres/") || u.startsWith("media_clinique_fenetres/")) {
      return getBaseUrl() + u.replace(/^\.\//, "");
    }
    return u;
  }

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
    const targetUrl = url || (getBaseUrl() + "imagerie_ssp_index.json");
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

  function setShardCache(code, shard) {
    const c = String(code || "").trim();
    if (!c) return null;
    if (shard && typeof shard === "object") {
      _shardCache.set(c, shard);
      return shard;
    }
    _shardCache.delete(c);
    return null;
  }

  function getShardCache(code) {
    const c = String(code || "").trim();
    return c ? (_shardCache.get(c) || null) : null;
  }

  function chargerShardSSP(code, baseUrl) {
    const c = String(code || "").trim();
    if (!c) return Promise.resolve(null);
    if (_shardCache.has(c)) return Promise.resolve(_shardCache.get(c));
    if (_shardPromises.has(c)) return _shardPromises.get(c);
    if (typeof fetch !== "function") return Promise.resolve(null);
    const b = baseUrl ? (baseUrl.endsWith("/") ? baseUrl : baseUrl + "/") : getBaseUrl();
    const targetUrl = b + "fenetres_ssp/" + encodeURIComponent(c) + ".json";
    const p = fetch(targetUrl)
      .then(function (r) {
        if (!r || !r.ok) return null;
        return r.json();
      })
      .then(function (data) {
        if (data && typeof data === "object" && data.fiches && typeof data.fiches === "object") {
          _shardCache.set(c, data);
          return data;
        }
        return null;
      })
      .catch(function () {
        return null;
      });
    _shardPromises.set(c, p);
    return p;
  }

  function resolveFicheId(d, fi) {
    if (typeof fi === "string" && fi.trim()) return fi.trim();
    if (fi && typeof fi === "object" && fi.id) return String(fi.id).trim();
    if (d && d.meta && (d.meta.fiche_id || d.meta.id)) return String(d.meta.fiche_id || d.meta.id).trim();
    return "Phase_A";
  }

  function getShardFenetresForFiche(d, fi) {
    const code = String((d && d.meta && d.meta.code_profiles) || "").trim();
    if (!code) return null;
    const shard = _shardCache.get(code);
    if (!shard || !shard.fiches) return null;
    const fid = resolveFicheId(d, fi);
    return shard.fiches[fid] || shard.fiches[fid.replace(/\.json$/i, "")] || shard.fiches.Phase_A || null;
  }

  function getEffectiveFenetresBlock(d, fi, key) {
    const inline = d && d.fenetres_cliniques && d.fenetres_cliniques[key];
    if (inline && typeof inline === "object") return { data: inline, source: "natif" };
    const shardFiche = getShardFenetresForFiche(d, fi);
    if (shardFiche && shardFiche[key] && typeof shardFiche[key] === "object") {
      return { data: shardFiche[key], source: "shard_v2" };
    }
    return null;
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

  function selectRankedLesionsForFiche(d) {
    const entry = getSspImagerieEntry(d);
    const list = (entry && entry.lesions_ippa) || [];
    if (!list.length) return [];
    const titreDiag = String((d && d.meta && d.meta.titre) || "").split(" — ")[0].trim();
    const diagNorm = normText(titreDiag);
    const diagTokens = tokenizeDiag(titreDiag);
    return list
      .map(function (item, idx) {
        const hay = (item.titre_signe || item.titre || "") + " " + ((item.diagnostics || []).join(" "));
        const sc = scoreImagerieMatch(hay, diagTokens, diagNorm, Boolean(item.url), false, false, false);
        return { item: item, score: sc, idx: idx };
      })
      .sort(function (a, b) {
        if (b.score !== a.score) return b.score - a.score;
        return a.idx - b.idx;
      })
      .map(function (x) { return x.item; });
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
        src: resolveMediaUrl(norm.url || norm.src || ""),
        local_ref: norm.local_ref || "",
        titre: norm.titre || "Cliché normal de référence",
        legende: norm.legende || "Référence anatomique saine à comparer point par point avant toute conclusion.",
        source: norm.source || "Banque normale Comité 4"
      },
      cliche_pathologique_brut: {
        src: resolveMediaUrl(patho.url || patho.src || ""),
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

  const VALID_IPPA_KEYS = new Set(["inspection", "palpation", "percussion", "auscultation", "manoeuvres_speciales"]);

  function normalizeLesionItem(raw) {
    if (!raw || typeof raw !== "object") return null;
    const url = resolveMediaUrl(raw.url || raw.src || "");
    return {
      url: url,
      titre_signe: raw.titre_signe || raw.titre || raw.legende || "Photographie clinique de la lésion",
      description_semiologique: raw.description_semiologique || raw.repere || (Array.isArray(raw.diagnostics) ? raw.diagnostics.slice(0, 3).join(" · ") : "") || "",
      variantes_phototypes_stades: raw.variantes_phototypes_stades || "",
      diagnostic_differentiel_visuel: raw.diagnostic_differentiel_visuel || "",
      credit_licence: raw.credit_licence || raw.source || raw.licence || "Banque Comité 4",
      source_type: raw.source_type === "ia_photorealiste" ? "ia_photorealiste" : "open_access",
      local_ref: raw.local_ref || "",
      comite4_id: raw.comite4_id || raw.id || ""
    };
  }

  function enrichirIPPAAvecIndex(ippa, d) {
    if (!ippa || !ippa.onglets) return ippa;
    const ongs = ippa.onglets;

    // Normaliser galerie_lesions[] et image_lesion existants sur chaque onglet
    for (const k of Object.keys(ongs)) {
      const o = ongs[k];
      if (!o || typeof o !== "object") continue;
      const gal = [];
      const seenUrls = new Set();
      if (Array.isArray(o.galerie_lesions)) {
        for (const item of o.galerie_lesions) {
          const norm = normalizeLesionItem(item);
          if (!norm) continue;
          const dedupKey = norm.url || ("id:" + norm.comite4_id + ":" + norm.titre_signe);
          if (!seenUrls.has(dedupKey)) {
            seenUrls.add(dedupKey);
            gal.push(norm);
          }
        }
      }
      if (o.image_lesion && (o.image_lesion.src || o.image_lesion.url || o.image_lesion.legende || o.image_lesion.local_ref)) {
        const norm = normalizeLesionItem(o.image_lesion);
        if (norm) {
          const dedupKey = norm.url || ("id:" + norm.comite4_id + ":" + norm.titre_signe);
          if (!seenUrls.has(dedupKey)) {
            seenUrls.add(dedupKey);
            gal.push(norm);
          }
        }
      }
      o.galerie_lesions = gal;
    }

    // Fusionner les clichés de imagerie_ssp_index.json v2 (multi-clichés par onglet, sans écraser galerie_lesions[])
    const lesions = selectRankedLesionsForFiche(d);
    if (!lesions.length) return ippa;

    for (const lesion of lesions) {
      const rawKey = String(lesion.onglet_ippa || lesion.temps_ippa || "inspection").trim();
      let targetKey = VALID_IPPA_KEYS.has(rawKey) ? rawKey : "inspection";
      if (!ongs[targetKey]) {
        const metaOrd = IPPA_ORDRE.find(function (x) { return x.cle === targetKey; });
        ongs[targetKey] = {
          titre_onglet: metaOrd ? metaOrd.label : targetKey,
          non_discriminant: false,
          positionnement_patient: "Positionnement adapté et exposition respectueuse pour l'observation de la lésion.",
          geste_semiologique: "Observation systématique de la lésion clinique et comparaison bilatérale.",
          signes_positifs: [{ signe: lesion.titre_signe || lesion.titre || "Signe clinique" }],
          signes_negatifs: [{ signe: "Absence de signe de gravité locale ou de surinfection." }],
          pieges: ["Toujours corréler l'aspect visuel à l'anamnèse complète."],
          galerie_lesions: []
        };
      }
      const o = ongs[targetKey];
      if (o.non_discriminant) {
        o.non_discriminant = false;
        if (!o.positionnement_patient && !o.position_patient) {
          o.positionnement_patient = "Positionnement adapté et exposition respectueuse pour l'observation de la lésion.";
        }
        if (!o.geste_semiologique) {
          o.geste_semiologique = "Observation systématique et comparaison bilatérale.";
        }
        if (!Array.isArray(o.signes_positifs) || !o.signes_positifs.length) {
          o.signes_positifs = [{ signe: lesion.titre_signe || lesion.titre || "Signe clinique documenté" }];
        }
      }
      o.galerie_lesions = Array.isArray(o.galerie_lesions) ? o.galerie_lesions : [];
      const norm = normalizeLesionItem(lesion);
      if (!norm) continue;
      const already = o.galerie_lesions.some(function (x) {
        return (norm.url && x.url === norm.url) || (norm.comite4_id && x.comite4_id === norm.comite4_id);
      });
      if (!already) {
        o.galerie_lesions.push(norm);
      }
    }

    return ippa;
  }

  function enrichirExplorationsAvecIndex(explorations, d) {
    if (!explorations) return explorations;
    const entry = getSspImagerieEntry(d);
    const rankedPairs = selectRankedPairsForFiche(d);
    const mediasV2 = (entry && Array.isArray(entry.medias_paracliniques_v2)) ? entry.medias_paracliniques_v2 : [];

    // 1) Enrichir fenetres_modalites[] (rétro-compatibilité v1 + paires_imagerie)
    const modalites = Array.isArray(explorations.fenetres_modalites) ? explorations.fenetres_modalites : [];
    explorations.fenetres_modalites = modalites;
    const fallbackTitre = String((d && d.meta && d.meta.titre) || "Corrélation radio-clinique");

    if (rankedPairs.length) {
      let imgMod = modalites.find(function (m) { return m.type_modalite === "imagerie"; });
      if (!imgMod) {
        imgMod = {
          id: "synth-imagerie",
          titre: "Imagerie & Morphologie comparée",
          type_modalite: "imagerie",
          mots_cles: ["radiographie", "scanner", "CT", "IRM", "échographie", "scintigraphie", "TEP", "PET", "imagerie", "endoscopie"],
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
        if (
          (!generatedEv.cliche_pathologique_annote.reperes || !generatedEv.cliche_pathologique_annote.reperes.length) &&
          evExist.cliche_pathologique_annote &&
          Array.isArray(evExist.cliche_pathologique_annote.reperes) &&
          evExist.cliche_pathologique_annote.reperes.length &&
          (explorations._source === "natif" || explorations._source === "shard_v2")
        ) {
          generatedEv.cliche_pathologique_annote.reperes = evExist.cliche_pathologique_annote.reperes;
        }
        imgMod.imagerie.entrainement_visuel_compare = generatedEv;
      }

      imgMod.imagerie.paires_disponibles = rankedPairs.slice(0, 20);
      explorations._paires_imagerie = rankedPairs.slice(0, 20);
    }

    // 2) Fusionner medias_paracliniques_v2[] par sous-modalité (positons, anapath_frottis, endoscopie, traces_fonctionnels, sediment_cristaux)
    if (mediasV2.length) {
      explorations.biologie_urines = explorations.biologie_urines || {};
      explorations.endoscopie_anapath_frottis = explorations.endoscopie_anapath_frottis || {};
      explorations.explorations_fonctionnelles_traces = explorations.explorations_fonctionnelles_traces || {};
      explorations.imagerie_positons = explorations.imagerie_positons || {};

      const bioSed = Array.isArray(explorations.biologie_urines.medias_sediment) ? explorations.biologie_urines.medias_sediment : [];
      const posList = Array.isArray(explorations.imagerie_positons.medias_positons) ? explorations.imagerie_positons.medias_positons : [];
      const endoItems = Array.isArray(explorations.endoscopie_anapath_frottis.items) ? explorations.endoscopie_anapath_frottis.items : [];
      const traceItems = Array.isArray(explorations.explorations_fonctionnelles_traces.items) ? explorations.explorations_fonctionnelles_traces.items : [];

      for (const med of mediasV2) {
        const sub = normText(med.sous_modalite || med.categorie || med.type || "");
        const u = resolveMediaUrl(med.url || med.url_image || med.url_trace || "");
        if (!u) continue;
        if (sub.includes("positon") || sub.includes("tep") || sub.includes("scinti") || sub.includes("nucleaire")) {
          if (!posList.some(function (x) { return x.url === u; })) {
            posList.push({
              url: u,
              modalite: med.modalite || "TEP / Médecine nucléaire",
              titre: med.titre || "Cliché médecine nucléaire / TEP",
              legende: med.legende || med.description || "",
              credit_licence: med.credit_licence || med.source || med.licence || "Open-Access Comité 4"
            });
          }
        } else if (sub.includes("anapath") || sub.includes("frottis") || sub.includes("endoscop") || sub.includes("histolog") || sub.includes("biops")) {
          if (!endoItems.some(function (x) { return resolveMediaUrl(x.url_image) === u; })) {
            endoItems.push({
              modalite: med.modalite || (sub.includes("endoscop") ? "Endoscopie" : "Anatomopathologie / Frottis"),
              titre: med.titre || "Cliché endoscopique / anatomopathologique",
              signes_pathognomoniques: med.signes_pathognomoniques || med.description || med.legende || "",
              diagnostic_differentiel: med.diagnostic_differentiel || "",
              url_image: u,
              legende: med.legende || med.titre || "",
              credit_licence: med.credit_licence || med.source || med.licence || "Open-Access Comité 4"
            });
          }
        } else if (sub.includes("trace") || sub.includes("fonctionnel") || sub.includes("ecg") || sub.includes("eeg") || sub.includes("efr") || sub.includes("spirom")) {
          if (!traceItems.some(function (x) { return resolveMediaUrl(x.url_trace) === u; })) {
            traceItems.push({
              examen: med.modalite || med.examen || "Tracé fonctionnel",
              indications: med.indications || med.titre || "",
              lecture_pas_a_pas: Array.isArray(med.lecture_pas_a_pas) ? med.lecture_pas_a_pas : [],
              anomalies_cles: Array.isArray(med.anomalies_cles) ? med.anomalies_cles : (med.description ? [med.description] : []),
              url_trace: u,
              legende: med.legende || med.titre || "",
              credit_licence: med.credit_licence || med.source || med.licence || "Open-Access Comité 4"
            });
          }
        } else if (sub.includes("sediment") || sub.includes("cristau") || sub.includes("urine") || sub.includes("bio")) {
          if (!bioSed.some(function (x) { return x.url === u; })) {
            bioSed.push({
              url: u,
              titre: med.titre || "Sédiment / Cristaux",
              legende: med.legende || med.description || "",
              credit_licence: med.credit_licence || med.source || med.licence || "Open-Access Comité 4"
            });
          }
        }
      }

      explorations.biologie_urines.medias_sediment = bioSed;
      explorations.imagerie_positons.medias_positons = posList;
      explorations.endoscopie_anapath_frottis.items = endoItems;
      explorations.explorations_fonctionnelles_traces.items = traceItems;
    }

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

  const MODALITES_V2_TABS = [
    { cle: "biologie_urines", label: "1. Biologie, Gazométrie & Urines" },
    { cle: "lcr_ponctions", label: "2. LCR & Ponctions" },
    { cle: "imagerie_positons", label: "3. Imagerie & TEP-Positons" },
    { cle: "endoscopie_anapath_frottis", label: "4. Endoscopie, Anapath & Frottis" },
    { cle: "explorations_fonctionnelles_traces", label: "5. Explorations Fonctionnelles" },
    { cle: "genetique_immunologie_lagh", label: "6. Génétique & Immuno CH (LAGH)" }
  ];

  const PEC_TABS = [
    "1. Filière & Buts majeurs",
    "2. Mesures générales & Pharma CH",
    "3. Non-Pharma & Transversal CH A→S",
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
        .map(function (x) { return x.trim(); })
        .filter(Boolean);
      out.push(...parts);
    }
    return out;
  }

  function findSection(d, points, keywords) {
    const secs = (d && d.sections) || [];
    for (const pt of points || []) {
      const s = secs.find(function (x) { return Number(x.point) === pt; });
      if (s) return s;
    }
    if (keywords && keywords.length) {
      for (const s of secs) {
        const t = normText(s.titre);
        if (keywords.some(function (k) { return t.includes(k); })) return s;
      }
    }
    return null;
  }

  /* =========================================================================
   * 1. NORMALISATION & SYNTHÈSE RÉTRO-COMPATIBLE (NATIF / SHARD v2 vs 14 POINTS)
   * ========================================================================= */

  function synthetiserAnamnese(d, fi) {
    const eff = getEffectiveFenetresBlock(d, fi, "anamnese_syndromes");
    if (eff) {
      return Object.assign({ _source: eff.source }, eff.data);
    }

    const s4 = findSection(d, [4], ["anamnese", "clinique"]);
    const s6 = findSection(d, [6], ["drapeau", "urgence"]);
    const s5 = findSection(d, [5], ["examen physique", "status"]);
    const s7 = findSection(d, [7], ["diagnostic positif"]);
    const s8 = findSection(d, [8], ["diagnostic differentiel"]);

    const whys4 = ((d && d.infobulles_why) || []).filter(function (w) { return Number(w.section) === (s4 ? Number(s4.point) : 4); });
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
            : "« Pouvez-vous me préciser comment cela a commencé et ce qui aggrave ou soulage ce symptôme ? »",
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
            : "« Avez-vous présenté récemment un signe d'alerte brutal (fièvre élevée, déficit neurologique, malaise, douleur brutale) ? »",
          justification: clean,
          conduite_immediate: "Exclusion immédiate d'une urgence vitale avant poursuite du bilan ambulatoire."
        });
      });
    }

    const pos = [];
    if (s4 && s4.points_cles) pos.push(...s4.points_cles.slice(0, 3));
    if (s5 && s5.points_cles) pos.push(...s5.points_cles.slice(0, 3));
    const neg = s6 && s6.points_cles ? s6.points_cles.slice(0, 2).map(function (x) { return "Absence de : " + x; }) : [];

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
      formes_typiques: (s4 && s4.points_cles ? s4.points_cles.slice(0, 3) : []),
      variantes_atypiques_terrains: [
        {
          terrain: "Sujet âgé / gériatrie",
          presentation_atypique: "Présentation pauci-symptomatique, apyrétique ou révélée par confusion aiguë / chute / déclin fonctionnel.",
          piege_raisonnement: "Retard diagnostique devant l'absence des signes cardinaux classiques.",
          element_discriminant: "Modification brutale de l'état de base, constantes vitales et biologie ciblée.",
          mecanisme: "Réserve physiologique diminuée et atténuation de la réponse fébrile/nociceptive."
        }
      ],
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

  function synthetiserIPPA(d, fi) {
    const eff = getEffectiveFenetresBlock(d, fi, "examen_physique_ippa");
    if (eff && eff.data && eff.data.onglets) {
      const cloneNatif = JSON.parse(JSON.stringify(eff.data));
      cloneNatif._source = eff.source;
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
          signes_positifs: arr.slice(0, 6).map(function (x) { return { signe: x }; }),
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

  function synthetiserExplorations(d, fi) {
    const eff = getEffectiveFenetresBlock(d, fi, "explorations_paracliniques");
    if (eff) {
      const cloneNatif = JSON.parse(JSON.stringify(eff.data));
      cloneNatif._source = eff.source;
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
          anomalies_courbes_syndromes: sents.filter(function (x) { return /\b(ecg|eeg|efr|spirom|enmg|trace|onde|segment|courbe)\b/i.test(normText(x)); }).slice(0, 4).join(" ") || "Corrélation systématique du tracé avec le tableau clinique."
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

    if (/\b(radiograph|rx|scanner|ct|tdm|irm|echograph|ultrason|doppler|scintigraph|tep|pet|endoscop|imager)\b/.test(full9)) {
      modalites.push({
        id: "synth-imagerie",
        titre: "Imagerie & Morphologie comparée",
        type_modalite: "imagerie",
        mots_cles: ["radiographie", "scanner", "CT", "IRM", "échographie", "scintigraphie", "TEP", "imagerie", "endoscopie"],
        imagerie: {
          indication_hierarchie: "Choix guidé par la hiérarchie 1re intention → Gold standard → 2e/3e intention (grossesse, IRC, allergie au contraste, Smarter Medicine CH).",
          technique_semiologie: "Lecture systématique ABCDE / plan par plan en vérifiant la qualité technique (incidence, centrage, injection).",
          syndromes_radiologiques: [
            {
              syndrome: "Orientation morphologique de la fiche",
              signes: sents.filter(function (x) { return /\b(imager|rx|radiograph|ct|scanner|irm|echo|tep|scinti)\b/i.test(normText(x)); }).slice(0, 3).join(" ") || "Rechercher les signes directs et indirects décrits en Section 9.",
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

  function synthetiserPEC(d, fi) {
    const eff = getEffectiveFenetresBlock(d, fi, "prise_en_charge_globale");
    if (eff) {
      return Object.assign({ _source: eff.source }, eff.data);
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
    const mesuresGen = ((s10 && s10.points_cles) || []).slice(0, 3).map(function (x) {
      return {
        categorie: "Mesure générale",
        mesure: String(x).split(/[:.—]/)[0].trim().slice(0, 80),
        detail: String(x)
      };
    });

    const pharmaList = pkpd.map(function (p) {
      return {
        dci: p.molecule || p.dci || p.nom || p.titre || "Molécule",
        specialite_ch: p.nom_commercial_suisse || "",
        dose_posologie: typeof p.posologie_suisse === "string" ? p.posologie_suisse : JSON.stringify(p.posologie_suisse || "Voir fiche PK/PD"),
        voie: "",
        duree: "",
        adaptations_ch: typeof p.adaptations_posologiques === "string" ? p.adaptations_posologiques : "",
        ref_aips: p.aips_numero || ""
      };
    });

    const survClin = ((s13 && s13.points_cles) || []).slice(0, 3).map(function (x) {
      return {
        parametre: String(x).split(/[:.—]/)[0].trim().slice(0, 70),
        frequence: "Selon stabilité clinique",
        signe_alerte: String(x)
      };
    });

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

  function preparerModele(d, fi) {
    return {
      anamnese: synthetiserAnamnese(d, fi),
      ippa: synthetiserIPPA(d, fi),
      explorations: synthetiserExplorations(d, fi),
      pec: synthetiserPEC(d, fi),
      meta: (d && d.meta) || {}
    };
  }

  /* =========================================================================
   * 2. RENDU HTML DES FENÊTRES MODALES À ONGLETS SYMÉTRIQUES (v2.0)
   * ========================================================================= */

  function renderTabsShell(opts) {
    const n = opts.tabs.length;
    const firstActive = Math.max(0, opts.tabs.findIndex(function (t) { return !t.disabled; }));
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

  /* --- #17 v2 : Fenêtre Anamnèse ECOS & Formes Atypiques (4 onglets symétriques) --- */
  function renderAnamneseModal(anamnese, focusIndex) {
    const triplets = anamnese.triplets_questions || anamnese.triplets_anamnese || [];
    const formesTyp = anamnese.formes_typiques || [];
    const variantesAtyp = anamnese.variantes_atypiques_terrains || [];
    const drapeaux = anamnese.red_flags_vitaux || anamnese.drapeaux_rouges_vitaux || [];
    const syndromes = anamnese.synthese_syndromes_anamnese || anamnese.synthese_syndromes || [];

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
                <div><span class="fc-lbl">Justification clinique</span><p>${esc(t.justification || "—")}</p></div>
              </div>
              ${t.valeur_semiologique || t.piege ? `<div class="fc-meta-row">${t.valeur_semiologique ? `<span><b>Valeur sémiologique :</b> ${esc(t.valeur_semiologique)}</span>` : ""}${t.piege ? `<span class="fc-warn"><b>Piège :</b> ${esc(t.piege)}</span>` : ""}</div>` : ""}
            </div>`;
          })
          .join("")
      : "<p>Aucun triplet d'anamnèse renseigné.</p>";

    // Onglet 2 v2 : Formes Typiques vs Variantes Atypiques & Terrains
    const typList = formesTyp.length
      ? formesTyp
      : triplets.filter(function (t) { return t.presentation !== "atypique"; }).slice(0, 4).map(function (t) {
          return { forme: t.signe, presentation: t.justification || t.mecanisme, mecanisme: t.mecanisme };
        });

    const typHtml = typList.length
      ? `<div class="fc-box-ok"><span class="fc-lbl">Formes typiques cardinales</span><ul>${typList
          .map(function (f) {
            if (typeof f === "string") return `<li>${esc(f)}</li>`;
            return `<li><b>${esc(f.forme || f.titre || f.signe || "Présentation typique")}</b>${f.presentation ? ` — ${esc(f.presentation)}` : ""}${f.element_cle ? ` <span class="fc-pill">${esc(f.element_cle)}</span>` : ""}${f.mecanisme ? `<br><small class="fc-muted">Mécanisme : ${esc(f.mecanisme)}</small>` : ""}</li>`;
          })
          .join("")}</ul></div>`
      : "";

    const atypList = variantesAtyp.length
      ? variantesAtyp
      : triplets.filter(function (t) { return t.presentation === "atypique"; }).map(function (t) {
          return {
            terrain: "Présentation atypique",
            presentation_atypique: t.signe + " — " + (t.justification || ""),
            piege_raisonnement: t.piege || "Risque de sous-diagnostic si l'on attend le tableau classique.",
            element_discriminant: t.valeur_semiologique || t.question_patient || "Anamnèse ciblée.",
            mecanisme: t.mecanisme || ""
          };
        });

    const atypHtml = atypList.length
      ? `<div style="margin-top:12px"><span class="fc-lbl">Variantes atypiques & terrains à haut rendement EFMH</span>${atypList
          .map(function (v) {
            return `<div class="fc-card fc-card-atyp">
              <div class="fc-card-top"><b>${esc(v.terrain || "Terrain particulier")}</b><span class="fc-pill-red">Variante atypique</span></div>
              <p><b>Présentation atypique :</b> ${esc(v.presentation_atypique || "—")}</p>
              <div class="fc-grid2" style="margin-top:8px">
                <div class="fc-box-warn"><span class="fc-lbl">Piège de raisonnement</span><p>${esc(v.piege_raisonnement || "—")}</p></div>
                <div class="fc-box-ok"><span class="fc-lbl">Élément discriminant</span><p>${esc(v.element_discriminant || "—")}</p></div>
              </div>
              ${v.mecanisme ? `<p class="fc-note"><b>Mécanisme :</b> ${esc(v.mecanisme)}</p>` : ""}
            </div>`;
          })
          .join("")}</div>`
      : "<p class='fc-muted' style='margin-top:10px'>Aucune variante atypique spécifique renseignée.</p>";

    const htmlVariantes = typHtml + atypHtml;

    const htmlDrapeaux = drapeaux.length
      ? drapeaux
          .map(function (dr) {
            if (typeof dr === "string") {
              return `<div class="fc-card fc-card-red"><p><b>🚨 ${esc(dr)}</b></p></div>`;
            }
            return `<div class="fc-card fc-card-red">
              <div class="fc-card-top"><b>🚨 ${esc(dr.signe)}</b></div>
              ${dr.question_patient ? `<div class="fc-q-patient"><span class="fc-lbl">Question fermée d'exclusion</span><p>${esc(dr.question_patient)}</p></div>` : ""}
              ${dr.justification ? `<p><b>Justification :</b> ${esc(dr.justification)}</p>` : ""}
              ${dr.conduite_immediate ? `<p class="fc-warn"><b>Conduite immédiate :</b> ${esc(dr.conduite_immediate)}</p>` : ""}
            </div>`;
          })
          .join("")
      : "<p>Aucun drapeau rouge vital spécifique listé.</p>";

    const htmlSyndromes = renderSyndromesHtml(syndromes);

    const badgeSrc = anamnese._source === "shard_v2"
      ? "#17 Anamnèse ECOS & Variantes v2 (4 onglets)"
      : (anamnese._source === "natif" ? "#17 Anamnèse ECOS & Syndromes (4 onglets)" : "#17 Anamnèse ECOS (synthèse Section 4)");

    return renderTabsShell({
      idPrefix: "fc-anamn",
      badge: badgeSrc,
      titre: "Anamnèse ciblée, Formes Atypiques & Syndromes",
      sousTitre: anamnese.cadre_plainte || "Pont contractuel CK ↔ CS ECOS · Typiques vs Atypiques & Terrains",
      tabs: [
        { label: "1. Questions ECOS « … ? » & Mécanismes", html: htmlTriplets },
        { label: "2. Formes Typiques vs Atypiques & Terrains", html: htmlVariantes },
        { label: "3. Drapeaux rouges vitaux", html: htmlDrapeaux },
        { label: "4. Synthèse des syndromes", html: htmlSyndromes }
      ]
    });
  }

  function renderSyndromesHtml(syndromes) {
    if (!syndromes || !syndromes.length) return "<p>Aucune synthèse syndromique renseignée.</p>";
    return syndromes
      .map(function (syn) {
        if (typeof syn === "string") {
          return `<div class="fc-card fc-card-syn"><p>${esc(syn)}</p></div>`;
        }
        const hyps = (syn.hypotheses_hierarchisees || [])
          .map(function (h, idx) {
            if (typeof h === "string") return `<li><span class="fc-rang">#${idx + 1}</span> <b>${esc(h)}</b></li>`;
            return `<li><span class="fc-rang">#${esc(h.rang || idx + 1)}</span> <b>${esc(h.diagnostic)}</b>${h.probabilite ? ` <small>(${esc(h.probabilite)})</small>` : ""}${h.argument_cle ? ` — ${esc(h.argument_cle)}` : ""}</li>`;
          })
          .join("");
        return `<div class="fc-card fc-card-syn">
          <h4>${esc(syn.nom_syndrome || syn.syndrome || "Synthèse syndromique")}</h4>
          <div class="fc-grid2">
            <div><span class="fc-lbl">Signes positifs (Anamnèse + Status)</span><ul>${(syn.signes_positifs || []).map(function (x) { return `<li>${esc(x)}</li>`; }).join("")}</ul></div>
            <div><span class="fc-lbl">Signes négatifs pertinents</span><ul>${(syn.signes_negatifs_pertinents || []).map(function (x) { return `<li>${esc(x)}</li>`; }).join("")}</ul></div>
          </div>
          ${hyps ? `<div class="fc-hyps"><span class="fc-lbl">Hypothèses diagnostiques hiérarchisées</span><ol>${hyps}</ol></div>` : ""}
          ${syn.note_transition_paraclinique ? `<p class="fc-note">→ ${esc(syn.note_transition_paraclinique)}</p>` : ""}
        </div>`;
      })
      .join("");
  }

  /* --- #18 v2 : Fenêtre Examen Physique IPPA (5 onglets symétriques + galerie multi-clichés + lightbox) --- */
  function renderGalerieLesionsHtml(galerie) {
    if (!galerie || !galerie.length) return "";
    const gridCls = galerie.length > 1 ? "fc-galerie-grid is-multi" : "fc-galerie-grid";
    const cards = galerie
      .map(function (raw) {
        const im = normalizeLesionItem(raw);
        if (!im) return "";
        const srcBadge = im.source_type === "ia_photorealiste"
          ? '<span class="fc-pill-ia">Illustration photoréaliste IA</span>'
          : '<span class="fc-pill">Photo clinique Open-Access</span>';
        const placeholderText =
          "Photographie clinique (Comité 4)" +
          (im.comite4_id ? " · ID " + esc(im.comite4_id) : "") +
          (im.local_ref ? "<br><small>Référence locale : " + esc(im.local_ref) + "</small>" : "");
        const zoomAttrs = im.url
          ? ` data-fc-zoom="${esc(im.url)}" data-fc-zoom-title="${esc(im.titre_signe)}" data-fc-zoom-desc="${esc(im.description_semiologique)}" data-fc-zoom-var="${esc(im.variantes_phototypes_stades)}" data-fc-zoom-dd="${esc(im.diagnostic_differentiel_visuel)}" data-fc-zoom-cred="${esc(im.credit_licence)}" data-fc-zoom-stype="${esc(im.source_type)}"`
          : "";
        return `<figure class="fc-lesion-card">
          <div class="fc-lesion-head"><b>${esc(im.titre_signe)}</b>${srcBadge}</div>
          ${
            im.url
              ? `<div class="fc-lesion-img-wrap"><img class="fc-clin-img" src="${esc(im.url)}" alt="${esc(im.titre_signe)}" loading="lazy"${zoomAttrs} onerror="this.style.display='none';if(this.nextElementSibling)this.nextElementSibling.removeAttribute('hidden');"><div class="fc-img-placeholder" hidden>${placeholderText}</div><button type="button" class="fc-zoom-btn"${zoomAttrs}>🔍 Agrandir</button></div>`
              : `<div class="fc-img-placeholder">${placeholderText}</div>`
          }
          ${im.description_semiologique ? `<p class="fc-legende"><b>Sémiologie :</b> ${esc(im.description_semiologique)}</p>` : ""}
          ${im.variantes_phototypes_stades ? `<p class="fc-legende"><b>Variantes (phototypes / stades) :</b> ${esc(im.variantes_phototypes_stades)}</p>` : ""}
          ${im.diagnostic_differentiel_visuel ? `<p class="fc-legende fc-warn"><b>DD visuel :</b> ${esc(im.diagnostic_differentiel_visuel)}</p>` : ""}
          ${im.credit_licence ? `<small class="fc-src-img">Crédit / Licence : ${esc(im.credit_licence)}</small>` : ""}
        </figure>`;
      })
      .join("");

    return `<div class="fc-lesion-box">
      <span class="fc-lbl">Galerie clinique de la lésion (${galerie.length} cliché${galerie.length > 1 ? "s" : ""} · cliquer pour zoom plein écran)</span>
      <div class="${gridCls}">${cards}</div>
    </div>`;
  }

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

      // Support v1 (signes_positifs + signes_negatifs) ET v2 (signes_positifs_negatifs)
      const posArr = Array.isArray(o.signes_positifs) ? o.signes_positifs.slice() : [];
      const negArr = Array.isArray(o.signes_negatifs) ? o.signes_negatifs.slice() : [];
      if (Array.isArray(o.signes_positifs_negatifs)) {
        for (const s of o.signes_positifs_negatifs) {
          if (typeof s === "string") {
            if (/^\s*(absence|negatif|négatif|pas de)\b/i.test(s)) negArr.push(s);
            else posArr.push(s);
          } else if (s && typeof s === "object") {
            const st = normText(s.type || s.polarite || s.statut || "");
            if (st === "negatif" || (s.dd_elimine && !s.mecanisme && !s.critere_quantitatif)) negArr.push(s);
            else posArr.push(s);
          }
        }
      }

      const posHtml = posArr
        .map(function (s) {
          if (typeof s === "string") return `<li>${esc(s)}</li>`;
          return `<li><b>${esc(s.signe)}</b>${s.critere_quantitatif ? ` <span class="fc-pill">${esc(s.critere_quantitatif)}</span>` : ""}${s.mecanisme ? `<br><small>${esc(s.mecanisme)}</small>` : ""}</li>`;
        })
        .join("");

      const negHtml = negArr
        .map(function (s) {
          if (typeof s === "string") return `<li>${esc(s)}</li>`;
          return `<li><b>${esc(s.signe)}</b>${s.dd_elimine ? ` → <span class="fc-muted">${esc(s.dd_elimine)}</span>` : ""}</li>`;
        })
        .join("");

      const piegesHtml = (o.pieges || []).length
        ? `<div class="fc-box-warn" style="margin-top:10px"><span class="fc-lbl">Pièges d'interprétation</span><ul>${o.pieges.map(function (p) { return `<li>${esc(p)}</li>`; }).join("")}</ul></div>`
        : "";

      // Galerie multi-clichés + rétro-compatibilité image_lesion unique
      const galerie = Array.isArray(o.galerie_lesions) && o.galerie_lesions.length
        ? o.galerie_lesions
        : (o.image_lesion && (o.image_lesion.src || o.image_lesion.url || o.image_lesion.legende || o.image_lesion.local_ref)
            ? [o.image_lesion]
            : []);
      const imgHtml = renderGalerieLesionsHtml(galerie);

      const posPatient = o.positionnement_patient || o.position_patient || "—";
      const html = `
        <div class="fc-grid2">
          <div class="fc-box"><span class="fc-lbl">Positionnement du patient & préparation</span><p>${esc(posPatient)}</p></div>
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

    const badgeSrc = ippa._source === "shard_v2"
      ? "#18 Examen physique IPPA v2 (5 onglets · Multi-clichés)"
      : (ippa._source === "natif" ? "#18 Examen physique IPPA" : "#18 Examen physique IPPA (synthèse Section 5)");

    return renderTabsShell({
      idPrefix: "fc-ippa",
      badge: badgeSrc,
      titre: "Examen physique structuré — 5 temps symétriques",
      sousTitre: ippa.resume_synthetique || "Inspection · Palpation · Percussion · Auscultation · Manœuvres spéciales",
      tabs: tabs
    });
  }

  /* --- #19 Axe A : Fenêtre Bilan par But --- */
  function renderBilanParButModal(explorations) {
    const v = (explorations && (explorations.visees_bilan || explorations.par_but)) || {};
    const diag = v.diagnostique || v;

    function renderExamList(list) {
      if (!list || !list.length) return "<p class='fc-muted'>Non applicable / non renseigné.</p>";
      return `<ul class="fc-exam-list">${list
        .map(function (item) {
          if (typeof item === "string") return `<li>${esc(item)}</li>`;
          const btn = item.modalite_ref
            ? ` <button type="button" class="fc-mini-btn" data-fc-open-mod="${esc(item.modalite_ref)}">Ouvrir la fenêtre de modalité →</button>`
            : "";
          return `<li><b>${esc(item.examen || item.nom || "Examen")}</b>${btn}${item.seuil_ou_signe ? ` <span class="fc-pill">${esc(item.seuil_ou_signe)}</span>` : ""}${item.critere_recherche ? `<br>${esc(item.critere_recherche)}` : ""}${item.justification_smarter_medicine ? `<br><small class="fc-muted">Smarter Medicine CH : ${esc(item.justification_smarter_medicine)}</small>` : ""}</li>`;
        })
        .join("")}</ul>`;
    }

    const premList = diag.premiere_intention || diag["1re_intention"] || v.premiere_intention || [];
    const goldList = diag.gold_standard || v.gold_standard || [];
    const altList = diag.alternatives_2e_3e_intention || diag["2e_3e_intention"] || v.alternatives_2e_3e_intention || [];

    const altHtml = altList.length
      ? `<div class="fc-tab-wrap"><table><tr><th>Palier</th><th>Examen alternatif</th><th>Limitation clinique</th><th>Critère recherché</th></tr>${altList
          .map(function (a) {
            if (typeof a === "string") return `<tr><td><b>2e/3e intention</b></td><td colspan="3">${esc(a)}</td></tr>`;
            return `<tr><td><b>${esc(a.rang === "3e_intention" ? "3e intention" : "2e intention")}</b></td><td>${esc(a.examen || "—")}${a.modalite_ref ? ` <button type="button" class="fc-mini-btn" data-fc-open-mod="${esc(a.modalite_ref)}">Modalité</button>` : ""}</td><td>${esc(a.limitation_clinique || "—")}</td><td>${esc(a.critere_recherche || "—")}</td></tr>`;
          })
          .join("")}</table></div>`
      : "<p class='fc-muted'>Aucune alternative de 2e/3e intention listée.</p>";

    const tabDiag = `
      <div class="fc-box-ok"><span class="fc-lbl">1re intention (triage / accès / Smarter Medicine CH)</span>${renderExamList(premList)}</div>
      <div class="fc-box" style="margin-top:10px"><span class="fc-lbl">Gold standard (diagnostic de certitude)</span>${renderExamList(goldList)}</div>
      <div class="fc-box-warn" style="margin-top:10px"><span class="fc-lbl">Alternatives 2e & 3e intention (grossesse, IRC, allergie, instabilité)</span>${altHtml}</div>`;

    const tabRetent = `<div class="fc-box"><span class="fc-lbl">Extension & Retentissement sur organes cibles</span>${renderExamList(v.retentissement)}</div>`;
    const tabCompl = `
      <div class="fc-box-warn"><span class="fc-lbl">Recherche de complications</span>${renderExamList(v.complications)}</div>
      ${(v.etiologique || []).length ? `<div class="fc-box" style="margin-top:10px"><span class="fc-lbl">Bilan étiologique</span>${renderExamList(v.etiologique)}</div>` : ""}
      ${(v.therapeutique || []).length ? `<div class="fc-box" style="margin-top:10px"><span class="fc-lbl">Bilan pré-thérapeutique</span>${renderExamList(v.therapeutique)}</div>` : ""}
      ${(v.sortie || []).length ? `<div class="fc-box-ok" style="margin-top:10px"><span class="fc-lbl">Bilan de sortie / suivi</span>${renderExamList(v.sortie)}</div>` : ""}`;

    return renderTabsShell({
      idPrefix: "fc-but",
      badge: "#19 Explorations — Axe A (Par But)",
      titre: "Structuration du bilan paraclinique par visée clinique",
      sousTitre: "Hiérarchie 1re intention → Gold standard → 2e/3e intention · Retentissement & Complications",
      tabs: [
        { label: "1. Visée Diagnostique", html: tabDiag },
        { label: "2. Retentissement", html: tabRetent },
        { label: "3. Complications & Étiologie", html: tabCompl }
      ]
    });
  }

  /* --- #19 Axe B : Utilitaires Imagerie Comparée (#b00020) --- */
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

  function renderImagerieCompareBlock(ev, pairesDisp, activePairIdx, selectAttr) {
    const cNorm = (ev && ev.cliche_normal) || {};
    const cBrut = (ev && ev.cliche_pathologique_brut) || {};
    const cAnn = (ev && ev.cliche_pathologique_annote) || {};
    const reperes = cAnn.reperes || [];
    const lesions = (ev && ev.lesions) || [];
    const lecture = (ev && ev.lecture_guidee) || [];

    const normSrc = resolveMediaUrl(cNorm.src || cNorm.url || "");
    const brutSrc = resolveMediaUrl(cBrut.src || cBrut.url || "");
    const annSrc = resolveMediaUrl(cAnn.src || cAnn.url || brutSrc);

    const pairPickerHtml =
      pairesDisp && pairesDisp.length > 1
        ? `<div class="fc-pair-picker">
            <label for="fc-pair-sel"><b>Cas d'imagerie du SSP (${pairesDisp.length} paires disponibles) :</b></label>
            <select id="fc-pair-sel" class="fc-pair-select" ${selectAttr || "data-fc-pair-select"}>
              ${pairesDisp
                .map(function (p, i) {
                  const tagAnnot = p.reperes && p.reperes.length ? " [Annoté " + p.reperes.length + " repères]" : "";
                  const lbl = (p.modalite || "Imagerie") + " — " + ((p.patho && p.patho.titre) || p.titre || p.id || "Cas " + (i + 1)) + tagAnnot;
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
      .map(function (r) { return `<li><span class="fc-rep-badge">${esc(r.n)}</span> ${esc(r.texte)}</li>`; })
      .join("");

    const lesionsHtml = lesions.length
      ? `<div class="fc-tab-wrap" style="margin-top:10px"><table><tr><th>#</th><th>Siège</th><th>Taille</th><th>Aspect</th><th>Signes associés</th></tr>${lesions
          .map(function (l) {
            return `<tr><td><b>${esc(l.n)}</b></td><td>${esc(l.siege || "—")}</td><td>${esc(l.taille || "—")}</td><td>${esc(l.aspect || "—")}</td><td>${esc(l.signesAssocies || "—")}</td></tr>`;
          })
          .join("")}</table></div>`
      : "";

    const lectureHtml = lecture.length
      ? `<div class="fc-box-ok" style="margin-top:10px"><span class="fc-lbl">Lecture guidée étape par étape</span><ol>${lecture.map(function (x) { return `<li>${esc(x)}</li>`; }).join("")}</ol></div>`
      : "";

    return `
      ${pairPickerHtml}
      <div class="fc-compare-head">
        <p><b>Auto-exercice comparé :</b> observez d'abord le cliché pathologique <b>non annoté</b> à droite en le comparant au cliché sain à gauche, puis cliquez sur le bouton ci-dessous pour révéler les repères en trait interrompu rouge (<code>#b00020</code>).</p>
        <button type="button" class="fc-btn-annot" data-fc-toggle-annot aria-pressed="false" data-src-brut="${esc(brutSrc)}" data-src-annote="${esc(annSrc)}">👁 Observer puis voir l'annotation</button>
      </div>
      <div class="fc-compare-grid">
        <figure class="fc-cliche-card">
          <figcaption><b>Cliché Normal / Sain</b> — ${esc(cNorm.titre || "Référence saine")}</figcaption>
          <div class="fc-cliche-frame">
            ${
              normSrc
                ? `<img src="${esc(normSrc)}" alt="${esc(cNorm.titre || "Cliché normal")}" loading="lazy" onerror="this.style.display='none';if(this.nextElementSibling)this.nextElementSibling.removeAttribute('hidden');"><div class="fc-img-placeholder fc-img-dark" hidden>${normPlaceholder}</div>`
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
              brutSrc
                ? `<img data-fc-patho-img src="${esc(brutSrc)}" alt="${esc(cBrut.titre || "Cliché pathologique")}" loading="lazy" onerror="this.style.display='none';if(this.nextElementSibling)this.nextElementSibling.removeAttribute('hidden');"><div class="fc-img-placeholder fc-img-dark" hidden>${pathoPlaceholder}</div>`
                : `<div class="fc-img-placeholder fc-img-dark">${pathoPlaceholder}</div>`
            }
            <div class="fc-overlay-layer" data-fc-overlay hidden>${overlaysHtml}</div>
          </div>
          <p class="fc-legende">${esc(cBrut.legende_neutre || "")}</p>
          ${cBrut.source ? `<small class="fc-src-img">Source : ${esc(cBrut.source)}</small>` : ""}
        </figure>
      </div>
      <div class="fc-annot-reveal" data-fc-annot-reveal hidden>
        ${ev && ev.diagnostic_attendu ? `<div class="fc-diag-banner">Diagnostic attendu : <b>${esc(ev.diagnostic_attendu)}</b></div>` : ""}
        ${reperesListHtml ? `<div class="fc-box-annot"><span class="fc-lbl">Repères annotés (#b00020)</span><ul class="fc-rep-list">${reperesListHtml}</ul></div>` : ""}
        ${lesionsHtml}
        ${lectureHtml}
        ${ev && ev.conduite_immediate ? `<p class="fc-warn" style="margin-top:8px"><b>Conduite immédiate :</b> ${esc(ev.conduite_immediate)}</p>` : ""}
      </div>`;
  }

  /* --- #19 v1 rétro-compatible : Fenêtre de Modalité individuelle --- */
  function renderModaliteModal(mod, selectedPairIdx) {
    const type = mod.type_modalite || "fonctionnel";

    if (type === "fonctionnel") {
      const f = mod.fonctionnel || {};
      const anom = Array.isArray(f.anomalies_courbes_syndromes)
        ? `<div class="fc-tab-wrap"><table><tr><th>Anomalie / Courbe</th><th>Critère</th><th>Signification</th></tr>${f.anomalies_courbes_syndromes
            .map(function (a) { return `<tr><td><b>${esc(a.anomalie)}</b></td><td>${esc(a.critere)}</td><td>${esc(a.signification)}</td></tr>`; })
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
            .map(function (s) {
              return `<tr><td><b>${esc(s.syndrome)}</b></td><td>${esc(s.parametres_constitutifs)}</td><td>${esc(s.diagnostics_associes)}</td><td>${esc(s.pieges || "—")}</td></tr>`;
            })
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

    const tabCompare = renderImagerieCompareBlock(ev, pairesDisp, activePairIdx, "data-fc-pair-select");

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

  /* --- #19 v2 : Axe B — 6 Fenêtres de Modalités Symétriques --- */
  function renderSimpleTableOrList(arr, cols) {
    if (!arr || !arr.length) return "<p class='fc-muted'>Non applicable / non renseigné pour cette fiche.</p>";
    if (typeof arr[0] === "string") {
      return `<ul>${arr.map(function (x) { return `<li>${esc(x)}</li>`; }).join("")}</ul>`;
    }
    return `<div class="fc-tab-wrap"><table><tr>${cols.map(function (c) { return `<th>${esc(c.label)}</th>`; }).join("")}</tr>${arr
      .map(function (row) {
        return `<tr>${cols.map(function (c, i) {
          let val = row[c.key];
          if (val == null && c.alt) val = row[c.alt];
          if (Array.isArray(val)) val = val.join(" · ");
          return `<td>${i === 0 ? "<b>" + esc(val || "—") + "</b>" : esc(val || "—")}</td>`;
        }).join("")}</tr>`;
      })
      .join("")}</table></div>`;
  }

  function renderExplorationsModalitesV2Modal(explorations, selectedPairIdx) {
    const exp = explorations || {};
    const v1Mods = Array.isArray(exp.fenetres_modalites) ? exp.fenetres_modalites : [];
    const v1Bio = v1Mods.find(function (m) { return m.type_modalite === "biologie"; });
    const v1Img = v1Mods.find(function (m) { return m.type_modalite === "imagerie"; });
    const v1Fonc = v1Mods.find(function (m) { return m.type_modalite === "fonctionnel"; });

    // 1. Biologie sanguine, Gazométrie & Urines / Sédiment
    const bu = exp.biologie_urines || {};
    const bioSi = bu.bio_si || [];
    const gazo = bu.gazometrie || [];
    const urines = bu.urines_sediment || [];
    const synsBio = bu.syndromes_biologiques || (v1Bio && v1Bio.biologie && v1Bio.biologie.syndromes_biologiques) || [];
    const mediasSed = bu.medias_sediment || [];

    const t1 = `
      <div class="fc-box"><span class="fc-lbl">Biologie sanguine (unités SI suisses)</span>${renderSimpleTableOrList(bioSi, [
        { key: "parametre", alt: "examen", label: "Paramètre" },
        { key: "seuil_si", alt: "seuil", label: "Seuil / Norme CH (SI)" },
        { key: "interpretation", alt: "signification", label: "Interprétation" }
      ])}</div>
      <div class="fc-grid2" style="margin-top:10px">
        <div class="fc-box"><span class="fc-lbl">Gazométrie artérielle / veineuse</span>${renderSimpleTableOrList(gazo, [
          { key: "parametre", alt: "profil", label: "Paramètre / Profil" },
          { key: "valeur", alt: "critere", label: "Critère" },
          { key: "interpretation", alt: "signification", label: "Interprétation" }
        ])}</div>
        <div class="fc-box"><span class="fc-lbl">Urines & Sédiment urinaire</span>${renderSimpleTableOrList(urines, [
          { key: "parametre", alt: "element", label: "Paramètre / Élément" },
          { key: "anomalie", alt: "critere", label: "Anomalie" },
          { key: "interpretation", alt: "signification", label: "Signification" }
        ])}</div>
      </div>
      <div class="fc-box-ok" style="margin-top:10px"><span class="fc-lbl">Syndromes biologiques suisses</span>${renderSimpleTableOrList(synsBio, [
        { key: "syndrome", label: "Syndrome biologique" },
        { key: "parametres_constitutifs", alt: "parametres", label: "Paramètres constitutifs" },
        { key: "diagnostics_associes", alt: "diagnostics", label: "Diagnostics associés" },
        { key: "pieges", label: "Pièges" }
      ])}</div>
      ${mediasSed.length ? `<div class="fc-lesion-box"><span class="fc-lbl">Clichés Sédiment urinaire & Cristaux</span><div class="fc-galerie-grid is-multi">${mediasSed.map(function (m) {
        const u = resolveMediaUrl(m.url);
        return `<figure class="fc-lesion-card"><div class="fc-lesion-head"><b>${esc(m.titre)}</b><span class="fc-pill">Microscopie</span></div><div class="fc-lesion-img-wrap"><img class="fc-clin-img" src="${esc(u)}" alt="${esc(m.titre)}" loading="lazy" data-fc-zoom="${esc(u)}" data-fc-zoom-title="${esc(m.titre)}" data-fc-zoom-desc="${esc(m.legende || "")}" data-fc-zoom-cred="${esc(m.credit_licence || "")}"><button type="button" class="fc-zoom-btn" data-fc-zoom="${esc(u)}" data-fc-zoom-title="${esc(m.titre)}" data-fc-zoom-desc="${esc(m.legende || "")}" data-fc-zoom-cred="${esc(m.credit_licence || "")}">🔍 Agrandir</button></div><p class="fc-legende">${esc(m.legende || "")}</p><small class="fc-src-img">${esc(m.credit_licence || "")}</small></figure>`;
      }).join("")}</div></div>` : ""}`;

    // 2. LCR & Liquides de ponction / Épanchements
    const lcrItems = (exp.lcr_ponctions && Array.isArray(exp.lcr_ponctions.items)) ? exp.lcr_ponctions.items : [];
    const t2 = lcrItems.length
      ? lcrItems.map(function (it) {
          const profs = Array.isArray(it.profils) ? it.profils : [];
          const crit = Array.isArray(it.criteres_cles) ? it.criteres_cles : [];
          const pieg = Array.isArray(it.pieges) ? it.pieges : [];
          return `<div class="fc-card">
            <div class="fc-card-top"><b>${esc(it.fluide || "Liquide de ponction")}</b><span class="fc-pill">Analyse biochimique & cytologique CH</span></div>
            ${profs.length ? `<div class="fc-box" style="margin-bottom:8px"><span class="fc-lbl">Profils diagnostiques</span><ul>${profs.map(function (p) {
              if (typeof p === "string") return `<li>${esc(p)}</li>`;
              return `<li><b>${esc(p.profil || p.etiologie || "Profil")}</b> : ${esc(p.caracteristiques || p.criteres || JSON.stringify(p))}</li>`;
            }).join("")}</ul></div>` : ""}
            <div class="fc-grid2">
              <div class="fc-box-ok"><span class="fc-lbl">Critères clés (seuils CH)</span><ul>${crit.map(function (c) { return `<li>${esc(c)}</li>`; }).join("") || "<li>—</li>"}</ul></div>
              <div class="fc-box-warn"><span class="fc-lbl">Pièges d'interprétation</span><ul>${pieg.map(function (p) { return `<li>${esc(p)}</li>`; }).join("") || "<li>—</li>"}</ul></div>
            </div>
          </div>`;
        }).join("")
      : "<div class='fc-empty'><b>LCR & Liquides de ponction</b><p>Ponction lombaire, pleurale (Light), ascite (SAAG), articulaire (cristaux MSU/CPPD) ou péricardique non indiquée en 1re intention pour cette fiche.</p></div>";

    // 3. Imagerie RX · CT · IRM · Écho/Doppler · Scintigraphie · TEP-Positons
    const pairesDisp = (v1Img && v1Img.imagerie && Array.isArray(v1Img.imagerie.paires_disponibles) && v1Img.imagerie.paires_disponibles.length)
      ? v1Img.imagerie.paires_disponibles
      : (Array.isArray(exp._paires_imagerie) ? exp._paires_imagerie : []);
    const activePairIdx =
      typeof selectedPairIdx === "number" && selectedPairIdx >= 0 && selectedPairIdx < pairesDisp.length
        ? selectedPairIdx
        : 0;
    let ev = null;
    if (typeof selectedPairIdx === "number" && pairesDisp[activePairIdx]) {
      ev = pairToEntrainementVisuel(pairesDisp[activePairIdx], "Imagerie comparée");
    } else if (v1Img && v1Img.imagerie && v1Img.imagerie.entrainement_visuel_compare) {
      ev = v1Img.imagerie.entrainement_visuel_compare;
    } else if (pairesDisp.length) {
      ev = pairToEntrainementVisuel(pairesDisp[0], "Imagerie comparée");
    }

    const imCompList = Array.isArray(exp.imagerie_comparee)
      ? exp.imagerie_comparee
      : (exp.imagerie_positons && Array.isArray(exp.imagerie_positons.modalites) ? exp.imagerie_positons.modalites : []);
    const mediasPos = (exp.imagerie_positons && Array.isArray(exp.imagerie_positons.medias_positons)) ? exp.imagerie_positons.medias_positons : [];

    const imTableHtml = imCompList.length
      ? `<div class="fc-box" style="margin-bottom:12px"><span class="fc-lbl">Modalités d'imagerie & Médecine nucléaire (RX · CT · IRM · Écho/Doppler · Scintigraphie · TEP-FDG/PSMA/DOTATATE)</span>${renderSimpleTableOrList(imCompList, [
          { key: "modalite", label: "Modalité" },
          { key: "indication", alt: "indication_ch", label: "Indication" },
          { key: "signes_cles", alt: "signes", label: "Signes clés" },
          { key: "limites", alt: "pieges", label: "Limites / Radioprotection ORaP" }
        ])}</div>`
      : "";

    const posGalleryHtml = mediasPos.length
      ? `<div class="fc-lesion-box" style="margin-bottom:12px"><span class="fc-lbl">Clichés Médecine Nucléaire & TEP-Positons (${mediasPos.length})</span><div class="fc-galerie-grid is-multi">${mediasPos.map(function (m) {
          const u = resolveMediaUrl(m.url);
          return `<figure class="fc-lesion-card"><div class="fc-lesion-head"><b>${esc(m.titre)}</b><span class="fc-pill">${esc(m.modalite || "TEP / Scinti")}</span></div><div class="fc-lesion-img-wrap"><img class="fc-clin-img" src="${esc(u)}" alt="${esc(m.titre)}" loading="lazy" data-fc-zoom="${esc(u)}" data-fc-zoom-title="${esc(m.titre)}" data-fc-zoom-desc="${esc(m.legende || "")}" data-fc-zoom-cred="${esc(m.credit_licence || "")}"><button type="button" class="fc-zoom-btn" data-fc-zoom="${esc(u)}" data-fc-zoom-title="${esc(m.titre)}" data-fc-zoom-desc="${esc(m.legende || "")}" data-fc-zoom-cred="${esc(m.credit_licence || "")}">🔍 Agrandir</button></div><p class="fc-legende">${esc(m.legende || "")}</p><small class="fc-src-img">${esc(m.credit_licence || "")}</small></figure>`;
        }).join("")}</div></div>`
      : "";

    const t3 = imTableHtml + posGalleryHtml + (ev ? renderImagerieCompareBlock(ev, pairesDisp, activePairIdx, "data-fc-pair-select-v2") : "<p class='fc-muted'>Aucune paire comparative d'imagerie disponible pour cette fiche.</p>");

    // 4. Endoscopie, Anatomopathologie & Frottis
    const endoItems = (exp.endoscopie_anapath_frottis && Array.isArray(exp.endoscopie_anapath_frottis.items)) ? exp.endoscopie_anapath_frottis.items : [];
    const t4 = endoItems.length
      ? endoItems.map(function (it) {
          const u = resolveMediaUrl(it.url_image || it.url || "");
          return `<div class="fc-card">
            <div class="fc-card-top"><b>${esc(it.titre || it.modalite || "Examen morphologique")}</b><span class="fc-pill">${esc(it.modalite || "Endoscopie / Anapath")}</span></div>
            <div class="fc-grid2">
              <div class="fc-box-ok"><span class="fc-lbl">Signes pathognomoniques</span><p>${esc(it.signes_pathognomoniques || "—")}</p></div>
              <div class="fc-box"><span class="fc-lbl">Diagnostic différentiel</span><p>${esc(it.diagnostic_differentiel || "—")}</p></div>
            </div>
            ${u ? `<div class="fc-lesion-box"><div class="fc-lesion-img-wrap"><img class="fc-clin-img" src="${esc(u)}" alt="${esc(it.titre || "Cliché")}" loading="lazy" data-fc-zoom="${esc(u)}" data-fc-zoom-title="${esc(it.titre || "")}" data-fc-zoom-desc="${esc(it.legende || it.signes_pathognomoniques || "")}" data-fc-zoom-cred="${esc(it.credit_licence || "")}"><button type="button" class="fc-zoom-btn" data-fc-zoom="${esc(u)}" data-fc-zoom-title="${esc(it.titre || "")}" data-fc-zoom-desc="${esc(it.legende || it.signes_pathognomoniques || "")}" data-fc-zoom-cred="${esc(it.credit_licence || "")}">🔍 Agrandir</button></div>${it.legende ? `<p class="fc-legende">${esc(it.legende)}</p>` : ""}${it.credit_licence ? `<small class="fc-src-img">Crédit / Licence : ${esc(it.credit_licence)}</small>` : ""}</div>` : ""}
          </div>`;
        }).join("")
      : "<div class='fc-empty'><b>Endoscopie, Anatomopathologie & Frottis</b><p>Aucun cliché endoscopique, histologique ou frottis spécifique renseigné pour cette fiche.</p></div>";

    // 5. Explorations Fonctionnelles & Tracés
    const traceItems = (exp.explorations_fonctionnelles_traces && Array.isArray(exp.explorations_fonctionnelles_traces.items)) ? exp.explorations_fonctionnelles_traces.items : [];
    const t5 = traceItems.length
      ? traceItems.map(function (it) {
          const u = resolveMediaUrl(it.url_trace || it.url || "");
          const lect = Array.isArray(it.lecture_pas_a_pas) ? it.lecture_pas_a_pas : [];
          const anom = Array.isArray(it.anomalies_cles) ? it.anomalies_cles : [];
          return `<div class="fc-card">
            <div class="fc-card-top"><b>${esc(it.examen || "Exploration fonctionnelle")}</b><span class="fc-pill">Tracé & Sémiologie</span></div>
            ${it.indications ? `<p><b>Indications :</b> ${esc(it.indications)}</p>` : ""}
            <div class="fc-grid2" style="margin-top:8px">
              <div class="fc-box"><span class="fc-lbl">Lecture pas à pas</span><ol>${lect.map(function (s) { return `<li>${esc(s)}</li>`; }).join("") || "<li>—</li>"}</ol></div>
              <div class="fc-box-warn"><span class="fc-lbl">Anomalies clés</span><ul>${anom.map(function (a) {
                if (typeof a === "string") return `<li>${esc(a)}</li>`;
                return `<li><b>${esc(a.anomalie || a.titre || "Anomalie")}</b> : ${esc(a.critere || a.signification || "")}</li>`;
              }).join("") || "<li>—</li>"}</ul></div>
            </div>
            ${u ? `<div class="fc-lesion-box"><div class="fc-lesion-img-wrap"><img class="fc-clin-img" src="${esc(u)}" alt="${esc(it.examen || "Tracé")}" loading="lazy" data-fc-zoom="${esc(u)}" data-fc-zoom-title="${esc(it.examen || "")}" data-fc-zoom-desc="${esc(it.legende || "")}" data-fc-zoom-cred="${esc(it.credit_licence || "")}"><button type="button" class="fc-zoom-btn" data-fc-zoom="${esc(u)}" data-fc-zoom-title="${esc(it.examen || "")}" data-fc-zoom-desc="${esc(it.legende || "")}" data-fc-zoom-cred="${esc(it.credit_licence || "")}">🔍 Agrandir</button></div>${it.legende ? `<p class="fc-legende">${esc(it.legende)}</p>` : ""}${it.credit_licence ? `<small class="fc-src-img">Crédit / Licence : ${esc(it.credit_licence)}</small>` : ""}</div>` : ""}
          </div>`;
        }).join("")
      : (v1Fonc && v1Fonc.fonctionnel
          ? `<div class="fc-box"><span class="fc-lbl">${esc(v1Fonc.titre)}</span><p><b>Indication :</b> ${esc(v1Fonc.fonctionnel.indication_hierarchie || "—")}</p><p><b>Tracé normal :</b> ${esc(v1Fonc.fonctionnel.trace_normal_semiologie || "—")}</p></div>`
          : "<div class='fc-empty'><b>Explorations Fonctionnelles & Tracés</b><p>Aucun tracé ECG / EFR / EEG / ENMG / CTG spécifique renseigné pour cette fiche.</p></div>");

    // 6. Génétique, Biologie Moléculaire & Immunologie CH (LAGH)
    const genItems = (exp.genetique_immunologie_lagh && Array.isArray(exp.genetique_immunologie_lagh.items)) ? exp.genetique_immunologie_lagh.items : [];
    const t6 = genItems.length
      ? `<div class="fc-tab-wrap"><table><tr><th>Technique</th><th>Indication CH</th><th>Résultat clé</th><th>Cadre légal suisse (LAGH)</th></tr>${genItems
          .map(function (g) {
            return `<tr><td><b>${esc(g.technique || "—")}</b></td><td>${esc(g.indication_ch || "—")}</td><td>${esc(g.resultat_cle || "—")}</td><td>${esc(g.cadre_lagh || "LAGH RS 810.12 : conseil génétique et consentement éclairé")}</td></tr>`;
          })
          .join("")}</table></div>`
      : "<div class='fc-empty'><b>Génétique, Biologie Moléculaire & Immunologie CH (LAGH)</b><p>Aucune analyse génétique, moléculaire ou immunologique spécialisée requise en routine pour cette fiche (cadre LAGH RS 810.12 si indiqué).</p></div>";

    return renderTabsShell({
      idPrefix: "fc-mod-v2",
      badge: "#19 Explorations — Axe B (6 Fenêtres de Modalités v2)",
      titre: "Explorations paracliniques complètes — 6 domaines symétriques",
      sousTitre: "Biologie/Urines · LCR/Ponctions · Imagerie/TEP · Endoscopie/Anapath · Tracés · Génétique/LAGH",
      tabs: [
        { label: MODALITES_V2_TABS[0].label, html: t1 },
        { label: MODALITES_V2_TABS[1].label, html: t2 },
        { label: MODALITES_V2_TABS[2].label, html: t3 },
        { label: MODALITES_V2_TABS[3].label, html: t4 },
        { label: MODALITES_V2_TABS[4].label, html: t5 },
        { label: MODALITES_V2_TABS[5].label, html: t6 }
      ]
    });
  }

  /* --- #20 v2 : Fenêtre Prise en Charge Globale CH (5 onglets + 19 Disciplines Transversales A→S) --- */
  function renderAnglesTransversauxHtml(angles) {
    if (!angles || !angles.length) return "";
    const discMap = new Map();
    for (const a of angles) {
      const code = String(a.code_discipline || "?").trim().toUpperCase();
      if (!discMap.has(code)) discMap.set(code, a.discipline || code);
    }
    const sortedDiscs = Array.from(discMap.entries()).sort(function (x, y) { return x[0].localeCompare(y[0]); });

    const discOptions = `<option value="ALL">Toutes les disciplines (${sortedDiscs.length})</option>` +
      sortedDiscs.map(function ([code, name]) {
        return `<option value="${esc(code)}">${esc(code)} — ${esc(name)}</option>`;
      }).join("");

    const rowsHtml = angles
      .map(function (a) {
        const code = String(a.code_discipline || "?").trim().toUpperCase();
        const freq = a.frequence === "rare_haut_rendement" ? "rare_haut_rendement" : "frequent";
        const freqBadge = freq === "rare_haut_rendement"
          ? '<span class="fc-pill-red">Rare · Haut rendement EFMH</span>'
          : '<span class="fc-pill">Fréquent</span>';
        return `<tr data-fc-angle-row data-disc-code="${esc(code)}" data-freq="${esc(freq)}">
          <td><span class="fc-rang">${esc(code)}</span><br><small>${esc(a.discipline || "")}</small></td>
          <td><b>${esc(a.titre_angle || "—")}</b><br>${freqBadge}</td>
          <td>${esc(a.application_clinique_ch || "—")}</td>
          <td><small>${esc(a.base_legale_ou_ref_ch || "—")}</small></td>
          <td><span class="fc-warn">${esc(a.piege_examen || "—")}</span></td>
        </tr>`;
      })
      .join("");

    return `<div class="fc-transv-box" style="margin-top:14px">
      <div class="fc-transv-head">
        <div>
          <span class="fc-lbl">19 Disciplines Transversales CH (A → S) — Angles EFMH fréquents & rares à haut rendement</span>
          <small class="fc-muted" data-fc-disc-count>${angles.length} / ${angles.length} angles affichés</small>
        </div>
        <div class="fc-transv-filters">
          <select class="fc-pair-select" data-fc-disc-filter aria-label="Filtrer par discipline A à S">${discOptions}</select>
          <select class="fc-pair-select" data-fc-freq-filter aria-label="Filtrer par fréquence">
            <option value="ALL">Toutes fréquences</option>
            <option value="frequent">Fréquent</option>
            <option value="rare_haut_rendement">Rare · Haut rendement</option>
          </select>
        </div>
      </div>
      <div class="fc-tab-wrap"><table>
        <tr><th>Disc.</th><th>Angle & Fréquence</th><th>Application clinique CH</th><th>Base légale / Réf. CH</th><th>Piège d'examen</th></tr>
        ${rowsHtml}
      </table></div>
    </div>`;
  }

  function renderPECModal(pec, ficheKey) {
    const fb = pec.filiere_et_buts || {};
    const mp = pec.mesures_generales_et_pharma || {};
    const np = pec.non_pharma_social_droit_ch || {};
    const se = pec.surveillance_et_escalade || {};
    const cs = pec.criteres_et_checklist_sortie_ch || {};

    // Onglet 1 : BUTS MAJEURS TOUJOURS EN TÊTE + Filière Amb. vs Hosp.
    const butsHtml = (fb.buts_majeurs || [])
      .map(function (b, i) {
        if (typeof b === "string") return `<li><span class="fc-rang">${i + 1}</span> <b>${esc(b)}</b></li>`;
        return `<li><span class="fc-rang">${esc(b.priorite || i + 1)}</span> <b>${esc(b.objectif)}</b>${b.detail ? ` — ${esc(b.detail)}` : ""}</li>`;
      })
      .join("");
    const fo = fb.filiere_orientation || {};
    const t1 = `
      <div class="fc-buts-head">
        <span class="fc-lbl">Buts majeurs du traitement (TOUJOURS EN TÊTE avant toute molécule)</span>
        <ol>${butsHtml || "<li>Définir les objectifs thérapeutiques prioritaires.</li>"}</ol>
      </div>
      <div class="fc-grid2" style="margin-top:12px">
        <div class="fc-box-ok"><span class="fc-lbl">Orientation Ambulatoire (Cabinet / Policlinique)</span><ul>${(fo.ambulatoire_criteres || []).map(function (x) { return `<li>${esc(x)}</li>`; }).join("") || "<li>—</li>"}</ul></div>
        <div class="fc-box-warn"><span class="fc-lbl">Critères d'Hospitalisation</span><ul>${(fo.hospitalisation_criteres || []).map(function (x) { return `<li>${esc(x)}</li>`; }).join("") || "<li>—</li>"}</ul></div>
      </div>
      ${fo.unite_cible ? `<p class="fc-note"><b>Unité cible :</b> ${esc(fo.unite_cible)}</p>` : ""}`;

    // Onglet 2 : Mesures générales séparées + Pharma CH Amb. vs Hosp.
    const mgHtml = (mp.mesures_generales || [])
      .map(function (m) {
        if (typeof m === "string") return `<li>${esc(m)}</li>`;
        return `<li>${m.categorie ? `<span class="fc-pill">${esc(m.categorie)}</span> ` : ""}<b>${esc(m.mesure)}</b>${m.detail ? ` — ${esc(m.detail)}` : ""}</li>`;
      })
      .join("");

    function renderPharmaTable(rows) {
      if (!rows || !rows.length) return "<p class='fc-muted'>Aucune prescription spécifique dans cette filière.</p>";
      return `<div class="fc-tab-wrap"><table><tr><th>DCI & Spécialité CH</th><th>Posologie / Voie / Durée</th><th>Adaptations CH & AIPS</th></tr>${rows
        .map(function (r) {
          return `<tr><td><b>${esc(r.dci)}</b>${r.specialite_ch ? `<br><small>${esc(r.specialite_ch)}</small>` : ""}</td><td class="fc-dose">${esc(r.dose_posologie)}${r.voie ? ` · ${esc(r.voie)}` : ""}${r.duree ? ` · ${esc(r.duree)}` : ""}</td><td>${esc(r.adaptations_ch || "—")}${r.ref_aips ? `<br><small class="fc-muted">AIPS : ${esc(r.ref_aips)}</small>` : ""}</td></tr>`;
        })
        .join("")}</table></div>`;
    }

    const ph = mp.pharmacologie_suisse || {};
    const t2 = `
      <div class="fc-box-ok"><span class="fc-lbl">Mesures générales (explicitement séparées des médicaments)</span><ul>${mgHtml || "<li>—</li>"}</ul></div>
      <h4 class="fc-subh">Pharmacologie suisse — Conduite Ambulatoire</h4>
      ${renderPharmaTable(ph.ambulatoire)}
      <h4 class="fc-subh">Pharmacologie suisse — Conduite Hospitalière</h4>
      ${renderPharmaTable(ph.hospitalier)}`;

    // Onglet 3 : Non-Pharma, Social, Assurances, Droit CH + 19 Disciplines Transversales A→S
    const angles19 = np.angles_transversaux_19_disciplines || pec.angles_transversaux_19_disciplines || [];
    const t3 = `
      <div class="fc-grid2">
        <div class="fc-box"><span class="fc-lbl">Rééducation & Thérapies (OPAS RS 832.112.31)</span><ul>${(np.reeducation_therapies_opas || []).map(function (x) { return `<li><b>${esc(x.article_opas || "OPAS")}</b> — ${esc(x.discipline)} : ${esc(x.indication)}</li>`; }).join("") || "<li>—</li>"}</ul></div>
        <div class="fc-box"><span class="fc-lbl">Aide sociale & Réseau communautaire CH</span><ul>${(np.aide_sociale_reseau || []).map(function (x) { return `<li><b>${esc(x.acteur)}</b> : ${esc(x.role)}</li>`; }).join("") || "<li>—</li>"}</ul></div>
      </div>
      <div class="fc-grid2" style="margin-top:12px">
        <div class="fc-box"><span class="fc-lbl">Assurances sociales suisses (LAMal · LAA-SUVA · AI · PC/APG)</span><ul>${(np.assurances_sociales_ch || []).map(function (x) { return `<li><b>${esc(x.regime)}</b> : ${esc(x.demarche)}</li>`; }).join("") || "<li>—</li>"}</ul></div>
        <div class="fc-box-warn"><span class="fc-lbl">Droit médical & Éthique suisse (CC · CP · OAC · LEp)</span><ul>${(np.droit_ethique_suisse || []).map(function (x) { return `<li><b>${esc(x.base_legale)}</b> : ${esc(x.application)}</li>`; }).join("") || "<li>—</li>"}</ul></div>
      </div>
      ${renderAnglesTransversauxHtml(angles19)}`;

    // Onglet 4 : Surveillance Clinique + Bio & Escalade USI
    const t4 = `
      <div class="fc-grid2">
        <div class="fc-box"><span class="fc-lbl">Surveillance clinique</span><ul>${(se.surveillance_clinique || []).map(function (x) { return `<li><b>${esc(x.parametre)}</b> (${esc(x.frequence || "régulier")}) — <span class="fc-warn">Alerte :</span> ${esc(x.signe_alerte)}</li>`; }).join("") || "<li>—</li>"}</ul></div>
        <div class="fc-box"><span class="fc-lbl">Surveillance biologique & paraclinique</span><ul>${(se.surveillance_bio_paraclinique || []).map(function (x) { return `<li><b>${esc(x.marqueur)}</b> — Cinétique : ${esc(x.cinetique_attendue)}${x.toxicite_a_guetter ? ` · Toxicité : ${esc(x.toxicite_a_guetter)}` : ""}</li>`; }).join("") || "<li>—</li>"}</ul></div>
      </div>
      ${se.trajectoire_favorable ? `<p class="fc-note"><b>Trajectoire favorable attendue :</b> ${esc(se.trajectoire_favorable)}</p>` : ""}
      <div class="fc-box-warn" style="margin-top:10px"><span class="fc-lbl">Seuils objectifs d'escalade / transfert USI</span><ul>${(se.seuils_escalade_usi || []).map(function (x) { return `<li><b>${esc(x.seuil_objectif)}</b> → ${esc(x.action_escalade)}</li>`; }).join("") || "<li>—</li>"}</ul></div>`;

    // Onglet 5 : Critères & Checklist interactive de sortie CH
    const chkItems = cs.checklist_sortie_ch || [];
    const saved = loadChecklistState(ficheKey);
    const doneCount = chkItems.filter(function (c) { return saved[c.id]; }).length;
    const chkHtml = chkItems
      .map(function (c) {
        const checked = saved[c.id] ? " checked" : "";
        return `<label class="fc-chk-row"><input type="checkbox" data-fc-chk="${esc(c.id)}" data-fc-fkey="${esc(ficheKey)}"${checked}><span>${c.categorie ? `<span class="fc-pill">${esc(c.categorie)}</span> ` : ""}<b>${esc(c.item)}</b>${c.base_ch ? ` <small class="fc-muted">(${esc(c.base_ch)})</small>` : ""}${c.detail ? `<br><small>${esc(c.detail)}</small>` : ""}</span></label>`;
      })
      .join("");

    const t5 = `
      <div class="fc-box-ok"><span class="fc-lbl">Critères objectifs autorisant la sortie</span><ul>${(cs.criteres_objectifs_sortie || []).map(function (x) { return `<li>${esc(x)}</li>`; }).join("") || "<li>—</li>"}</ul></div>
      <div class="fc-chk-box" style="margin-top:12px">
        <div class="fc-chk-top"><span class="fc-lbl">Checklist concrète de sortie en Suisse (interactive)</span><span class="fc-chk-score" data-fc-chk-score>${doneCount} / ${chkItems.length} validés</span></div>
        ${chkHtml || "<p>—</p>"}
      </div>
      <div class="fc-grid2" style="margin-top:12px">
        <div class="fc-box-warn"><span class="fc-lbl">Signes de reconsultation urgente</span><ul>${(cs.signes_reconsultation_urgente || []).map(function (x) { return `<li>${esc(x)}</li>`; }).join("") || "<li>—</li>"}</ul></div>
        <div class="fc-box"><span class="fc-lbl">Date & modalité du 1er contrôle</span><p>${esc(cs.premier_controle || "—")}</p></div>
      </div>`;

    const badgeSrc = pec._source === "shard_v2"
      ? "#20 Prise en charge globale CH v2 (5 onglets · 19 Disciplines A→S)"
      : (pec._source === "natif" ? "#20 Prise en charge globale CH (5 onglets)" : "#20 Prise en charge globale CH (synthèse)");

    return renderTabsShell({
      idPrefix: "fc-pec",
      badge: badgeSrc,
      titre: "Prise en charge globale, disciplines transversales & sortie CH",
      sousTitre: "Filière & Buts en tête · Mesures générales & Pharma CH · Transversal A→S · Surveillance · Sortie",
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
   * 3. PERSISTANCE CHECKLIST, LIGHTBOX & INTERACTIONS DOM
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
.fc-btn,.fc-barre button{font:800 13.5px/1.2 var(--titre,"Atkinson Hyperlegible Next",sans-serif);color:var(--noir,#0f172a);background:linear-gradient(180deg,#fff,var(--vifclair,#eaf1ff));border:1px solid var(--pale2,#bfdbfe);border-radius:12px;padding:8px 13px;cursor:pointer;box-shadow:0 2px 0 var(--pale2,#bfdbfe);transition:transform .14s,background .14s}
.fc-btn:hover,.fc-barre button:hover{transform:translateY(-2px);background:linear-gradient(135deg,var(--pale,#dbeafe),var(--vifclair,#eaf1ff))}
.fc-barre{display:flex;flex-wrap:wrap;gap:8px;margin:10px 0 14px;padding:10px 12px;border-radius:14px;background:#f5f8fc;border:1px solid var(--bord,#dbe4ef);align-items:center}
.fc-barre .fc-barre-lbl{font:800 12px "Atkinson Hyperlegible Mono",monospace;text-transform:uppercase;color:var(--fonce,#1e3a8a);letter-spacing:.05em;margin-right:4px}
.fc-exam-link{border-bottom:2px solid var(--bleu,#1a56db);color:var(--bleu,#1a56db);font-weight:800;cursor:pointer;background:none;padding:0 1px;border-top:0;border-left:0;border-right:0;font-family:inherit;font-size:inherit}
.fc-exam-link:hover{background:#eef5ff;border-radius:4px}
.fc-syn-inline{background:linear-gradient(135deg,#fff,var(--vifclair,#eaf1ff));border:1px solid var(--pale2,#bfdbfe);border-left:6px solid var(--noir,#0f172a);border-radius:20px;padding:20px 26px;margin:22px 0;box-shadow:0 14px 28px -22px rgba(11,18,32,.35)}
.fc-syn-inline h3{margin:0 0 10px;font:800 20px/1.25 var(--titre,"Atkinson Hyperlegible Next",sans-serif);color:var(--noir,#0f172a);font-style:normal}
dialog.fc-dlg{border:0;border-radius:22px;padding:0;max-width:1120px;width:96vw;max-height:92vh;background:#fff;color:var(--texte,#0f172a);box-shadow:0 32px 90px rgba(11,18,32,.42);overflow:hidden}
dialog.fc-dlg[open]{display:flex;flex-direction:column}
dialog.fc-dlg::backdrop{background:rgba(11,18,32,.62);backdrop-filter:blur(3px)}
dialog.fc-lightbox{border:0;border-radius:18px;padding:0;max-width:94vw;max-height:94vh;background:#0e1522;color:#fff;box-shadow:0 32px 90px rgba(0,0,0,.65);overflow:hidden}
dialog.fc-lightbox[open]{display:flex;flex-direction:column}
dialog.fc-lightbox::backdrop{background:rgba(11,18,32,.84);backdrop-filter:blur(4px)}
.fc-lb-head{padding:12px 18px;display:flex;justify-content:space-between;align-items:center;gap:12px;border-bottom:1px solid #243047;background:#11192a}
.fc-lb-body{padding:14px 18px;overflow:auto;display:flex;flex-direction:column;align-items:center;gap:10px}
.fc-lb-body img{max-width:88vw;max-height:68vh;object-fit:contain;border-radius:10px;border:1px solid #2b3852}
.fc-lb-meta{max-width:860px;width:100%;font-size:13.5px;color:#e2e8f0;line-height:1.45}
.fc-lb-meta p{margin:4px 0}
.fc-tete{padding:16px 22px;background:linear-gradient(135deg,#fff,var(--vifclair,#eaf1ff));border-bottom:1px solid var(--pale2,#bfdbfe);display:flex;justify-content:space-between;gap:12px;align-items:flex-start}
.fc-tete h3{margin:2px 0 0;font:800 22px/1.2 var(--titre,"Atkinson Hyperlegible Next",sans-serif);color:var(--noir,#0f172a);font-style:normal}
.fc-badge{font:800 11.5px "Atkinson Hyperlegible Mono",monospace;text-transform:uppercase;letter-spacing:.06em;color:var(--fonce,#1e3a8a)}
.fc-sous{font-size:13.5px;color:var(--n3,#475569);margin-top:3px;font-weight:600}
.fc-tablist{display:grid;grid-template-columns:repeat(var(--fc-n,5),minmax(0,1fr));gap:6px;padding:10px 16px;background:#f5f8fc;border-bottom:1px solid var(--bord,#dbe4ef)}
.fc-tab{font:800 12px/1.25 var(--titre,"Atkinson Hyperlegible Next",sans-serif);color:var(--n2,#334155);background:#fff;border:1px solid var(--bord,#dbe4ef);border-radius:11px;padding:9px 7px;cursor:pointer;text-align:center;display:flex;flex-direction:column;align-items:center;justify-content:center;gap:2px;transition:background .15s,border-color .15s}
.fc-tab:hover:not(.is-disabled){border-color:var(--vif,#1a56db);background:var(--vifclair,#eaf1ff)}
.fc-tab.is-active{background:var(--noir,#0f172a);color:#fff;border-color:var(--noir,#0f172a);box-shadow:0 6px 14px -8px rgba(11,18,32,.55)}
.fc-tab.is-disabled{background:#eef2f7;color:#7b8798;border-style:dashed;opacity:.75}
.fc-tab .fc-nd{font:700 10px "Atkinson Hyperlegible Mono",monospace;text-transform:uppercase;color:#7b8798}
.fc-tab.is-active .fc-nd{color:#dbe4f0}
.fc-corps{padding:18px 22px 24px;overflow-y:auto;flex:1;background:#fff}
.fc-panel[hidden]{display:none}
.fc-grid2{display:grid;grid-template-columns:1fr 1fr;gap:12px}
.fc-box,.fc-box-ok,.fc-box-warn,.fc-box-annot,.fc-buts-head,.fc-card,.fc-transv-box{border-radius:14px;padding:12px 15px;border:1px solid var(--bord,#dbe4ef);background:#fcfdff}
.fc-box-ok{background:#f3fbf7;border-color:#bfe5d1;border-left:5px solid #0f7a4b}
.fc-box-warn{background:#fff7f5;border-color:#f6c7be;border-left:5px solid var(--rouge,#b00020)}
.fc-box-annot{background:#fff5f7;border-color:#f2b8c4;border-left:5px solid #b00020}
.fc-buts-head{background:linear-gradient(135deg,var(--vifclair,#eaf1ff),#fff);border-color:var(--pale2,#bfdbfe);border-left:6px solid var(--vif,#1a56db)}
.fc-card{margin-bottom:12px}.fc-card.is-focus{outline:2px solid var(--vif,#1a56db);background:var(--vifclair,#eaf1ff)}
.fc-card-red{border-left:5px solid var(--rouge,#b00020);background:#fff8f8}
.fc-card-atyp{border-left:5px solid #c2410c;background:#fffaf5}
.fc-card-syn{border-left:5px solid var(--noir,#0f172a)}
.fc-card-top{display:flex;justify-content:space-between;align-items:center;gap:8px;margin-bottom:8px;font-size:16px;color:var(--noir,#0f172a)}
.fc-q-patient{background:#eef5ff;border:1px solid #c9dffb;border-radius:11px;padding:9px 12px;margin-bottom:10px}
.fc-q-patient p{margin:3px 0 0;font-weight:700;color:var(--noir,#0f172a);text-align:left}
.fc-lbl{display:block;font:800 11.5px "Atkinson Hyperlegible Mono",monospace;text-transform:uppercase;letter-spacing:.05em;color:var(--fonce,#1e3a8a);margin-bottom:5px}
.fc-meta-row{display:flex;flex-wrap:wrap;gap:12px;font-size:13.5px;margin-top:8px;padding-top:8px;border-top:1px dashed var(--bord,#dbe4ef)}
.fc-warn{color:var(--rouge,#b00020)}
.fc-muted{color:#4b5d6e;font-size:13.5px}
.fc-pill{display:inline-block;font:700 11.5px "Atkinson Hyperlegible Mono",monospace;background:var(--vifclair,#eaf1ff);border:1px solid var(--pale2,#bfdbfe);color:var(--noir,#0f172a);border-radius:999px;padding:1px 8px}
.fc-pill-ia{display:inline-block;font:700 11px "Atkinson Hyperlegible Mono",monospace;background:#f3e8ff;border:1px solid #d8b4fe;color:#581c87;border-radius:999px;padding:2px 8px}
.fc-pill-red{display:inline-block;font:800 11px "Atkinson Hyperlegible Mono",monospace;background:#fde7e9;border:1px solid #f6b8bf;color:var(--rouge,#b00020);border-radius:999px;padding:2px 8px}
.fc-rang{display:inline-grid;place-items:center;min-width:24px;height:24px;padding:0 6px;border-radius:7px;background:var(--noir,#0f172a);color:#fff;font:800 12px "Atkinson Hyperlegible Mono",monospace;margin-right:4px}
.fc-note{margin:10px 0 0;padding:8px 12px;border-radius:10px;background:#f5f8fc;border:1px solid var(--bord,#dbe4ef);font-size:14px}
.fc-subh{font:800 15px var(--titre,"Atkinson Hyperlegible Next",sans-serif);color:var(--noir,#0f172a);margin:14px 0 6px;text-transform:uppercase;letter-spacing:.03em}
.fc-tab-wrap{overflow-x:auto;border:1px solid var(--bord,#dbe4ef);border-radius:12px;margin:6px 0}
.fc-tab-wrap table{width:100%;border-collapse:collapse;font-size:13.5px}
.fc-tab-wrap th{background:#11192a;color:#fff;padding:7px 10px;text-align:left}
.fc-tab-wrap td{padding:7px 10px;border-bottom:1px solid var(--bord,#dbe4ef);vertical-align:top}
.fc-dose{color:var(--bleu,#1a56db);font-weight:700}
.fc-mini-btn{font:800 12px var(--titre,"Atkinson Hyperlegible Next",sans-serif);color:var(--bleu,#1a56db);background:#eef5ff;border:1px solid #c5dcfb;border-radius:8px;padding:3px 8px;cursor:pointer;margin-left:4px}
.fc-mini-btn:hover{background:#dcebff}
.fc-empty{text-align:center;padding:28px 18px;background:#f7f9fc;border:1px dashed var(--bord,#dbe4ef);border-radius:16px;color:#4b5d6e}
.fc-lesion-box{margin-top:12px;padding:12px;border:1px solid var(--bord,#dbe4ef);border-radius:14px;background:#f9fbfe}
.fc-galerie-grid{display:grid;grid-template-columns:1fr;gap:12px;margin-top:8px}
.fc-galerie-grid.is-multi{grid-template-columns:repeat(auto-fit,minmax(300px,1fr))}
.fc-lesion-card{margin:0;padding:10px 12px;border:1px solid var(--bord,#dbe4ef);border-radius:12px;background:#fff;display:flex;flex-direction:column;gap:4px}
.fc-lesion-head{display:flex;justify-content:space-between;align-items:center;gap:8px;flex-wrap:wrap;margin-bottom:4px}
.fc-lesion-img-wrap{position:relative;text-align:center}
.fc-clin-img{max-width:100%;max-height:260px;border-radius:10px;display:block;margin:4px auto;border:1px solid var(--bord,#dbe4ef);cursor:zoom-in}
.fc-zoom-btn{position:absolute;right:8px;bottom:8px;font:700 11.5px "Atkinson Hyperlegible Mono",monospace;background:rgba(15,23,42,.82);color:#fff;border:1px solid rgba(255,255,255,.3);border-radius:8px;padding:4px 8px;cursor:pointer}
.fc-zoom-btn:hover{background:#0f172a}
.fc-transv-head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-bottom:10px}
.fc-transv-filters{display:flex;flex-wrap:wrap;gap:8px}
.fc-pair-picker{display:flex;flex-wrap:wrap;align-items:center;gap:10px;margin-bottom:10px;padding:8px 12px;background:#fff;border:1px solid var(--pale2,#bfdbfe);border-radius:12px;font-size:13.5px}
.fc-pair-select{min-width:190px;font:700 13px var(--titre,"Atkinson Hyperlegible Next",sans-serif);color:var(--noir,#0f172a);background:#f9fbfe;border:1px solid var(--bord,#dbe4ef);border-radius:9px;padding:6px 10px}
.fc-compare-head{display:flex;flex-wrap:wrap;justify-content:space-between;align-items:center;gap:10px;margin-bottom:12px;padding:10px 14px;background:#f5f8fc;border:1px solid var(--bord,#dbe4ef);border-radius:14px}
.fc-compare-head p{margin:0;flex:1;min-width:220px;font-size:14px;text-align:left}
.fc-btn-annot{font:800 14px var(--titre,"Atkinson Hyperlegible Next",sans-serif);color:#fff;background:#b00020;border:2px solid #8a0018;border-radius:12px;padding:9px 15px;cursor:pointer;box-shadow:0 4px 12px -4px rgba(176,0,32,.55);transition:transform .12s,background .12s}
.fc-btn-annot:hover{transform:translateY(-1px);background:#94001b}
.fc-btn-annot[aria-pressed="true"]{background:var(--noir,#0f172a);border-color:var(--noir,#0f172a)}
.fc-compare-grid{display:grid;grid-template-columns:1fr 1fr;gap:14px}
.fc-cliche-card{margin:0;border:1px solid var(--bord,#dbe4ef);border-radius:14px;padding:10px;background:#fcfdff}
.fc-cliche-card figcaption{font-size:13.5px;margin-bottom:8px;color:var(--noir,#0f172a)}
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
.fc-legende{font-size:13px;color:var(--n2,#334155);margin:6px 0 2px;text-align:left}
.fc-src-img{font-size:11.5px;color:#5a6b82}
.fc-chk-box{border:1px solid var(--bord,#dbe4ef);border-radius:14px;padding:12px 15px;background:#fcfdff}
.fc-chk-top{display:flex;justify-content:space-between;align-items:center;margin-bottom:8px}
.fc-chk-score{font:800 12.5px "Atkinson Hyperlegible Mono",monospace;color:#0f7a4b;background:#e8f7ef;padding:3px 9px;border-radius:999px}
.fc-chk-row{display:flex;gap:10px;align-items:flex-start;padding:7px 8px;border-radius:10px;cursor:pointer;border-bottom:1px solid #eef2f7}
.fc-chk-row:hover{background:#f5f8fc}
.fc-chk-row input{margin-top:3px;width:17px;height:17px;accent-color:#0f7a4b;flex:none}
.fc-close{border:1px solid var(--bord,#dbe4ef);background:#fff;color:var(--noir,#0f172a);border-radius:10px;width:34px;height:34px;font-size:20px;line-height:1;cursor:pointer;flex:none}
.fc-close:hover{background:#f1f5f9}
@media (max-width:860px){
  .fc-tablist{grid-template-columns:repeat(auto-fit,minmax(130px,1fr))}
  .fc-grid2,.fc-compare-grid,.fc-galerie-grid.is-multi{grid-template-columns:1fr}
  dialog.fc-dlg{width:98vw;max-height:94vh;border-radius:16px}
  .fc-corps{padding:14px}
}
@media print{
  .fc-hub,.fc-barre,dialog.fc-dlg,dialog.fc-lightbox{display:none!important}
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

  function openLightbox(meta) {
    if (typeof document === "undefined" || !meta || !meta.url) return;
    let lb = document.getElementById("fc-lightbox");
    if (!lb) {
      lb = document.createElement("dialog");
      lb.id = "fc-lightbox";
      lb.className = "fc-lightbox";
      document.body.appendChild(lb);
    }
    const badge = meta.sourceType === "ia_photorealiste"
      ? '<span class="fc-pill-ia">Illustration photoréaliste IA</span>'
      : '<span class="fc-pill">Photo clinique Open-Access</span>';
    lb.innerHTML = `
      <div class="fc-lb-head">
        <div><b>${esc(meta.title || "Cliché clinique")}</b> ${badge}</div>
        <button type="button" class="fc-close" data-fc-lb-close aria-label="Fermer le zoom">×</button>
      </div>
      <div class="fc-lb-body">
        <img src="${esc(meta.url)}" alt="${esc(meta.title || "Cliché clinique")}">
        <div class="fc-lb-meta">
          ${meta.desc ? `<p><b>Sémiologie :</b> ${esc(meta.desc)}</p>` : ""}
          ${meta.variantes ? `<p><b>Variantes (phototypes / stades) :</b> ${esc(meta.variantes)}</p>` : ""}
          ${meta.dd ? `<p><b>DD visuel :</b> ${esc(meta.dd)}</p>` : ""}
          ${meta.cred ? `<p><small>Crédit / Licence : ${esc(meta.cred)}</small></p>` : ""}
        </div>
      </div>`;
    const btnClose = lb.querySelector("[data-fc-lb-close]");
    if (btnClose) btnClose.onclick = function () { lb.close(); };
    lb.onclick = function (e) { if (e.target === lb) lb.close(); };
    if (typeof lb.showModal === "function") {
      if (!lb.open) lb.showModal();
    } else {
      lb.setAttribute("open", "");
    }
  }

  function bindDialogInteractions(dlg, modele, ficheKey, currentMod) {
    const closeBtn = dlg.querySelector(".fc-close");
    if (closeBtn) closeBtn.onclick = function () { dlg.close(); };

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
      t.onclick = function () { activateTab(i, false); };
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

    // Lightbox zoom plein écran au clic sur clichés cliniques / anapath / tracés
    dlg.querySelectorAll("[data-fc-zoom]").forEach(function (el) {
      el.onclick = function (e) {
        e.stopPropagation();
        openLightbox({
          url: el.dataset.fcZoom,
          title: el.dataset.fcZoomTitle || "",
          desc: el.dataset.fcZoomDesc || "",
          variantes: el.dataset.fcZoomVar || "",
          dd: el.dataset.fcZoomDd || "",
          cred: el.dataset.fcZoomCred || "",
          sourceType: el.dataset.fcZoomStype || "open_access"
        });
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

    // Sélecteur de paire d'imagerie multi-cas du SSP (#19 v1)
    const pairSel = dlg.querySelector("[data-fc-pair-select]");
    if (pairSel && currentMod) {
      pairSel.onchange = function () {
        const nextIdx = Number(pairSel.value) || 0;
        ouvrirModalite(currentMod, modele, ficheKey, nextIdx, 3);
      };
    }

    // Sélecteur de paire d'imagerie multi-cas (#19 v2 6 modalités)
    const pairSelV2 = dlg.querySelector("[data-fc-pair-select-v2]");
    if (pairSelV2) {
      pairSelV2.onchange = function () {
        const nextIdx = Number(pairSelV2.value) || 0;
        openModal(renderExplorationsModalitesV2Modal(modele.explorations, nextIdx), modele, ficheKey, null, 2);
      };
    }

    // Boutons internes ouvrant une fenêtre de modalité depuis le bilan par But
    dlg.querySelectorAll("[data-fc-open-mod]").forEach(function (btn) {
      btn.onclick = function () {
        const modId = btn.dataset.fcOpenMod;
        const mod = (modele.explorations.fenetres_modalites || []).find(function (m) { return m.id === modId; });
        if (mod) ouvrirModalite(mod, modele, ficheKey);
        else openModal(renderExplorationsModalitesV2Modal(modele.explorations), modele, ficheKey);
      };
    });

    // Filtre tableau 19 Disciplines Transversales CH A→S (#20 Onglet 3)
    const discSel = dlg.querySelector("[data-fc-disc-filter]");
    const freqSel = dlg.querySelector("[data-fc-freq-filter]");
    if (discSel || freqSel) {
      const rows = Array.from(dlg.querySelectorAll("[data-fc-angle-row]"));
      const cntEl = dlg.querySelector("[data-fc-disc-count]");
      const applyFilter = function () {
        const dVal = discSel ? discSel.value : "ALL";
        const fVal = freqSel ? freqSel.value : "ALL";
        let shown = 0;
        rows.forEach(function (r) {
          const okD = dVal === "ALL" || r.dataset.discCode === dVal;
          const okF = fVal === "ALL" || r.dataset.freq === fVal;
          if (okD && okF) {
            r.style.display = "";
            shown++;
          } else {
            r.style.display = "none";
          }
        });
        if (cntEl) cntEl.textContent = `${shown} / ${rows.length} angles affichés`;
      };
      if (discSel) discSel.onchange = applyFilter;
      if (freqSel) freqSel.onchange = applyFilter;
    }

    // Checklist interactive de sortie CH
    const chks = Array.from(dlg.querySelectorAll("[data-fc-chk]"));
    if (chks.length) {
      chks.forEach(function (inp) {
        inp.onchange = function () {
          const st = loadChecklistState(ficheKey);
          st[inp.dataset.fcChk] = inp.checked;
          saveChecklistState(ficheKey, st);
          const done = chks.filter(function (c) { return c.checked; }).length;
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
      const kws = (mod.mots_cles || []).filter(function (k) { return String(k).length >= 2; });
      for (const kw of kws) {
        const re = new RegExp("\\b(" + String(kw).replace(/[.*+?^${}()|[\]\\]/g, "\\$&") + ")\\b", "i");
        let done = false;
        for (const p of paras) {
          if (done) break;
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
              btn.onclick = function () { onOpen(mod); };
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
   * 4. MONTAGE NON-INTRUSIF DANS lecteur.html ET cours_ssp_individuel.html
   * ========================================================================= */

  function monter(d, fi) {
    if (typeof document === "undefined" || !d) return null;
    injectStyles();

    const art = document.getElementById("art") || document.getElementById("rMain");
    if (!art) return null;

    // Nettoyage idempotent si remonté sur le même conteneur
    art.querySelectorAll(".fc-hub, .fc-barre, #fc-synthese-syndromes").forEach(function (el) { el.remove(); });

    const modele = preparerModele(d, fi);
    const codeProfiles = String((d.meta && d.meta.code_profiles) || "").trim();
    const ficheId = resolveFicheId(d, fi);
    const ficheKey = (codeProfiles || "SSP") + "_" + ficheId;

    // Chargement non bloquant de l'index imagerie Comité 4 + shard SSP v2
    const refreshModele = function () {
      const fresh = preparerModele(d, fi);
      modele.anamnese = fresh.anamnese;
      modele.ippa = fresh.ippa;
      modele.explorations = fresh.explorations;
      modele.pec = fresh.pec;
      const synBox = document.getElementById("fc-synthese-syndromes");
      const syns = modele.anamnese.synthese_syndromes_anamnese || modele.anamnese.synthese_syndromes || [];
      if (synBox && syns.length) {
        synBox.innerHTML = `<h3>🧩 Synthèse des syndromes cliniques (avant examens complémentaires)</h3>${renderSyndromesHtml(syns)}`;
      }
    };

    if (!_imagerieIndex) {
      chargerImagerieIndex().then(function (idx) {
        if (idx) refreshModele();
      });
    }
    if (codeProfiles && !_shardCache.has(codeProfiles)) {
      chargerShardSSP(codeProfiles).then(function (sh) {
        if (sh) refreshModele();
      });
    }

    // 1) Hub discret sous l'en-tête .ent (lecteur.html) ou .r-hero (cours_ssp_individuel.html)
    const ent = art.querySelector(".ent") || art.querySelector(".r-hero");
    if (ent) {
      const hub = document.createElement("div");
      hub.className = "fc-hub";
      hub.innerHTML = `
        <button type="button" class="fc-btn" data-fc-act="anamnese">💬 Anamnèse ECOS · 4 onglets (#17)</button>
        <button type="button" class="fc-btn" data-fc-act="ippa">🩺 Status IPPA · 5 onglets (#18)</button>
        <button type="button" class="fc-btn" data-fc-act="bilan">🧪 Explorations par But (#19)</button>
        <button type="button" class="fc-btn" data-fc-act="modalites6">🔬 6 Modalités Paracliniques (#19)</button>
        <button type="button" class="fc-btn" data-fc-act="pec">🏥 Prise en charge globale CH · 5 onglets (#20)</button>`;
      ent.insertAdjacentElement("afterend", hub);
      hub.querySelector('[data-fc-act="anamnese"]').onclick = function () { openModal(renderAnamneseModal(modele.anamnese), modele, ficheKey); };
      hub.querySelector('[data-fc-act="ippa"]').onclick = function () { openModal(renderIPPAModal(modele.ippa), modele, ficheKey); };
      hub.querySelector('[data-fc-act="bilan"]').onclick = function () { openModal(renderBilanParButModal(modele.explorations), modele, ficheKey); };
      hub.querySelector('[data-fc-act="modalites6"]').onclick = function () { openModal(renderExplorationsModalitesV2Modal(modele.explorations), modele, ficheKey); };
      hub.querySelector('[data-fc-act="pec"]').onclick = function () { openModal(renderPECModal(modele.pec, ficheKey), modele, ficheKey); };
    }

    // 2) Section 4 : barre Anamnèse ECOS + signes cliquables
    const s4El = document.getElementById("p4") || document.getElementById("sec-4");
    if (s4El) {
      const b4 = document.createElement("div");
      b4.className = "fc-barre";
      const topTriplets = (modele.anamnese.triplets_questions || modele.anamnese.triplets_anamnese || []).slice(0, 4);
      b4.innerHTML = `<span class="fc-barre-lbl">CS ECOS</span><button type="button" data-fc-open-anamn>💬 Questions patient « … ? » & Variantes atypiques</button>` +
        topTriplets.map(function (t, i) { return `<button type="button" data-fc-trip="${i}">ⓘ ${esc(t.signe)}</button>`; }).join("");
      const h2 = s4El.querySelector("h2");
      if (h2) h2.insertAdjacentElement("afterend", b4);
      b4.querySelector("[data-fc-open-anamn]").onclick = function () { openModal(renderAnamneseModal(modele.anamnese), modele, ficheKey); };
      b4.querySelectorAll("[data-fc-trip]").forEach(function (btn) {
        btn.onclick = function () { openModal(renderAnamneseModal(modele.anamnese, Number(btn.dataset.fcTrip)), modele, ficheKey); };
      });
    }

    // 3) Section 5 : barre IPPA 5 onglets + Synthèse des syndromes en clôture Anamnèse + Status
    const s5El = document.getElementById("p5") || document.getElementById("sec-5");
    if (s5El) {
      const b5 = document.createElement("div");
      b5.className = "fc-barre";
      b5.innerHTML = `<span class="fc-barre-lbl">Status IPPA</span><button type="button" data-fc-open-ippa>🩺 Ouvrir la fenêtre Examen physique (5 onglets · Galerie clinique)</button>`;
      const h2 = s5El.querySelector("h2");
      if (h2) h2.insertAdjacentElement("afterend", b5);
      b5.querySelector("[data-fc-open-ippa]").onclick = function () { openModal(renderIPPAModal(modele.ippa), modele, ficheKey); };

      const syns = modele.anamnese.synthese_syndromes_anamnese || modele.anamnese.synthese_syndromes || [];
      if (syns.length) {
        const synBox = document.createElement("div");
        synBox.className = "fc-syn-inline";
        synBox.id = "fc-synthese-syndromes";
        synBox.innerHTML = `<h3>🧩 Synthèse des syndromes cliniques (avant examens complémentaires)</h3>${renderSyndromesHtml(syns)}`;
        s5El.insertAdjacentElement("afterend", synBox);
      }
    }

    // 4) Section 9 : barre Bilan par But + 6 Modalités v2 + puces de modalités + mots cliquables dans le texte
    const s9El = document.getElementById("p9") || document.getElementById("sec-9");
    if (s9El) {
      const mods = modele.explorations.fenetres_modalites || [];
      const b9 = document.createElement("div");
      b9.className = "fc-barre";
      const iconFor = { fonctionnel: "⚡", biologie: "🧬", imagerie: "🩻" };
      b9.innerHTML = `<span class="fc-barre-lbl">Paraclinique</span><button type="button" data-fc-open-but>🧪 Bilan par But</button><button type="button" data-fc-open-mod6>🔬 6 Modalités v2</button>` +
        mods.map(function (m, i) { return `<button type="button" data-fc-mod-idx="${i}">${iconFor[m.type_modalite] || "🔬"} ${esc(m.titre)}</button>`; }).join("");
      const h2 = s9El.querySelector("h2");
      if (h2) h2.insertAdjacentElement("afterend", b9);
      b9.querySelector("[data-fc-open-but]").onclick = function () { openModal(renderBilanParButModal(modele.explorations), modele, ficheKey); };
      b9.querySelector("[data-fc-open-mod6]").onclick = function () { openModal(renderExplorationsModalitesV2Modal(modele.explorations), modele, ficheKey); };
      b9.querySelectorAll("[data-fc-mod-idx]").forEach(function (btn) {
        btn.onclick = function () {
          const curMods = (modele.explorations && modele.explorations.fenetres_modalites) || mods;
          const target = curMods[Number(btn.dataset.fcModIdx)] || mods[Number(btn.dataset.fcModIdx)];
          if (target) ouvrirModalite(target, modele, ficheKey);
        };
      });
      linkExamTermsInSection(s9El, mods, function (mod) {
        const curMods = (modele.explorations && modele.explorations.fenetres_modalites) || mods;
        const live = curMods.find(function (m) { return m.id === mod.id; }) || mod;
        ouvrirModalite(live, modele, ficheKey);
      });
    }

    // 5) Section 10 (ou 11) : barre Prise en charge globale CH (5 onglets)
    const s10El = document.getElementById("p10") || document.getElementById("sec-10") || document.getElementById("p11") || document.getElementById("sec-11");
    if (s10El) {
      const b10 = document.createElement("div");
      b10.className = "fc-barre";
      b10.innerHTML = `<span class="fc-barre-lbl">PEC Globale CH</span><button type="button" data-fc-open-pec>🏥 Ouvrir la Prise en charge globale CH (5 onglets · 19 Disciplines A→S · Sortie)</button>`;
      const h2 = s10El.querySelector("h2");
      if (h2) h2.insertAdjacentElement("afterend", b10);
      b10.querySelector("[data-fc-open-pec]").onclick = function () { openModal(renderPECModal(modele.pec, ficheKey), modele, ficheKey); };
    }

    return modele;
  }

  return {
    VERSION: VERSION,
    COULEUR_ANNOTATION: COULEUR_ANNOTATION,
    IPPA_ORDRE: IPPA_ORDRE,
    MODALITE_TABS: MODALITE_TABS,
    MODALITES_V2_TABS: MODALITES_V2_TABS,
    PEC_TABS: PEC_TABS,
    getBaseUrl: getBaseUrl,
    resolveMediaUrl: resolveMediaUrl,
    setImagerieIndex: setImagerieIndex,
    getImagerieIndex: getImagerieIndex,
    chargerImagerieIndex: chargerImagerieIndex,
    setShardCache: setShardCache,
    getShardCache: getShardCache,
    chargerShardSSP: chargerShardSSP,
    preparerModele: preparerModele,
    renderAnamneseModal: renderAnamneseModal,
    renderIPPAModal: renderIPPAModal,
    renderBilanParButModal: renderBilanParButModal,
    renderModaliteModal: renderModaliteModal,
    renderExplorationsModalitesV2Modal: renderExplorationsModalitesV2Modal,
    renderPECModal: renderPECModal,
    monter: monter
  };
});
