# iOSlists1.4

> Index technique de la collection d'IPA du projet d'archivage **iPhoneOS Obscura**, avec génération automatisée des métadonnées.

![Statut](https://img.shields.io/badge/statut-WIP-orange)

---

![Plateforme](https://img.shields.io/badge/plateforme-iOS%20legacy-green)
![Python](https://img.shields.io/badge/python-3.12-green)

---

![CI](https://img.shields.io/badge/CI-GitHub%20Actions-lightgrey)
![Licence](https://img.shields.io/badge/licence-personnelle-lightgrey)

---

## Sommaire

- [Présentation](#présentation)
- [Structure du dépôt](#structure-du-dépôt)
- [Génération de l'index](#génération-de-lindex)
- [Format des données](#format-des-données)
- [Intégration continue](#intégration-continue)
- [Notes importantes](#notes-importantes)
- [Dépannage : IPA encore chiffrée](#dépannage--ipa-encore-chiffrée)
- [Contribuer](#contribuer)
- [Licence](#licence)

## Présentation

iPhoneOS Obscura vise à **préserver les anciennes applications iOS** pour éviter leur disparition. La plupart de ces applications sont retirées de l'App Store, mais pas toutes.

Ce dépôt fournit l'index de la collection (en cours de constitution) et l'outillage qui le génère. Pour chaque IPA, l'outil extrait :

- les métadonnées de l'`Info.plist` (nom, identifiant, version, iOS minimum) ;
- les architectures réelles du binaire, lues dans l'en-tête **Mach-O** ;
- l'état de chiffrement, via le champ **`cryptid`** ;
- la taille et l'empreinte **SHA-256**, pour repérer les doublons.

## Structure du dépôt

```text
iOSlists1.4/
├── .github/workflows/ipalist.yml   # Workflow CI
├── make_ipalist.py                 # Générateur d'index
├── IPAList.txt                     # Index lisible
├── IPAList.json                    # Index exploitable par script
├── IPAEncrypted.txt                # IPA détectées comme chiffrées
├── Project Contributors.txt        # Contributeurs
├── LICENSE
└── README.md
```

Les IPA sont classées par dossier selon la version minimale d'iOS (par exemple `iOS_6.0/`). Le dossier `PossiblyBroken/` regroupe celles qui sont peut-être défectueuses ou incomplètes.

## Génération de l'index

Prérequis : Python 3.8 ou supérieur. Le script n'utilise que la bibliothèque standard.

```bash
python make_ipalist.py
```

Placez le script à la racine de l'archive. Il parcourt chaque dossier, analyse les fichiers `.ipa` et produit trois fichiers.

| Fichier | Contenu |
|---|---|
| `IPAList.txt` | Index lisible, groupé par dossier |
| `IPAList.json` | Mêmes données, au format JSON |
| `IPAEncrypted.txt` | Chemins des IPA dont le `cryptid` est non nul |

## Format des données

Chaque ligne de `IPAList.txt` suit ce format :

```text
Dossier | Fichier | Nom | Bundle ID | Version (build) | iOS min | Archs | iOS 11+ | Chiffrement | Taille | SHA-256
```

| Colonne | Source | Remarque |
|---|---|---|
| Nom, Bundle ID, Version | `Info.plist` | `CFBundleDisplayName`, `CFBundleIdentifier`, `CFBundleShortVersionString` |
| iOS min | `MinimumOSVersion` | « ? » si la clé est absente (anciennes IPA) |
| Archs | En-tête Mach-O | Lecture de toutes les slices des binaires universels |
| iOS 11+ | Archs | « oui » si au moins une slice est arm64 |
| Chiffrement | `LC_ENCRYPTION_INFO(_64)` | Voir ci-dessous |

### États de chiffrement

| Valeur | Signification |
|---|---|
| `CHIFFRÉE` | Au moins une slice a un `cryptid` non nul |
| `Déchiffrée` | `cryptid` à 0 |
| `Sans chiffrement` | Aucune commande de chiffrement dans le binaire |
| `Inconnu` | Binaire illisible ou archive invalide |

## Intégration continue

Le workflow [`ipalist.yml`](.github/workflows/ipalist.yml) régénère l'index dans trois cas :

- à chaque push qui modifie des `.ipa` ou le script ;
- chaque lundi à 06:00 UTC ;
- à la demande (`workflow_dispatch`).

Il publie les fichiers générés comme artefacts et les commit automatiquement s'ils ont changé.

> **Taille des fichiers** : GitHub refuse les fichiers de plus de 100 Mo. Utilisez Git LFS pour versionner des IPA, ou n'hébergez ici que l'index et le script.

## Notes importantes

- **Doublons** : une même version d'application peut apparaître plusieurs fois, car les fichiers ont des hachages différents.
- **32 bits** : iOS 11 et versions ultérieures ne peuvent ni installer ni exécuter d'applications 32 bits.
- **PossiblyBroken** : aucun test n'a été effectué. Si l'application ne fonctionne pas, il n'y a probablement aucune solution.
- **Déchiffrement** : la plupart des IPA sont déchiffrées, mais toutes n'ont pas été testées.
- **Limites de l'analyse** : le script charge le binaire en mémoire, et une IPA corrompue est signalée comme `Inconnu`.

## Dépannage : IPA encore chiffrée

Si une IPA demande un identifiant Apple ou apparaît dans `IPAEncrypted.txt`, signalez-la sur le Discord du projet.

Pour une application **iOS 6 ou antérieure**, vous pouvez la déchiffrer sans l'identifiant d'origine, grâce à un bug de déchiffrement d'iOS 6 :

1. Appliquez la [procédure de contournement de l'invite de connexion](https://pastebin.com/raw/x1NMjQVE).
2. Déchiffrez l'application avec **Clutch**. Suivez la section iOS 6 du [guide de dump](https://www.reddit.com/r/LegacyJailbreak/wiki/guides/crackingapps).
3. Supprimez l'application d'origine, puis installez l'IPA générée.

## Contribuer

Le projet repose sur des scripts de scraping, une collecte manuelle sur d'anciens forums et hébergeurs de fichiers, et des centaines de contributions d'utilisateurs. Pour obtenir de l'aide ou contribuer, rejoignez le [Discord](https://discord.gg/Y4WdVpZn9P).

Un grand merci à la communauté **r/LegacyJailbreak** pour son aide.

## Licence

Le contenu original de ce dépôt est distribué selon les termes du fichier [LICENSE](./LICENSE). Les applications et IPA tierces restent la propriété de leurs titulaires respectifs.

© [Année] [Votre nom]
