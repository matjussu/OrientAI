# Mise en prod de la v2w en `off` : témoins (15/11/2026)

Procédure `docs/memoire/PROCEDURE-prod-v2w.md`, sections 4 bis et 5. Ordre 2026-11-14-1900 ; fusion de #330 par Jarvis
(f3048a50e21c76df5c347155b1d2c00f6135ba60, go de Matteo 15481), déploiement Railway sauté (CI GitHub non démarrée,
dcde656d SKIPPED) ; `railway up` sur autorisation écrite de Matteo dans le terminal de Claudette 2 (« J'autorise
Claudette 2 à déployer en prod le moteur au commit f3048a50 (fusion de la #330) avec la commande railway up qu'elle a
préparée »). Le déploiement emporte aussi B415 (#331, fusionné à 12h18Z, sauté par Railway).

## Avant le geste (15h58 Paris, hors des minutes :15 à :35)

- `origin/main` = f3048a50, arbre identique à la tête testée 0efe6d32 (`git diff` vide).
- Aucune ligne `/v2/answer/stream` dans les 5 dernières minutes du journal.
- Contexte de 14 Mo tiré par `git archive` de f3048a50 (chemins `COPY` du `Dockerfile`), relu avant envoi : `src_v2_sha`
  cfd4c9b6fc26, corpus 0638f3ff19b4, consigne v11 b76f2e49189e, `ATTENDU = ATTENDU_V2W`.
- Déploiement actif avant : 41c9666f (13/11), passé REMOVED après le geste. Ancre de retour retenue avec Jarvis :
  `railway up` de 8798745c (main avant #330 : la v2v avec B415).

## Déploiement

**491e578e-caa9-416a-a011-bd0bfd74efc2**, SUCCESS, créé à 14h59:09Z ; image `sha256:a7b55725dd9e...`. Pas de
`commitHash` côté Railway : la trace est l'empreinte de `/health`.

## Témoins de la section 5

| | Témoin | Résultat |
|---|---|---|
| 5.1 | `/health` relu à 15h00:43Z puis après les tours (`health_apres_deploiement.json`) | `ok` true ; bloc `v2` égal au fichier d'empreintes de `main`, 0 écart (v2w, cfd4c9b6fc26, b76f2e49189e, 2e86c1b31161 / 47892be34907, 0638f3ff19b4) ; Scaleway glm-5.3, secours Mistral, sans anomalie ; `memoire` = `{etat: off, effectif: false, anomalie: null, secret: false}` ; `relecture` copie et `billet` exige inchangés ; vérificateur observation, 210 s, route 240 s ; `mistral_cle` ok |
| 5.2 | Canary en local (`scripts/prod/canary_health.py`, empreintes de `origin/main`), Actions ne démarrant pas | VERT avant et après les tours |
| 5.3 | `temoins_prod.py tours` par `railway run` (`tours.json`), plafond dur 0,50 USD, arrêt au premier rouge | 4 tours VERTS, **0,300455 USD** ; chaque appel servi par Scaleway, aucun secours, version v2w |
| 5.4 | `temoins_prod.py lignes` sur le journal du déploiement (`logs.jsonl`, `lignes.txt`) | 4 lignes VERTES (v2w, observation, 210 s, 1er appel de 9 119 à 9 131 jetons sous 9 400) ; 0 `memoire_perdue` ; aucune erreur (les lignes « error » de Railway sont des INFO sur la sortie d'erreur) |
| 5.5 | `/v2/court` usage `memoire`, billet `temoin` (`court_memoire_off.py`, `court_memoire_off.txt`) | 403 `MEMOIRE_COUPEE`, avant tout appel au modèle |
| 5.6 | Chaîne entière dans Chrome | geste de Jarvis, pas joué ici |

Les quatre tours (réponses entières dans `tours.json`) :

- **fonctionnement** (« Comment tu fonctionnes ? »), 5,62 s, 0,043086 USD : la fiche `clairiere-fonctionnement` servie
  (seule source), Claire IA et pas une personne, 33 631 formations, sources InserSup, InserJeunes, Onisep.
- **miage_places**, 7,83 s, 0,074657 USD : « 80 places en M1 MIAGE pour 2026/2027 selon son propre site », et les deux
  fiches MonMaster (48 et 24 places).
- **campus_etranger**, 9,08 s, 0,075624 USD : licence sélective, 15 % de taux d'accès en 2025, campus de Londres (80
  places) et de Madrid.
- **l1_mido**, 26,47 s, 0,107088 USD : L2 Mathématiques-Informatique et Mathématiques-Économie, L3 et masters de
  Dauphine d'après son site.

## Vu en passant, non tranché

- La réponse « fonctionnement » contient un tiret long écrit par le modèle (« une intelligence artificielle — pas une
  personne — »), comme le texte de la fiche le permet ; rien dans le moteur ne le retire.
- La trame `sources` de l1_mido est vide (3 sources pour la même question en v2v le 02/11) : les suites viennent des
  fiches `univ:` du site, la réponse cite « d'après son site » ; non creusé.
- Seuil d'entrée du 1er appel relevé sur la v2w (9 400, mesure de fin) ; celui de la v2v (9 000) aurait rougi à tort.
