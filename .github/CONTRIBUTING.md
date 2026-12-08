# Contribuer à iOSlists1.4

Merci de votre aide pour préserver d'anciennes applications iOS.

## Avant de commencer

- Installez Git LFS : `git lfs install`.
- Python 3.8 ou supérieur, sans dépendance externe.
- Rejoignez le [Discord](https://discord.gg/Y4WdVpZn9P) pour les questions.

## Ajouter une IPA

1. Placez le fichier dans le dossier correspondant à son iOS minimum (`iOS_6.0/`).
   Si elle est peut-être défectueuse, utilisez `PossiblyBroken/`.
2. Nommez-la `NomApp_Version.ipa`, sans caractères spéciaux.
3. Vérifiez le suivi LFS : `git lfs ls-files`.
4. Régénérez l'index : `python make_ipalist.py`.
5. Ouvrez une pull request avec l'IPA et l'index mis à jour.

## Règles

- Aucune IPA hors LFS, aucun fichier de plus de 100 Mo en dehors de LFS.
- N'ajoutez que des applications dont la conservation est légitime. Les IPA tierces
  restent la propriété de leurs titulaires.
- Une IPA encore chiffrée (`IPAEncrypted.txt`) se signale sur le Discord.
- Ne modifiez pas à la main `IPAList.txt`, `IPAList.json` ni `IPAEncrypted.txt`.

## Modifier le script

- Bibliothèque standard uniquement, compatible Python 3.8.
- Ajoutez un test dans `tests/` pour chaque comportement nouveau.
- Lancez `python -m unittest discover -s tests -v` avant la pull request.

## Quotas LFS

Chaque clone et chaque exécution de la CI consomme de la bande passante LFS.
Ne poussez pas d'IPA en double (comparez le SHA-256 dans `IPAList.txt`).
