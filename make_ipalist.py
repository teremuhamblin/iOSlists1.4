#!/usr/bin/env python3
"""iOSlists1.4 - make_ipalist.py (v1.4.1, version minimale)

Génère IPAList.txt (dossier, fichier, taille, SHA-256, état LFS).
Python 3.8+, bibliothèque standard uniquement.
"""
import hashlib
from datetime import date
from pathlib import Path

VERSION = "1.4.1"
LARGEUR = 70
LFS_ENTETE = b"version https://git-lfs.github.com/spec/v1"
racine = Path(".")

lignes = [
    f"iOSlists1.4 v{VERSION} – IPAList.txt",
    f"Généré le : {date.today()}",
    "Format : Dossier | Fichier | Taille (octets) | SHA-256 | LFS",
    "=" * LARGEUR,
]


def sha256(chemin):
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def est_pointeur_lfs(chemin):
    try:
        with open(chemin, "rb") as f:
            return f.read(len(LFS_ENTETE)) == LFS_ENTETE
    except OSError:
        return False


total = pointeurs = erreurs = 0
for dossier in sorted(p for p in racine.iterdir() if p.is_dir() and not p.name.startswith(".")):
    ipas = sorted(dossier.rglob("*.ipa"))
    if not ipas:
        continue
    lignes += ["", f"[{dossier.name}]"]
    for ipa in ipas:
        try:
            lfs = est_pointeur_lfs(ipa)
            taille = ipa.stat().st_size
            empreinte = sha256(ipa)
            etat = "pointeur non résolu" if lfs else "ok"
        except OSError:
            taille, empreinte, etat, lfs = 0, "?", "erreur", False
            erreurs += 1
        pointeurs += lfs
        lignes.append(f"{dossier.name} | {ipa.name} | {taille} | {empreinte} | {etat}")
        total += 1

lignes += ["", "=" * LARGEUR,
           f"Total : {total} IPA | {pointeurs} pointeur(s) LFS non résolu(s) | {erreurs} erreur(s)"]
if pointeurs:
    lignes.append("Astuce : lancez `git lfs pull` pour récupérer les IPA manquantes.")

Path("IPAList.txt").write_text("\n".join(lignes) + "\n", encoding="utf-8")
