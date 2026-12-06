#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Recolle les parties texte de l'archive, vérifie les sha256, extrait QCMs_XAI/.
Usage : python3 RECONSTITUER.py   (dans le dossier reprise_production/, parties .part01 .part02 … présentes)
"""
import base64, hashlib, sys, zipfile
from pathlib import Path
ici = Path(__file__).resolve().parent
ZIP_SHA = "1e25d478d36f70059aa8c86420bcde037a951d0da48a3d257f025781b422c575"
PARTIES = [
 [
  "QCMs_XAI_reprise.zip.b64.part01",
  "4ecb26e927b96357eb34fc9d7c36dc7c8808e2cda82ed20bcce494f89ac9fbe8"
 ],
 [
  "QCMs_XAI_reprise.zip.b64.part02",
  "89dda1f7e6bbfd47a207dc9442ebcfddb647f6fa8016832ded839c70dafdb60a"
 ],
 [
  "QCMs_XAI_reprise.zip.b64.part03",
  "4681db82931662e9edee8d802ca3be9b23cd05f85a7bf544378bcfc9d601de64"
 ]
]
buf = []
for nom, sha in PARTIES:
    p = ici / nom
    if not p.is_file():
        sys.exit(f"KO | partie manquante : {nom}")
    t = p.read_bytes()
    if hashlib.sha256(t).hexdigest() != sha:
        sys.exit(f"KO | sha256 différent pour {nom}")
    buf.append(t)
raw = base64.b64decode(b"".join(buf))
if hashlib.sha256(raw).hexdigest() != ZIP_SHA:
    sys.exit("KO | sha256 de l'archive reconstituée différent")
z = ici / "QCMs_XAI_reprise.zip"
z.write_bytes(raw)
zipfile.ZipFile(z).extractall(ici)
print("OK | archive reconstituée et extraite :", ici / "QCMs_XAI")
print("Suite : cd QCMs_XAI && python3 TEST_ACTIVATION.py")
