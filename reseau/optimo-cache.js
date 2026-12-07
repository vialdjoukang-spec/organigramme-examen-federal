/* optimo-cache.js — Cache collectif L0 (Mémoire) + L1 (IndexedDB) indexé par SHA-256.
   Évite de re-télécharger et re-parser les gros JSON (ponts.json 1,9 Mo, xai.json 10,7 Mo,
   gemini.json 7,7 Mo, CATALOG_248.json, manifeste.json, fiches de cours) tant que leur
   empreinte SHA-256 dans hashes.json ou dans le catalogue n'a pas changé. */
(function () {
  if (window.VialOptimo) return;
  const DB_NAME = "vial-optimo-cache-v1";
  const STORE = "blobs";
  const MEM = new Map();
  const INFLIGHT = new Map();
  let dbPromise = null;
  let hashesPromise = null;

  const ICI = (document.currentScript && document.currentScript.src) || "";
  const BASE_RESEAU = ICI ? ICI.slice(0, ICI.lastIndexOf("/") + 1) : "https://vialdjoukang-spec.github.io/organigramme-examen-federal/reseau/";
  const SITE_ROOT = BASE_RESEAU.replace(/reseau\/$/, "");

  function openDB() {
    if (dbPromise) return dbPromise;
    if (typeof indexedDB === "undefined") return Promise.resolve(null);
    dbPromise = new Promise((resolve) => {
      try {
        const req = indexedDB.open(DB_NAME, 1);
        req.onupgradeneeded = () => {
          const db = req.result;
          if (!db.objectStoreNames.contains(STORE)) db.createObjectStore(STORE);
        };
        req.onsuccess = () => resolve(req.result);
        req.onerror = () => resolve(null);
      } catch (_) {
        resolve(null);
      }
    });
    return dbPromise;
  }

  async function idbGet(key) {
    const db = await openDB();
    if (!db) return null;
    return new Promise((resolve) => {
      try {
        const tx = db.transaction(STORE, "readonly");
        const req = tx.objectStore(STORE).get(key);
        req.onsuccess = () => resolve(req.result || null);
        req.onerror = () => resolve(null);
      } catch (_) {
        resolve(null);
      }
    });
  }

  async function idbPut(key, val) {
    const db = await openDB();
    if (!db) return;
    return new Promise((resolve) => {
      try {
        const tx = db.transaction(STORE, "readwrite");
        tx.objectStore(STORE).put(val, key);
        tx.oncomplete = () => resolve();
        tx.onerror = () => resolve();
      } catch (_) {
        resolve();
      }
    });
  }

  function absUrl(url) {
    try {
      return new URL(url, location.href).href;
    } catch (_) {
      return String(url);
    }
  }

  function relKeyForHash(fullUrl) {
    if (fullUrl.startsWith(SITE_ROOT)) return fullUrl.slice(SITE_ROOT.length).split("?")[0].split("#")[0];
    const m = fullUrl.match(/organigramme-examen-federal\/([^?#]+)/);
    return m ? m[1] : "";
  }

  async function getHashes() {
    if (hashesPromise) return hashesPromise;
    hashesPromise = (async () => {
      try {
        const raw = sessionStorage.getItem("vial-optimo-hashes");
        if (raw) {
          const parsed = JSON.parse(raw);
          if (parsed && Date.now() - (parsed._ts || 0) < 60000 && parsed.files) return parsed.files;
        }
      } catch (_) {}
      try {
        const r = await fetch(BASE_RESEAU + "hashes.json", { cache: "no-cache" });
        if (!r.ok) return {};
        const j = await r.json();
        const files = (j && j.files) || {};
        try {
          sessionStorage.setItem("vial-optimo-hashes", JSON.stringify({ _ts: Date.now(), files }));
        } catch (_) {}
        return files;
      } catch (_) {
        return {};
      }
    })();
    return hashesPromise;
  }

  async function fetchJSON(url, opts) {
    const o = opts || {};
    const full = absUrl(url);
    let expectedSha = o.sha || "";
    if (!expectedSha && !o.skipHashes) {
      const rel = relKeyForHash(full);
      if (rel) {
        const hashes = await getHashes();
        if (hashes[rel]) expectedSha = hashes[rel];
      }
    }

    const memHit = MEM.get(full);
    if (memHit && (!expectedSha || memHit.sha === expectedSha)) {
      return memHit.data;
    }

    if (INFLIGHT.has(full)) return INFLIGHT.get(full);

    const task = (async () => {
      const cached = await idbGet(full);
      const ttlMs = typeof o.ttlMs === "number" ? o.ttlMs : 300000;
      const freshBySha = Boolean(cached && expectedSha && cached.sha === expectedSha);
      const freshByTtl = Boolean(cached && !expectedSha && Date.now() - (cached.ts || 0) < ttlMs);

      if (freshBySha || freshByTtl) {
        MEM.set(full, { sha: cached.sha || expectedSha, data: cached.data });
        return cached.data;
      }

      const headers = {};
      if (cached && cached.etag) headers["If-None-Match"] = cached.etag;

      try {
        const ctrl = typeof AbortController !== "undefined" && o.timeoutMs ? new AbortController() : null;
        let timer = null;
        if (ctrl) timer = setTimeout(() => ctrl.abort(), o.timeoutMs);
        const resp = await fetch(full, {
          headers,
          cache: expectedSha ? "force-cache" : "no-cache",
          signal: ctrl ? ctrl.signal : undefined,
        });
        if (timer) clearTimeout(timer);

        if (resp.status === 304 && cached) {
          cached.ts = Date.now();
          MEM.set(full, { sha: cached.sha || expectedSha, data: cached.data });
          idbPut(full, cached);
          return cached.data;
        }
        if (!resp.ok) throw new Error("HTTP " + resp.status);
        const data = await resp.json();
        const etag = resp.headers.get("ETag") || "";
        const sha = expectedSha || (data && (data.empreinte || data.sha)) || etag || "";
        const entry = { sha, etag, ts: Date.now(), data };
        MEM.set(full, { sha, data });
        idbPut(full, entry);
        return data;
      } catch (err) {
        // Repli résilient sur le cache IndexedDB si hors-ligne
        if (cached && cached.data) {
          MEM.set(full, { sha: cached.sha || "", data: cached.data });
          return cached.data;
        }
        throw err;
      }
    })();

    INFLIGHT.set(full, task);
    try {
      return await task;
    } finally {
      INFLIGHT.delete(full);
    }
  }

  function prefetch(url, opts) {
    const full = absUrl(url);
    if (MEM.has(full) || INFLIGHT.has(full)) return;
    fetchJSON(url, opts).catch(() => {});
  }

  window.VialOptimo = { fetchJSON, prefetch, getHashes, idbGet, idbPut };
})();
