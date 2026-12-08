# iOSlists1.4.1

> Index technique de la collection d'IPA du projet **iPhoneOS Obscura**, avec génération automatisée des métadonnées.

---

![Version](https://img.shields.io/badge/version-1.4.1-orange)
![Statut](https://img.shields.io/badge/statut-WIP-orange)

---

![Plateforme](https://img.shields.io/badge/plateforme-iOS%20legacy-green)
![Python](https://img.shields.io/badge/python-3.12-green)
![Git LFS](https://img.shields.io/badge/Git%20LFS-activé-green)
![CI](https://img.shields.io/badge/CI-GitHub%20Actions-green)

---

![Licence](https://img.shields.io/badge/licence-personnelle-lightred)

---

## Sommaire

- [Présentation](#présentation)
- [Nouveautés de la v1.4.1](#nouveautés-de-la-v141)
- [Structure du dépôt](#structure-du-dépôt)
- [Git LFS](#git-lfs)
- [Génération de l'index](#génération-de-lindex)
- [Format des données](#format-des-données)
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

- Suivi des `*.ipa` par **Git LFS** (`.gitattributes`).
- Détection des **pointeurs LFS non résolus** dans `make_ipalist.py` (état `Inconnu`).
- Workflow CI : `actions/checkout` avec `lfs: true` et vérification des objets LFS.
- Commit automatique contrôlé : aucune IPA ajoutée hors LFS.
- Documentation LFS : installation, contribution, quotas, migration de l'historique.

## Structure du dépôt

```text
iOSlists1.4/
├── .github/
│   ├── workflows/ipalist.yml       # Workflow CI (LFS activé)
│   ├── ISSUE_TEMPLATE/             # Modèles d'issues
│   └── PULL_REQUEST_TEMPLATE.md    # Modèle de pull request
├── .gitattributes                  # Règles Git LFS (*.ipa)
├── make_ipalist.py                 # Générateur d'index
├── IPAList.txt                     # Index lisible
├── IPAList.json                    # Index exploitable par script
├── IPAEncrypted.txt                # IPA détectées comme chiffrées
├── CHANGELOG.md                    # Historique des versions
├── CONTRIBUTING.md                 # Guide de contribution
├── Project Contributors.txt        # Contributeurs
├── LICENSE
└── README.md
```

Les IPA sont classées par dossier selon la version minimale d'iOS (par exemple `iOS_6.0/`). Le dossier `PossiblyBroken/` regroupe celles qui sont peut-être défectueuses ou incomplètes.

## Git LFS

GitHub refuse les fichiers de plus de 100 Mo. Tous les fichiers `.ipa` sont donc suivis par **Git LFS**.

Règle dans `.gitattributes` :

```text
*.ipa filter=lfs diff=lfs merge=lfs -text
```

Installation et récupération :

```bash
git lfs install
git clone <url-du-depot>
git lfs pull
```

Ajout d'une IPA :

```bash
git lfs install
git add iOS_6.0/MonApp.ipa
git lfs ls-files        # vérifier que le fichier est suivi par LFS
git commit -m "Ajout MonApp"
git push
```

Migration de l'historique existant (réécrit les commits : prévenez les contributeurs, qui doivent re-cloner) :

```bash
git lfs migrate import --include="*.ipa" --everything
git push --force-with-lease --all
```

> **Quotas** : les comptes gratuits ont un stockage et une bande passante LFS limités, et chaque exécution de la CI télécharge les objets. Si le quota est atteint, n'hébergez ici que l'index et le script, avec un hébergement externe pour les IPA.

## Génération de l'index

Prérequis : Python 3.8 ou supérieur. Le script n'utilise que la bibliothèque standard.

```bash
python make_ipalist.py
```

Placez le script à la racine de l'archive. Il parcourt chaque dossier, analyse les fichiers `.ipa` et produit trois fichiers. Un pointeur LFS non résolu (objet non téléchargé) est signalé `Inconnu` sans interrompre le traitement.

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
| `Inconnu` | Binaire illisible, archive invalide ou pointeur LFS non résolu |

## Intégration continue

Le workflow [`ipalist.yml`](.github/workflows/ipalist.yml) régénère l'index dans trois cas :

- à chaque push qui modifie des `.ipa` ou le script ;
- chaque lundi à 06:00 UTC ;
- à la demande (`workflow_dispatch`).

Il récupère les objets LFS (`lfs: true`), publie les fichiers générés comme artefacts et les commit automatiquement s'ils ont changé, sans jamais ajouter d'IPA hors LFS.

Extrait de configuration :

```yaml
- uses: actions/checkout@v4
  with:
    lfs: true
```

## Notes importantes

- **Doublons** : une même version d'application peut apparaître plusieurs fois, car les fichiers ont des hachages différents.
- **32 bits** : iOS 11 et versions ultérieures ne peuvent ni installer ni exécuter d'applications 32 bits.
- **PossiblyBroken** : aucun test n'a été effectué. Si l'application ne fonctionne pas, il n'y a probablement aucune solution.
- **Déchiffrement** : la plupart des IPA sont déchiffrées, mais toutes n'ont pas été testées.
- **Limites de l'analyse** : le script charge le binaire en mémoire, et une IPA corrompue est signalée comme `Inconnu`.
- **Git LFS** : soumis aux quotas du compte GitHub.

## Dépannage

### IPA encore chiffrée

Si une IPA demande un identifiant Apple ou apparaît dans `IPAEncrypted.txt`, signalez-la sur le Discord du projet.

Pour une application **iOS 6 ou antérieure**, vous pouvez la déchiffrer sans l'identifiant d'origine, grâce à un bug de déchiffrement d'iOS 6 :

1. Appliquez la [procédure de contournement de l'invite de connexion](https://pastebin.com/raw/x1NMjQVE).
2. Déchiffrez l'application avec **Clutch**. Suivez la section iOS 6 du [guide de dump](https://www.reddit.com/r/LegacyJailbreak/wiki/guides/crackingapps).
3. Supprimez l'application d'origine, puis installez l'IPA générée.

### IPA marquée `Inconnu` (pointeur LFS)

Le fichier est un pointeur LFS non résolu. Lancez `git lfs pull`, puis régénérez l'index.

## Contribuer

Le projet repose sur des scripts de scraping, une collecte manuelle sur d'anciens forums et hébergeurs de fichiers, et des centaines de contributions d'utilisateurs. Consultez [CONTRIBUTING.md](./CONTRIBUTING.md), puis rejoignez le [Discord](https://discord.gg/Y4WdVpZn9P) pour obtenir de l'aide.

Un grand merci à la communauté **r/LegacyJailbreak** pour son aide.

## Historique des versions

| Version | Contenu |
|---|---|
| v1.4.1 | Support Git LFS, détection des pointeurs, CI avec `lfs: true` |
| v1.4.0 | Index technique automatisé, CI GitHub Actions |

Détails dans [CHANGELOG.md](./CHANGELOG.md).

## Licence

Le contenu original de ce dépôt est distribué selon les termes du fichier [LICENSE](./LICENSE). Les applications et IPA tierces restent la propriété de leurs titulaires respectifs.

© 2026 TheMadDoG.tmdg 
