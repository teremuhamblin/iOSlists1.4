## Description

## Type de changement
- [ ] Ajout d'IPA
- [ ] Modification du script
- [ ] Documentation / CI

## Liste de contrôle
- [ ] Les IPA sont suivies par Git LFS (`git lfs ls-files`)
- [ ] Aucun fichier de plus de 100 Mo hors LFS
- [ ] `python make_ipalist.py` exécuté, index à jour
- [ ] Tests passés (`python -m unittest discover -s tests -v`)
- [ ] Pas de doublon (SHA-256 vérifié)
- [ ] README / CHANGELOG mis à jour si nécessaire
