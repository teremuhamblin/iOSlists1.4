import json
import plistlib
import struct
import sys
import tempfile
import unittest
import zipfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import make_ipalist as m  # noqa: E402


def macho32(subtype=9, cryptid=None):
    """Mach-O 32 bits little-endian (armv7 par défaut)."""
    if cryptid is None:
        return struct.pack("<7I", 0xFEEDFACE, 12, subtype, 2, 0, 0, 0)
    entete = struct.pack("<7I", 0xFEEDFACE, 12, subtype, 2, 1, 20, 0)
    return entete + struct.pack("<5I", 0x21, 20, 0, 0, cryptid)


def macho64(cryptid=0):
    """Mach-O 64 bits little-endian (arm64)."""
    entete = struct.pack("<8I", 0xFEEDFACF, 0x0100000C, 0, 2, 1, 24, 0, 0)
    return entete + struct.pack("<6I", 0x2C, 24, 0, 0, cryptid, 0)


def fat(*slices):
    n = len(slices)
    off = 8 + 20 * n
    tete, corps = struct.pack(">II", 0xCAFEBABE, n), b""
    for s in slices:
        cpu, sub = struct.unpack_from("<2I", s, 4)
        tete += struct.pack(">5I", cpu, sub, off + len(corps), len(s), 12)
        corps += s
    return tete + corps


def creer_ipa(chemin, binaire, **plist):
    info = {"CFBundleExecutable": "App", "CFBundleIdentifier": "com.test.app",
            "CFBundleDisplayName": "App", "CFBundleShortVersionString": "1.0",
            "CFBundleVersion": "1", "MinimumOSVersion": "6.0"}
    info.update(plist)
    with zipfile.ZipFile(chemin, "w") as z:
        z.writestr("Payload/App.app/Info.plist", plistlib.dumps(info))
        z.writestr("Payload/App.app/App", binaire)


class TestAnalyse(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self._tmp.name)

    def tearDown(self):
        self._tmp.cleanup()

    def test_chiffree(self):
        p = self.dir / "a.ipa"
        creer_ipa(p, macho32(cryptid=1))
        r = m.analyser_ipa(p)
        self.assertEqual(r["chiffrement"], "CHIFFRÉE")
        self.assertEqual(r["archs"], ["armv7"])
        self.assertFalse(r["compatible_ios11"])

    def test_dechiffree(self):
        p = self.dir / "a.ipa"
        creer_ipa(p, macho32(cryptid=0))
        self.assertEqual(m.analyser_ipa(p)["chiffrement"], "Déchiffrée")

    def test_sans_chiffrement(self):
        p = self.dir / "a.ipa"
        creer_ipa(p, macho32(cryptid=None))
        self.assertEqual(m.analyser_ipa(p)["chiffrement"], "Sans chiffrement")

    def test_fat_armv7_arm64(self):
        p = self.dir / "a.ipa"
        creer_ipa(p, fat(macho32(cryptid=0), macho64(cryptid=0)))
        r = m.analyser_ipa(p)
        self.assertEqual(r["archs"], ["arm64", "armv7"])
        self.assertTrue(r["compatible_ios11"])

    def test_fat_une_slice_chiffree(self):
        p = self.dir / "a.ipa"
        creer_ipa(p, fat(macho32(cryptid=0), macho64(cryptid=1)))
        self.assertEqual(m.analyser_ipa(p)["chiffrement"], "CHIFFRÉE")

    def test_zip_corrompu(self):
        p = self.dir / "a.ipa"
        p.write_bytes(b"ceci n'est pas un zip")
        r = m.analyser_ipa(p)
        self.assertEqual(r["chiffrement"], "Inconnu")
        self.assertIsNotNone(r["erreur"])

    def test_pointeur_lfs(self):
        p = self.dir / "a.ipa"
        p.write_bytes(m.LFS_ENTETE + b"\noid sha256:abc\nsize 123\n")
        r = m.analyser_ipa(p)
        self.assertTrue(r["lfs_non_resolu"])
        self.assertEqual(r["chiffrement"], "Inconnu")

    def test_macho_tronque(self):
        p = self.dir / "a.ipa"
        creer_ipa(p, macho32(cryptid=1)[:10])
        self.assertEqual(m.analyser_ipa(p)["chiffrement"], "Inconnu")


class TestGeneration(unittest.TestCase):
    def test_sorties(self):
        with tempfile.TemporaryDirectory() as t:
            racine = Path(t)
            (racine / "iOS_6.0").mkdir()
            (racine / "PossiblyBroken").mkdir()
            creer_ipa(racine / "iOS_6.0" / "a.ipa", macho32(cryptid=1))
            creer_ipa(racine / "iOS_6.0" / "b.ipa", macho32(cryptid=0))
            (racine / "PossiblyBroken" / "c.ipa").write_bytes(b"x")
            export = m.generer(racine)
            self.assertEqual(len(export), 3)
            txt = (racine / "IPAList.txt").read_text(encoding="utf-8")
            self.assertIn("Total : 3 IPA | 1 chiffrée(s) | 1 erreur(s)", txt)
            data = json.loads((racine / "IPAList.json").read_text(encoding="utf-8"))
            self.assertEqual(len(data), 3)
            enc = (racine / "IPAEncrypted.txt").read_text(encoding="utf-8").split()
            self.assertEqual(enc, ["iOS_6.0/a.ipa"])


if __name__ == "__main__":
    unittest.main()
