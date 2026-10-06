# Passe de référence du 06/10 : ce qu'elle mesure vraiment

`reponses_reference_v2h.json` : 12 tours (Q1 à Q10), 0,3699 USD facturés (0,8096 au tarif plein), plafond 0,60 (go de
Jarvis, Matteo 11645).

**Écart au contrat (8.5), de ma main** : le contrat prévoyait le code de **prod** v2h `1bcaad534375`. La passe a tourné
sur le code de la branche avec `ORIENTIA_V2_VERSION=v2h` (empreinte archivée : `src_v2_sha 173df26e2011`). Ce chemin
reproduit le comportement du lot v0.5 (`ff76f5bf`, jugé NON PRÊT au banc final) : les ajouts v0.6 n'y sont pas actifs
(contrôles, rendu et outil v0.6 ne s'activent qu'en v2i). Ce n'est donc pas une mesure de la prod.

Ce qu'elle donne quand même : la référence v0.5 sur le même joueur que la v2i, prompt v4. Bilan brut : 6 tours réécrits
sur 12, 1 phrase retirée. Lecture des réponses : à faire avec le banc v0.6 (notation 8.4).

Pour une vraie référence de prod : rejouer le joueur sur un export du code de prod (`git archive` du commit servi, hors
de l'arbre de travail, règle 13 i), environ 0,40 USD facturés, sur nouveau go.
