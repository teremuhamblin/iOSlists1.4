# iOSlists1.4
* **v1.4.1**

---

[![Tests](https://github.com/teremuhamblin/iOSlists1.4/actions/workflows/tests.yml/badge.svg)](https://github.com/teremuhamblin/iOSlists1.4/actions/workflows/tests.yml)
[![Générer IPAList](https://github.com/teremuhamblin/iOSlists1.4/actions/workflows/ipalist.yml/badge.svg)](https://github.com/teremuhamblin/iOSlists1.4/actions/workflows/ipalist.yml)

---

> Index technique de la collection d'IPA du projet **iPhoneOS Obscura**, avec génération automatisée des métadonnées.

![Version](https://img.shields.io/badge/version-1.4.1-orange)
![Statut](https://img.shields.io/badge/statut-WIP-orange)

---

![Plateforme](https://img.shields.io/badge/plateforme-iOS%20legacy-green)
![Python](https://img.shields.io/badge/python-3.8%2B-green)
![Git LFS](https://img.shields.io/badge/Git%20LFS-activé-green)
![CI](https://img.shields.io/badge/CI-GitHub%20Actions-lightgrey)

---

![Licence](https://img.shields.io/badge/licence-personnelle-lightgreen)

---

## Sommaire

- [Présentation](#présentation)
- [Nouveautés de la v1.4.1](#nouveautés-de-la-v141)
- [Structure du dépôt](#structure-du-dépôt)
- [Git LFS](#git-lfs)
- [Génération de l'index](#génération-de-lindex)
- [Format des données](#format-des-données)
- [Tests](#tests)
- [Intégration continue](#intégration-continue)
- [Notes importantes](#notes-importantes)
- [Dépannage](#dépannage)
- [Contribuer](#contribuer)
- [Historique des versions](#historique-des-versions)
- [Licence](#licence)

## Présentation

iPhoneOS Obscura vise à **préserver les anciennes applications iOS** pour éviter leur disparition. La plupart de ces applications sont retirées de l'App Store, mais pas toutes.

Ce dépôt fournit l'index de la collection (en cours de constitution) et l'outillage qui le génère. Pour chaque IPA, l'outil extrait :

- les métadonnées de l'`Info.plist` (nom, identifiant, version, iOS minimum) ;
- les architectures réelles du binaire, lues dans l'en-tête **Mach-O** ;
- l'état de chiffrement, via le champ **`cryptid`** ;
- la taille et l'empreinte **SHA-256**, pour repérer les doublons.

## Nouveautés de la v1.4.1

- Suivi des `*.ipa` par **Git LFS** et détection des pointeurs non résolus.
- Tests unitaires et workflow `tests.yml` (Python 3.8 et 3.12).
- CI : vérification LFS, garde-fou hors LFS, concurrence en file d'attente, commit/push avec nouvelles tentatives.
- Documentation : `CONTRIBUTING.md`, `CHANGELOG.md`, modèles d'issues et de pull request.

## Structure du dépôt

```text
iOSlists1.4/
├── .github/
│   ├── workflows/
│   │   ├── ipalist.yml             # Génération de l'index
│   │   └── tests.yml               # Tests unitaires
│   ├── ISSUE_TEMPLATE/             # bug.yml, feature.yml, config.yml
│   └── PULL_REQUEST_TEMPLATE.md
├── tests/test_make_ipalist.py      # Tests
├── .gitattributes                  # Règles Git LFS
├── .gitignore
├── make_ipalist.py                 # Générateur d'index
├── IPAList.txt                     # Index lisible
├── IPAList.json                    # Index exploitable par script
├── IPAEncrypted.txt                # IPA détectées comme chiffrées
├── CHANGELOG.md
├── CONTRIBUTING.md
├── Project Contributors.txt
├── LICENSE
└── README.md
```

Les IPA sont classées par dossier selon la version minimale d'iOS (par exemple `iOS_6.0/`). Le dossier `PossiblyBroken/` regroupe celles qui sont peut-être défectueuses ou incomplètes.

## Git LFS

GitHub refuse les fichiers de plus de 100 Mo. Tous les `.ipa` sont donc suivis par **Git LFS** (règle dans `.gitattributes`).

```bash
git lfs install
git clone <url-du-depot>
git lfs pull
```

Ajout d'une IPA :

```bash
git add iOS_6.0/MonApp.ipa
git lfs ls-files        # vérifier le suivi LFS
git commit -m "Ajout MonApp"
git push
```

Migration d'un historique existant (réécrit les commits : les contributeurs doivent re-cloner) :

```bash
git lfs migrate import --include="*.ipa" --everything
git push --force-with-lease --all
```

> **Quotas** : le stockage et la bande passante LFS sont limités selon le compte, et chaque exécution de la CI télécharge les objets. En cas de dépassement, n'hébergez ici que l'index et le script.

## Génération de l'index

Prérequis : Python 3.8 ou supérieur, bibliothèque standard uniquement.

```bash
python make_ipalist.py
```

Placez le script à la racine de l'archive. Il parcourt chaque dossier, analyse les fichiers `.ipa` et produit trois fichiers. Un pointeur LFS non résolu est signalé `Inconnu` sans interrompre le traitement.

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
| Nom, Bundle ID, Version | `Info.plist` | `CFBundleDisplayName` (ou `CFBundleName`), `CFBundleIdentifier`, `CFBundleShortVersionString` |
| iOS min | `MinimumOSVersion` | « ? » si la clé est absente (anciennes IPA) |
| Archs | En-tête Mach-O | Toutes les slices des binaires universels |
| iOS 11+ | Archs | « oui » si au moins une slice est arm64 (`arm64_32` inclus) |
| Chiffrement | `LC_ENCRYPTION_INFO(_64)` | Voir ci-dessous |

### États de chiffrement

| Valeur | Signification |
|---|---|
| `CHIFFRÉE` | Au moins une slice a un `cryptid` non nul |
| `Déchiffrée` | `cryptid` à 0 |
| `Sans chiffrement` | Aucune commande de chiffrement dans le binaire |
| `Inconnu` | Binaire illisible, archive invalide ou pointeur LFS non résolu |

## Tests

```bash
python -m unittest discover -s tests -v
```

Les tests utilisent des IPA synthétiques : Mach-O 32 et 64 bits, binaires universels, `cryptid` à 0 et à 1, ZIP corrompu, pointeur LFS, binaire tronqué.

## Intégration continue

Deux workflows sont fournis.

- [`ipalist.yml`](.github/workflows/ipalist.yml) régénère l'index à chaque push modifiant des `.ipa`, `.gitattributes` ou le script, chaque lundi à 06:00 UTC, et à la demande (`workflow_dispatch`). Il récupère les objets LFS, refuse toute IPA hors LFS, publie les artefacts, puis commit et pousse les index modifiés (3 essais). Les exécutions sont mises en file d'attente, sans annulation.
- [`tests.yml`](.github/workflows/tests.yml) lance les tests sur Python 3.8 et 3.12.

> Si `main` est protégée, autorisez `github-actions[bot]` à contourner la protection pour le commit automatique.

## Notes importantes

- **Doublons** : une même version d'application peut apparaître plusieurs fois, car les fichiers ont des hachages différents.
- **32 bits** : iOS 11 et versions ultérieures ne peuvent ni installer ni exécuter d'applications 32 bits.
- **PossiblyBroken** : aucun test n'a été effectué. Si l'application ne fonctionne pas, il n'y a probablement aucune solution.
- **Déchiffrement** : la plupart des IPA sont déchiffrées, mais toutes n'ont pas été testées.
- **Limites de l'analyse** : le script charge le binaire en mémoire, et une IPA corrompue est signalée `Inconnu`.
- **Git LFS** : soumis aux quotas du compte GitHub.

## Dépannage

### IPA encore chiffrée

Si une IPA demande un identifiant Apple ou apparaît dans `IPAEncrypted.txt`, signalez-la sur le Discord du projet.

Pour une application **iOS 6 ou antérieure**, vous pouvez la déchiffrer sans l'identifiant d'origine, grâce à un bug de déchiffrement d'iOS 6 :

1. Appliquez la [procédure de contournement de l'invite de connexion](https://pastebin.com/raw/x1NMjQVE).
2. Déchiffrez l'application avec **Clutch**. Suivez la section iOS 6 du [guide de dump](https://www.reddit.com/r/LegacyJailbreak/wiki/guides/crackingapps).
3. Supprimez l'application d'origine, puis installez l'IPA générée.

### IPA marquée `Inconnu`

Si le fichier est un pointeur LFS, lancez `git lfs pull` puis régénérez l'index. Sinon, l'archive est corrompue ou son `Info.plist` est introuvable.

## Contribuer

Consultez [CONTRIBUTING.md](./CONTRIBUTING.md), puis rejoignez le [Discord](https://discord.gg/Y4WdVpZn9P) pour obtenir de l'aide. Le projet repose sur des scripts de scraping, une collecte manuelle sur d'anciens forums et hébergeurs de fichiers, et des centaines de contributions d'utilisateurs.

Un grand merci à la communauté **r/LegacyJailbreak** pour son aide.

## Historique des versions

| Version | Date | Contenu |
|---|---|---|
| v1.4.1 | 2026-12-15 | Git LFS, tests, CI renforcée, documentation |
| v1.4.0 | 2026-12-08 | Index technique automatisé, CI GitHub Actions |

Détails dans [CHANGELOG.md](./CHANGELOG.md).

## Licence

Le contenu original de ce dépôt est distribué selon les termes du fichier [LICENSE](./LICENSE). Les applications et IPA tierces restent la propriété de leurs titulaires respectifs.

© 2026 TheMadDoG.tmdg 
