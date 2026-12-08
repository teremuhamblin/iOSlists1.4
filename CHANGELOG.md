# Changelog

Format inspiré de [Keep a Changelog](https://keepachangelog.com/fr/1.1.0/).

## [1.4.1] - 2026-12-15
### Ajouté
- Support Git LFS pour `*.ipa` (`.gitattributes`)
- Détection des pointeurs LFS non résolus (état `Inconnu`)
- Tests unitaires (`tests/`) et workflow `tests.yml` (Python 3.8 et 3.12)
- `CONTRIBUTING.md`, modèles d'issues et de pull request, `.gitignore`
- CI : vérification LFS, garde-fou contre les IPA hors LFS
### Modifié
- `make_ipalist.py` : fonctions `generer()` et `main()`, `arm64_32` reconnu, bornes Mach-O vérifiées
- Workflow `ipalist.yml` : concurrence en file d'attente, commit/push avec 3 essais
- `IPAEncrypted.txt` : chemins relatifs complets

## [1.4.0] - 2026-12-08
### Ajouté
- Générateur d'index `make_ipalist.py`
- Sorties `IPAList.txt`, `IPAList.json`, `IPAEncrypted.txt`
- Workflow GitHub Actions (push, cron hebdomadaire, manuel)
