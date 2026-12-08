import hashlib
from datetime import date
from pathlib import Path

racine = Path(".")
lignes = [
    "iOSlists1.4 – IPAList.txt",
    f"Généré le : {date.today()}",
    "Format : Dossier | Nom du fichier | Taille (octets) | SHA-256",
    "=" * 58,
]

def sha256(chemin):
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()

total = 0
for dossier in sorted(p for p in racine.iterdir() if p.is_dir() and not p.name.startswith(".")):
    ipas = sorted(dossier.rglob("*.ipa"))
    if not ipas:
        continue
    lignes += ["", f"[{dossier.name}]"]
    for ipa in ipas:
        lignes.append(f"{dossier.name} | {ipa.name} | {ipa.stat().st_size} | {sha256(ipa)}")
        total += 1

lignes += ["", "=" * 58, f"Total : {total} IPA"]
Path("IPAList.txt").write_text("\n".join(lignes), encoding="utf-8")
