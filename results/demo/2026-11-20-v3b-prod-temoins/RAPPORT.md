# Train V3b en prod : témoins (20/11/2026)

Écoles privées (diplômes visés et à grade) et concours communs, couche 1, avec la PR B de Claudette 1 (#343). Phrase de
Matteo du 20/11 (section 8 de `docs/catalogue/v3b/PROCEDURE-prod-v3b.md`), confirmée 15820, 15822, 15825 ; chaque section
jouée sur le go de Jarvis. Procédure jouée dans l'ordre, arrêt après la section 4, rapport, go de la section 5.

## Avant le geste : la suite locale qui tient lieu de CI

- Première suite complète sur 6c2f326d : 19 échecs et une tranche expirée. Tri : 9 tests sans `ORIENTIA_CATALOGUE_DIR`
  (verts une fois posé), 10 tests périmés par les comptes de la couche 1 (recalés à comptes exacts, tests seulement),
  1 faux voisin du moteur (« DCG » rend HEC « comptabilité et gestion financière » dans le bloc des écoles : B591, au
  backlog, assertion explicite dans le test, aucun changement de `src/v2`), une tranche expirée par la durée de
  `test_v2_lotC.py` (32 ms par appel de `lire_fiche` sur la base V3b contre 34,1 ms pour main sur la base servie).
- Deux coupures mémoire : un processus de 10 fichiers tué par le harnais, puis `test_eco_gestion_lot1.py` coupé par la
  garde à 1 Go (802 Mo disponibles, 19:25). Le pic d'environ 3,1 Go venait de l'accumulation dans un processus : joué
  test par test sous 300 Mo (accord de Matteo 15825), 20 sur 20 verts, point bas 3 242 Mo.
- Suite complète par `docs/catalogue/v3b/construction/suite_locale.sh` sur la tête **12794a86**, 19:55 à 21:20 : 334
  unités, une par processus, **6 628 verts, 0 échec**, 69 ignorés, aucune coupure ; point bas mémoire 1 817 Mo, C: 11 160
  Mo. `src_v2_sha` de `git archive` : `d496e341b0b5` (inchangé depuis C6, `git diff 6c2f326d..12794a86 -- src/` vide).

## Mise en prod

| Heure | Geste | Témoin |
|---|---|---|
| 21:21 | section 1 relue | `/health` égal aux empreintes d'`origin/main` 2848e7b7 ; ancre `7ef728e7-4cf5-42ff-b2ae-aac995eafdbe` ; valeur de retour `base_c_20261117_train1` ; aucun tour en cours ; #344 MERGEABLE, ancêtres `origin/main` et #343 (d75467e1) ; dépôt PRIVATE |
| 21:22 | front : #191 prête, fusionnée à 14ff2365 (`--match-head-commit`), fusion `960cdac5` | Vercel `dpl_8yq95SwCSMgzAQ1ecHmX2BTcdov5` READY, lié à 960cdac5 par le statut GitHub ; retour : `dpl_AKH8HXFvPDmFTh4wd9hoTmomEDe4` |
| 21:38 | #344 : corps de prod par `gh api PATCH` (relu en ligne), prête | tête toujours 12794a86 |
| 21:38-21:39 | base sur le volume `/base_c_20261119_v3b/` (deux commandes littérales) ; copie de secours `~/projets/.orientia-bases-ref/v3b_6c6761484548.*` | tailles 441 380 864 et 1 151 453 octets ; fichiers retéléchargés : sha256 `6c6761484548c605…` et `83867be1433f…`, égaux ; aucun autre dossier changé ; aucun déploiement |
| 21:45:46 | `ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261119_v3b/base_etape_c.sqlite --skip-deploys` | variable relue ; aucun déploiement ; `/health` inchangé |
| 21:46:00 | #344 fusionnée à 12794a86 (`--match-head-commit`) | fusion `f343ce3eca636f05df218b427965942398858e0a` ; #343 marquée MERGED ; aucun déploiement parti seul |
| 21:46-21:47 | `railway up --ci` du contexte tiré de f343ce3e | témoin avant envoi `sha_src_v2` = `d496e341b0b5` ; déploiement **`0688b624-f8e4-4565-9e2e-84d7c088baa5` SUCCESS** à 21:47:14 |

## Témoins (section 6)

1. `/health` à 21:47:20 : ok true ; v2w, `src_v2_sha` d496e341b0b5, prompt b76f2e49189e, base 6c6761484548 /
   32ea3ed05ef4, corpus 1c66a8112920 ; cerveau Scaleway, secours Mistral ; mémoire on ; clé Mistral active. **0 écart**
   à `docs/prod/empreintes_attendues.json` de `main`.
2. Canary local (`scripts/prod/canary_health.py`, Actions GitHub bloquées) : **VERT**.
3. Panneau en prod sur clairiere.eu, ordinateur et téléphone, sans tour payant (« Mes possibilités » pré-remplie, fiches
   tirées par la vraie route) : `temoin_panneau_s6.mjs`, **38 assertions sur 38**, captures relues. Fiche neuve de
   l'ESSEC (programme grande école) : « L'école et son diplôme » en 5 lignes, bouton « Voir sur l'Onisep » (téléphone :
   « Onisep ») vers sa page ; BBA (psup:26156) : section présente, bouton Parcoursup gardé ; ASCENCIA en apprentissage
   (psup_app:48138) : « Prix : gratuit pour l'apprenti (selon la fiche) ; hors apprentissage… » ; site de Dauphine :
   aucune section d'école, section d'université présente ; route en 200, 0 erreur de page, 0 erreur console. Avant le
   back (section 2), même instrument (`temoin_front_s2.mjs`) : 24 sur 24, aucune section d'école.
4. Trois tours réels (`docs/catalogue/v3b/lanceurs/temoins_prod_v3b.py tours`, `--entree-max` 9 441), **0,220992 USD**
   (plafond 0,40), verdict VERT, `/health` après conforme :

| Tour | Verdict | Coût | Ce qui vient de la couche 1 |
|---|---|---|---|
| Le bachelor de l'ESSEC, combien par an ? | VERT, 7,8 s | 0,073906 | « 72 253 € pour l'ensemble des 4 ans, d'après le tarif 2026 de l'Onisep », moyenne dite comme telle (environ 18 000 €) |
| Bachelor de Sports Management School : quel diplôme, qui le délivre ? | VERT, 4,3 s | 0,063268 | « visé par l'État, grade de licence, délivré par EDC Paris Business School » ; RNCP39442 ; 29 700 euros pour 3 ans |
| Programme grande école de l'ESSEC après une prépa : du travail ? | VERT, 13,4 s | 0,083818 | 867 diplômés suivis, promotion 2024, 12 mois : 56 % en emploi salarié en France, 6 % en études, 38 % « que la source ne détaille pas » ; BCE, 445 places en 2026 |

5. Lignes de journal (`lignes_temoins.jsonl`, les trois tours seuls) et `temoins_prod_v3b.py lignes` : **3 sur 3
   VERTES** ; cerveau Scaleway à chaque appel, aucun secours ; vérificateur en observation ; entrée du 1er appel 9 280,
   9 283, 9 288 (seuil 9 441). `/health` à 21:51 conforme ; déploiement servi 0688b624.

## Ce qui a été trouvé en route

- **VERSION du lanceur jamais posée** : la procédure la disait « v2w, posée dans le lanceur à C6 » ; elle était restée
  `None`. Le garde-fou du lanceur l'a vu : premier lancement refusé à 21:49, aucun tour joué, 0 USD. Posée à `v2w` avec
  l'accord de Jarvis (21:50), seul changement, commentaire daté.
- **Mots du modèle** relevés en lisant les réponses (aucun ne vient de nos sorties) : un tiret long au 3e tour (B590) ;
  « l'école publie son propre rapport d'insertion, qui distingue notamment les diplômés partis à l'étranger » (3e tour),
  affirmation qu'aucune sortie ne porte. À verser à B590.
- **orientai-platform.fr** pointe en DNS vers 213.186.33.5 (OVH), connexion refusée : ce n'est pas Vercel, sans lien avec
  la fusion ; le front de prod est clairiere.eu. Le script `verify/panneau-prod.verif.mjs` du front l'a encore par défaut
  et cherche un bouton « Ouvrir la fiche » qui porte désormais le nom de la formation.

## Retour arrière (non joué)

Section 7 de la procédure : variable remise à `data/embeddings/base_c_20261117_train1/base_etape_c.sqlite`
(`--skip-deploys`), puis « Redeploy » de l'ancre `7ef728e7-4cf5-42ff-b2ae-aac995eafdbe` au tableau de bord par Matteo ;
ensuite, revert de `f343ce3e` (`git revert -m 1`). Front : `dpl_AKH8HXFvPDmFTh4wd9hoTmomEDe4` par « Promote ».
