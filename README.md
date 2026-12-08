# iOSlists1.4

> Index technique de la collection d'IPA du projet d'archivage **iPhoneOS Obscura**.

![Statut](https://img.shields.io/badge/statut-WIP-orange)
![Plateforme](https://img.shields.io/badge/plateforme-iOS%20legacy-lightgrey)
![Licence](https://img.shields.io/badge/licence-personnelle-lightgrey)

## Présentation

iPhoneOS Obscura vise à **préserver les anciennes applications iOS** pour éviter leur disparition. La plupart des applications sont retirées de l'App Store, mais pas toutes.

Ce dépôt documente la collection (en cours de constitution) et son organisation.

## Contenu

| Fichier / dossier | Description |
|---|---|
| `IPAList.txt` | Liste complète des IPA et du dossier de chacune |
| `Project Contributors.txt` | Liste des contributeurs |
| `PossiblyBroken/` | IPA potentiellement défectueuses ou incomplètes (non testées) |
| `iOS_<version>/` | IPA classées par version minimale d'iOS requise |

## Notes importantes

- **Tri** : les IPA sont classées par version minimale d'iOS.
- **Doublons** : une même version d'application peut apparaître plusieurs fois, car les fichiers ont des hachages différents.
- **32 bits** : iOS 11 et versions ultérieures ne peuvent ni installer ni exécuter d'applications 32 bits.
- **PossiblyBroken** : aucun test n'a été effectué. Si l'application ne fonctionne pas, il n'y a probablement aucune solution. Ces fichiers sont conservés à des fins de préservation.
- **Déchiffrement** : la plupart des IPA sont déchiffrées, mais toutes n'ont pas été testées. Certaines peuvent rester chiffrées.

## Dépannage : IPA encore chiffrée

Si une IPA demande un identifiant Apple, elle n'est pas correctement déchiffrée. Signalez-la sur le Discord du projet.

Pour une application **iOS 6 ou antérieure**, vous pouvez la déchiffrer sans l'identifiant d'origine, grâce à un bug de déchiffrement d'iOS 6 :

1. Appliquez la [procédure de contournement de l'invite de connexion](https://pastebin.com/raw/x1NMjQVE).
2. Une fois l'invite ignorée, déchiffrez l'application avec **Clutch**. Suivez la section iOS 6 du [guide de dump](https://www.reddit.com/r/LegacyJailbreak/wiki/guides/crackingapps).
3. Supprimez l'application d'origine, puis installez l'IPA générée.

## Méthodologie

Le projet est mené depuis environ un an. Il repose sur des scripts de scraping, une collecte manuelle sur d'anciens forums et hébergeurs de fichiers, et des centaines de contributions d'utilisateurs via Discord.

## Contribuer

Pour obtenir de l'aide sur l'installation ou le dump des IPA, ou pour contribuer, ouvrir une PR.

## Remerciements

Un grand merci à la communauté **r/LegacyJailbreak** pour son aide.

## Licence

Distribué selon les termes du fichier [LICENSE](./LICENSE).
© [Année] [Votre nom]
