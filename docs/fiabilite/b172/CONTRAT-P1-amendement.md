# Amendement de P1 (B172) : un fournisseur muet n'est pas un emballement

Ordre 2026-10-27-1515 (Jarvis), décision de Matteo 13649-13651. Écrit le 27/10/2026. Amende la règle P1 du lot C
(`docs/cerveau/lotC/CONTRAT-lotC.md`, section 1.2, option retenue C1 = c) telle qu'appliquée par la bascule du cerveau
(`src/api/cerveau.py`, ordre 2026-10-20-1015).

## P1, inchangée pour ce qu'elle vise

« Pas de nouvelle tentative après un dépassement de temps » : un appel qui dépasse son délai parce que le modèle
s'emballe (raisonnement très long) serait rejoué à l'identique et s'emballerait de nouveau (mesure du lot C, section
1.1 : 380 à 400 s par tour, sans réponse). Ni nouvel essai chez le même fournisseur, ni bascule chez l'autre.

## Ce qui change

Chez Scaleway, l'appel au cerveau passe en flux (`src/api/flux_scaleway.py`). Un fournisseur qui ne rend **aucun octet
pendant 15 s** (connexion, en-têtes, ou entre deux morceaux) lève `FournisseurMuet`. Ce n'est pas un dépassement de
temps au sens de P1 : rien n'est écrit, il n'y a pas d'emballement à reproduire. L'appel est rejoué chez Mistral, même
demande, avec ce qui reste du délai donné par le pipeline, comme pour une erreur 5xx.

Ne changent pas :
- un flux qui écrit encore quand le délai du pipeline expire : dépassement de temps, P1, pas de bascule, secours de
  l'échéance ;
- quand il reste moins de 15 s de délai, le silence se confond avec l'échéance : P1 ;
- Mistral, appelé sans flux, comme avant (secours, ou cerveau quand `ORIENTIA_CERVEAU=mistral`) ;
- les nouvelles tentatives du pipeline (429, 5xx, réseau) et l'échéance de 120 s par message.

## Fondement mesuré

`docs/fiabilite/b172/MESURE.md` : panne du 27/10 (18 appels coupés à l'échéance, aucun basculé) ; premier jeton en
flux de 1,98 s au plus chez Scaleway (37 appels, 20/10) et 4,28 s à la sonde du 27/10, 12,0 s au plus chez Mistral ;
plus long silence en cours de réflexion 0,68 s sur 95 s.

## Levier et témoin

`ORIENTIA_SABOTAGE_CERVEAU=silence_ignoree` rend la règle d'avant (attente de l'échéance, pas de bascule) ; jamais posé
en prod (`/health` le montre, le canary rougit). Témoin en prod : `/health`, `v2.cerveau.silence_s = 15.0` ; chaque
entrée Scaleway du journal par appel porte `premier_octet_s` et `silence_max_s` (preuve que le flux sert) ; une
bascule pour silence porte `echec = FournisseurMuet` et, côté Mistral, `motif = FournisseurMuet`.
