# Témoin local de B810, phrases d'attente (02/12/2026)

Ordre 2026-12-02-1030, témoin accordé par Jarvis (3 tours, plafond 0,30 USD). Serveur local
`scripts/run_api.sh --comme-prod 8811` lancé depuis le worktree `moteur-phrases-attente`, commit a16d0252 puis c8e6067c
(empreinte seule). `/health` local relu avant les tours : v2x, `src_v2_sha` c2fb8b404e4c, consigne 4e8134864012, base
06178b961537 (celles de la prod sauf `src_v2_sha`) ; réglages de la prod chargés : secours Scaleway, vérificateur en
observation, tour de 210 s. Cerveau Mistral, aucun secours joué. Arrêté par son PID après les tours.

| Tour | Question | Outils (journal) | Étapes montrées | Coût catalogue | Facturé | Durée |
|---|---|---|---|---|---|---|
| t1 | BUT informatique près de Lyon, puis lire les deux premiers | 4 | 4 + 3 rédactions | 0,0888 | 0,0480 | 53,1 s |
| t2 | Masters après une licence MIASHS | 2 | 1 + 2 rédactions | 0,0493 | 0,0133 | 23,5 s |
| t3 | École d'ostéopathie à Lyon | 7 | 7 + 4 rédactions | 0,1304 | 0,0753 | 131,7 s |
| **Total** | | | | **0,2685** | **0,1366** | |

Ce que les trames montrent (`t*.json`, seconde de chaque trame depuis l'envoi ; `journal-tours.jsonl`, ligne de
journal de chaque tour) :

- **Outil rappelé après la rédaction (t1)** : « Je mets tout ça au clair pour toi » est suivie d'un outil trois fois
  sur trois. `n` est continu (1 à 11), rédaction comprise. Le second `chercher_formations` dit « Je regarde d'autres
  possibilités », et la seconde lecture « J'en regarde une autre ».
- **Erreur d'outil (t2)** : le journal compte 2 outils et une seule étape d'outil est montrée. La première trame, à
  5,0 s, est une rédaction sans étape avant elle. L'appel masqué est une erreur, établi par élimination : la lecture
  d'office n'a lieu qu'après un brouillon (`src/v2/pipeline.py`, `_lire_d_office`), et un profil masqué suppose un
  premier profil affiché, absent ici. La trace complète du tour n'est pas journalisée : l'erreur n'a pas été lue
  directement.
- **Recherche vide (t3)** : deux `chercher_formations` à zéro disent « Rien de ce côté-là, je regarde autrement »,
  puis les autres outils suivent. Le profil s'affiche avec une fin vide.
- Aucun texte écrit par le modèle, aucun mot interdit, aucune phrase hors de la table (relu à la main sur les 33
  trames d'étape).

Ce que le témoin ne mesure pas : l'affichage à l'écran (le site 87107fd ne remplace pas encore la ligne de rédaction,
point 4 de `docs/forme/phrases-attente/CONTRAT-trames.md`) ; et pourquoi t1 et t3 ne disent pas « près de Lyon »
(arguments du modèle non journalisés ; la recherche de la commune dans la base est couverte par le rejeu).
