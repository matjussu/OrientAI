# B685 : éclaireur de 3 tours réels en local, 24/11/2026 à 21h18

Go de Jarvis du 24/11 (plafond 0,30 USD), après la suite complète verte sur a4234a20
(`~/projets/_orientai-ref/suite685-b685-2026-11-24/passe2-a4234a20/`). Instrument : `docs/fiabilite/b685/eclaireur.py`,
par la fabrique du service (`ClientCerveau` et `TransportFluxMistral`), sous `/tmp/clairiere-lourd.lock`. Variables :
`ORIENTIA_CERVEAU=mistral`, `ORIENTIA_CERVEAU_SECOURS=scaleway`, conditions du banc fiches justes du 24/11, base servie
6c6761484548. Trace : `tours.jsonl` (ce dossier).

## Résultat

| tour | durée | coût facturé | appels au cerveau | bascule |
|---|---|---|---|---|
| FJ-02 (HEC et Polytechnique) | 18,4 s | 0,0203 USD | 3, Mistral, 6,9 + 1,4 + 7,0 s | aucune |
| FJ-05 (BTS de Dax) | 6,1 s | 0,0138 USD | 3, Mistral, 0,9 + 1,3 + 2,5 s | aucune |
| FJ-03 (écoles de Troyes) | 13,3 s | 0,0317 USD | 3, Mistral, 2,2 + 1,4 + 7,8 s | aucune |

Total : **0,0658 USD** sur 0,30.

## Témoins

- **Le chemin en flux sert** : chaque appel à Mistral porte `premier_octet_s` (0,35 à 0,92 s) et `silence_max_s`, que
  seul `TransportFluxMistral` écrit.
- **Le rassemblement rend une réponse juste au pipeline** : trois réponses complètes, lues en entier, avec appels
  d'outils (raison de fin `tool_calls` puis `stop`) ; jetons d'entrée, de cache (9 152 à 12 672), de sortie et de
  raisonnement relevés depuis l'usage du flux, sans `stream_options`.
- **Aucune bascule à tort** sur un Mistral normal ce soir-là. La fenêtre de débit n'a rien jugé : tous les appels ont
  duré moins de 20 s (`fenetre_min_car` et `fenetre_reelle_min_car` à null).
- Premier chiffre pour B706 : sur ces 9 appels, le plus long écart entre deux paquets, premier octet compris, est de
  0,92 s.

## Ce qu'il n'établit pas

- La bascule réelle : Mistral était rapide ; elle reste prouvée par les tests (`tests/api/test_flux_mistral.py`).
- Le comportement sur un appel long (plus de 20 s actives) chez Mistral en prod.
- Deux faux départs avant ce tour, sans appel ni coût : verrou repris par le banc de Claudette 1 (refus de `flock -n`),
  puis import manquant dans le script (`src` hors du chemin, corrigé).
