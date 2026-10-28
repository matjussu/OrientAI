# Mise en prod de la v2r (P1) : témoins du 28/10/2026 au matin

Ordre 2026-10-28-0720, go de Matteo 13691, go de l'étape 8 par Jarvis (06:58Z), procédure
`docs/prod/PROCEDURE-prod-v2r.md`. Tous les témoins sont VERTS : aucun retour arrière.

## Gestes (heures UTC)

| geste | résultat |
|---|---|
| #296 re-ciblée sur `main` (`gh api -X PATCH`), titre et description de prod, `gh pr ready` | base `main`, tête d9207888 inchangée |
| CI sur d9207888 | « pytest deterministe » pass (run 40647056298), MERGEABLE, CLEAN |
| contrôles d'avant, 06:59Z | aucune ligne v2 dans les 200 dernières lignes du journal ; `/health` v2p 1fdc4860dbb1, 0 conversation active |
| variable, 07:00:00Z | `ORIENTIA_BASE_C_PATH=data/embeddings/base_c_20261028_v2r/base_etape_c.sqlite` (`--skip-deploys`) relue, 29 noms ; aucun déploiement ; `/health` toujours v2p |
| fusion de #296, 07:00:07Z | `90624c9f4768e469f7f176c4c3b2a604392ad0d1` (`--match-head-commit` d9207888) |
| déploiement | `78416130` créé à 07:00:10Z, WAITING puis BUILDING (07:02:30) puis DEPLOYING, **SUCCESS à 07:05:19Z** ; `90768cda` REMOVED |
| #297 (L4) re-ciblée sur `main` | base relue `main` (annoncé à Claudette 1 avant) |

## Témoins

| témoin | résultat | trace |
|---|---|---|
| `/health` contre `empreintes_attendues.json` de `main` | VERT, 9 sur 9 : v2r, bcfb243c8b67, 6cc3df7891b4, 53587eaf2615 / d85f7f1d4d0c, 7854a6a1a048 ; cerveau Scaleway, secours Mistral, `anomalie` et `sabotage` null ; `mistral_cle` actif | `temoin_health.txt` |
| filets dans le code déployé | `temoins_filets.py sante` VERT (`silence_s` 15.0) ; commit du déploiement = 90624c9f, qui porte `src/api/garde_rendu.py`, `src/api/flux_scaleway.py` (`SILENCE_S = 15.0`) et l'appel à `garde_rendu.appliquer` | `temoin_health.txt` |
| canary | run 40647872259 (déclenché à la main), success sur 90624c9f | GitHub Actions |
| trois vraies questions | VERT x3 : BTS électrotechnique à Marseille 36,9 s, master de chimie à Montpellier 27,5 s, licence d'informatique à Rennes 6,6 s ; 0,378281 USD sur 0,75 ; `/health` conforme après | `tours.json` |
| lignes de journal, contrôle v2r | VERT x3 : v2r, secours « aucun », 4, 4 et 3 appels tous Scaleway, 1er appel à 7 735, 7 726 et 7 729 jetons (au plus 8 138) | `temoin_lignes.txt`, `lignes_journal_railway.jsonl` |
| lignes de journal, contrôle des filets | VERT x3 : `garde_rendu` présent et null ; premiers octets Scaleway de 0,26 à 0,99 s | `temoin_lignes.txt` |

## Réponses relues en entier

- BTS électrotechnique à Marseille : places (24, 30, 30, 15 ; apprentissage 18, 12, 15), emploi et poursuites identiques
  à la recette et au rejeu court. Défaut de tête lu : « 5 à 7 diplômés sur 10 en emploi 6 mois après », alors que la
  liste donne 3 sur 4 au CFA de la bourse du travail ; même forme qu'au rejeu court (« 2 sur 3 dans le meilleur des
  cas ») : famille de B241 (décision de Jarvis du 28/10), la garde n'y est pour rien.
- Master de chimie à Montpellier : admis par parcours identiques à la recette (30, 24, 21, 8 + 12, 8 + 3, 5, 3),
  capacité dite non publiée.
- Licence d'informatique à Rennes : 160 places, 1 348 candidats, taux d'accès 77 % (94 et 95 % avant), parcours Défi 24
  places et 40 % ; règle de L612-3 dite juste ; garanties toutes vraies.

## Mémoire du service

`railway metrics --memory --since 2026-10-28T07:04:00Z --json`, relevé à 07:09Z (les 3 tours compris) : moyenne 312 Mo,
actuelle 340 Mo, **pic 561 Mo**, limite 24 576 Mo (1,4 %). Attendu par la procédure (section 1) : environ 310 Mo au
repos et 585 Mo au pic.

## Ce qui n'est pas établi

- Le pic de mémoire sous une charge de plusieurs élèves à la fois : non mesuré (une seule conversation à la fois ce
  matin). Que la fenêtre de la mesure inclue ou non le chevauchement avec l'ancien conteneur : non vérifié.
- Trois tours ne mesurent pas la qualité : c'est la recette P1 qui la mesure, chez Mistral et sans les filets ; la
  combinaison servie a 5 tours au rejeu court et ces 3 témoins.
