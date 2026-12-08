#!/usr/bin/env python3
"""iOSlists1.4 - make_ipalist.py (v1.4.1)

Génère IPAList.txt, IPAList.json et IPAEncrypted.txt.
Python 3.8+, bibliothèque standard uniquement.
"""
import hashlib
import json
import plistlib
import struct
import zipfile
from datetime import date
from pathlib import Path

VERSION = "1.4.1"
LARGEUR = 80
LFS_ENTETE = b"version https://git-lfs.github.com/spec/v1"
LC_ENCRYPTION_INFO, LC_ENCRYPTION_INFO_64 = 0x21, 0x2C

CPU = {
    (7, None): "i386",
    (0x01000007, None): "x86_64",
    (12, 6): "armv6", (12, 7): "armv5", (12, 9): "armv7", (12, 10): "armv7f",
    (12, 11): "armv7s", (12, 12): "armv7k",
    (0x0100000C, 0): "arm64", (0x0100000C, 1): "arm64v8", (0x0100000C, 2): "arm64e",
    (0x0200000C, None): "arm64_32",
}
TABLE_MAGIC = {0xFEEDFACE: ("<", 28), 0xFEEDFACF: ("<", 32),
               0xCEFAEDFE: (">", 28), 0xCFFAEDFE: (">", 32)}


def nom_cpu(cputype, subtype):
    sub = subtype & 0x00FFFFFF
    return CPU.get((cputype, sub)) or CPU.get((cputype, None)) or f"cpu{cputype}/{sub}"


def est_pointeur_lfs(chemin):
    try:
        with open(chemin, "rb") as f:
            return f.read(len(LFS_ENTETE)) == LFS_ENTETE
    except OSError:
        return False


def sha256(chemin):
    h = hashlib.sha256()
    with open(chemin, "rb") as f:
        for bloc in iter(lambda: f.read(1 << 20), b""):
            h.update(bloc)
    return h.hexdigest()


def lire_slice(data, off):
    """Retourne (arch, cryptid) pour une slice Mach-O, ou None."""
    if off < 0 or off + 28 > len(data):
        return None
    magic = struct.unpack_from("<I", data, off)[0]
    if magic not in TABLE_MAGIC:
        return None
    e, taille_en_tete = TABLE_MAGIC[magic]
    if off + taille_en_tete > len(data):
        return None
    cputype, subtype, _ft, ncmds, _sz, _fl = struct.unpack_from(e + "6I", data, off + 4)
    arch = nom_cpu(cputype, subtype)
    p = off + taille_en_tete
    cryptid = None
    for _ in range(min(ncmds, 4096)):
        if p + 8 > len(data):
            break
        cmd, cmdsize = struct.unpack_from(e + "2I", data, p)
        if cmdsize < 8:
            break
        if cmd in (LC_ENCRYPTION_INFO, LC_ENCRYPTION_INFO_64) and p + 20 <= len(data):
            _off, _size, cryptid = struct.unpack_from(e + "3I", data, p + 8)
            break
        p += cmdsize
    return arch, cryptid


def analyser_macho(data):
    """Retourne la liste [(arch, cryptid)] ou None."""
    if len(data) < 8:
        return None
    magic = data[:4]
    if magic in (b"\xca\xfe\xba\xbe", b"\xca\xfe\xba\xbf"):
        n = struct.unpack_from(">I", data, 4)[0]
        if n == 0 or n > 30:
            return None
        est64 = magic == b"\xca\xfe\xba\xbf"
        pas = 32 if est64 else 20
        slices = []
        for i in range(n):
            pos = 8 + i * pas
            if pos + pas > len(data):
                break
            if est64:
                _, _, off, _, _, _ = struct.unpack_from(">2iQQII", data, pos)
            else:
                _, _, off, _, _ = struct.unpack_from(">2i3I", data, pos)
            s = lire_slice(data, off)
            if s:
                slices.append(s)
        return slices or None
    s = lire_slice(data, 0)
    return [s] if s else None


def statut_chiffrement(slices):
    if slices is None:
        return "Inconnu"
    ids = [c for _, c in slices]
    if any(c not in (None, 0) for c in ids):
        return "CHIFFRÉE"
    if all(c is None for c in ids):
        return "Sans chiffrement"
    return "Déchiffrée"


def analyser_ipa(chemin):
    res = {"nom": "?", "bundle_id": "?", "version": "?", "build": "?",
           "ios_min": "?", "archs": [], "chiffrement": "Inconnu",
           "compatible_ios11": None, "lfs_non_resolu": False, "erreur": None}
    if est_pointeur_lfs(chemin):
        res["lfs_non_resolu"] = True
        res["erreur"] = "Pointeur LFS non résolu (git lfs pull)"
        return res
    try:
        with zipfile.ZipFile(chemin) as z:
            plists = [n for n in z.namelist()
                      if n.count("/") == 2 and n.startswith("Payload/")
                      and n.endswith(".app/Info.plist")]
            if not plists:
                res["erreur"] = "Info.plist introuvable"
                return res
            info = plistlib.loads(z.read(plists[0]))
            res.update({
                "nom": info.get("CFBundleDisplayName") or info.get("CFBundleName") or "?",
                "bundle_id": info.get("CFBundleIdentifier", "?"),
                "version": info.get("CFBundleShortVersionString") or info.get("CFBundleVersion", "?"),
                "build": info.get("CFBundleVersion", "?"),
                "ios_min": info.get("MinimumOSVersion", "?"),
            })
            exe = info.get("CFBundleExecutable")
            if not exe:
                res["erreur"] = "CFBundleExecutable absent"
                return res
            chemin_exe = plists[0].rsplit("/", 1)[0] + "/" + exe
            slices = analyser_macho(z.read(chemin_exe))
            res["chiffrement"] = statut_chiffrement(slices)
            if slices:
                res["archs"] = sorted({a for a, _ in slices})
                res["compatible_ios11"] = any(a.startswith("arm64") for a in res["archs"])
    except (zipfile.BadZipFile, plistlib.InvalidFileException, KeyError,
            struct.error, OSError, ValueError, MemoryError) as ex:
        res["erreur"] = f"{type(ex).__name__}: {ex}"
    return res


def generer(racine=Path(".")):
    racine = Path(racine)
    lignes = [
        f"iOSlists1.4 v{VERSION} – IPAList.txt",
        f"Généré le : {date.today()}",
        "Format : Dossier | Fichier | Nom | Bundle ID | Version (build) | iOS min | "
        "Archs | iOS 11+ | Chiffrement | Taille | SHA-256",
        "=" * LARGEUR,
    ]
    export, chemins_chiffres = [], []
    total = erreurs = pointeurs = 0

    dossiers = sorted(p for p in racine.iterdir() if p.is_dir() and not p.name.startswith("."))
    for dossier in dossiers:
        ipas = sorted(dossier.rglob("*.ipa"))
        if not ipas:
            continue
        lignes += ["", f"[{dossier.name}]"]
        for ipa in ipas:
            m = analyser_ipa(ipa)
            h, taille = sha256(ipa), ipa.stat().st_size
            c11 = {True: "oui", False: "non", None: "?"}[m["compatible_ios11"]]
            lignes.append(
                f"{dossier.name} | {ipa.name} | {m['nom']} | {m['bundle_id']} | "
                f"{m['version']} ({m['build']}) | {m['ios_min']} | "
                f"{','.join(m['archs']) or '?'} | {c11} | {m['chiffrement']} | {taille} | {h}"
            )
            export.append({"dossier": dossier.name, "fichier": ipa.name,
                           "taille": taille, "sha256": h, **m})
            total += 1
            if m["chiffrement"] == "CHIFFRÉE":
                chemins_chiffres.append(ipa.relative_to(racine).as_posix())
            erreurs += m["erreur"] is not None
            pointeurs += m["lfs_non_resolu"]

    lignes += ["", "=" * LARGEUR,
               f"Total : {total} IPA | {len(chemins_chiffres)} chiffrée(s) | "
               f"{erreurs} erreur(s) d'analyse | {pointeurs} pointeur(s) LFS non résolu(s)"]
    if pointeurs:
        lignes.append("Astuce : lancez `git lfs pull` pour récupérer les IPA manquantes.")

    (racine / "IPAList.txt").write_text("\n".join(lignes) + "\n", encoding="utf-8")
    (racine / "IPAList.json").write_text(
        json.dumps(export, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")
    (racine / "IPAEncrypted.txt").write_text(
        "\n".join(chemins_chiffres) + ("\n" if chemins_chiffres else ""), encoding="utf-8")
    return export


def main():
    generer(Path("."))


if __name__ == "__main__":
    main()
