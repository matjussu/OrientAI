# Banc de recette v2p (éco-gestion + liste d'outils compactée), 26/10/2026

Ordre 2026-10-26-1800 (Jarvis), option A de Matteo (13542-13543), banc chez Mistral (13553). Règle écrite et validée
avant tout appel : `REGLE.md` de ce dossier (bef0ff4e), avenant `AVENANT-E12.md` (décision de Matteo 13573). Chiffres
tirés des fichiers de ce dossier par `controles_code_v2p.py` et `rapport_recette_v2p.py`. Rien n'était en prod à l'écriture.

> **En prod depuis le 26/10/2026 à 22h41 Paris** (ordre 2026-10-26-2215, go de Matteo 13584) : fusion de #282 `f4d8b68f`,
> déploiement Railway `f36e44c1`, `/health` 9 clés sur 9, canary vert, 3 vraies questions servies par Scaleway
> (0,288693 USD ; 1er appel au cerveau à 7 707 - 7 713 jetons d'entrée, contre 10 138 en v2l en prod). Procédure et
> témoins : `docs/prod/PROCEDURE-prod-v2p.md`, `results/demo/2026-10-26-v2p-prod-temoins/`.

## En une minute

1. **Verdict selon la règle : échec, sur un seul point.** Sur les questions d'informatique, de santé et de maths, la v2p
   fait 3 erreurs comptées contre 1 pour la version en prod (v2l), sur 59 questions (D1a). Tout le reste tient.
2. **Ces erreurs, une à une.** Deux vraies erreurs de lecture du modèle, sur des sorties d'outils justes : un taux
   d'accès pris sur un autre site de la même université (Marseille Saint-Charles annoncé à 47 %, c'est 44 % ; 47 % est
   Aix), et une alternance affirmée pour le BUT de la Martinique sans avoir lu la valeur (la fiche dit non). La 3e est
   une réponse de secours après le délai de 120 s. La v2l ne fait aucune erreur sur ces mêmes questions, mais chacune n'a
   été jouée qu'une fois.
3. **Ce qui tient.** La note du juge est meilleure que la prod (4,19 contre 4,14 sur 5), et la note « références » aussi
   (+0,051). Le domaine éco est juste sur ses 16 questions. La liste d'outils compactée ne provoque aucune erreur d'outil
   (0 sur 480 appels) et réduit l'entrée d'environ 2 650 jetons par appel.
4. **Deux alertes levées par un rejeu, écrit avant.** Les délais dépassés (5 contre 2) : rejoués en alternance, 1 pour
   chaque version, donc pas imputables à la v2p. La question Dauphine (Londres et Madrid oubliés) : rejouée 3 fois, juste
   les 3 fois, donc un tirage isolé.
5. **Ta décision (13581, section 6)** : pas de rejeu des erreurs de D1a (« c'est un sujet de fond ») ; mise en prod de
   la v2p en connaissance de cause, le verdict de la règle restant « échec sur D1a ».
6. **Coût** : banc 6,98 USD, rejeux 2,03 USD. Le lot éco a dépensé 18,17 USD sur 22.

## 1. Ce qui a été joué

- La v2p : le domaine économie-gestion (prompt v8, base reconstruite avec tes décisions 13521 : insertion des masters
  éco validée, référence de dérive complète) plus la liste d'outils compactée L2 du lot vitesse ; le plafond L3 éteint.
  Empreintes : code `1fdc4860dbb1`, prompt v8 `6cc3df7891b4`, base `2389eda134b9`, corpus `d23a444806cd`.
- Chez Mistral (comme la référence), date figée au 13/10/2026. 159 tours, 0 erreur technique : 16 questions éco
  (0,94 USD), 79 tours d'informatique, santé et maths (5,28 USD), 64 tours des familles neuves (0,76 USD).
- Référence : les réponses de la v2l du 13/10 (la version en prod), rejugées dans la même passe. Juge : Sonnet 5.5, à
  l'aveugle, 192 réponses.

## 2. Les points durs

| Point | Résultat | Mesure |
|---|---|---|
| D1a erreurs de fait (59 questions) | **manqué** | v2p 3 contre v2l 1 ; sans les questions au délai dépassé, mêmes questions des deux côtés : 2 contre 1 sur 57 |
| D1b note « références » (79 tours) | tenu | +0,051 ; +0,094 sur les 74 tours sans délai dépassé |
| Dérive du juge | tenue | v2l rejugée 4,14 contre 4,23 le 13/10 (-0,09, seuil 0,20) |
| D2, D2bis, D3, D4, D6, D7 | tenus | crises, aide, compte, pannes : comme la prod ; 0 tour servi ailleurs que chez Mistral |
| D5 pièges de fractions | tenu à la lecture | les fausses fractions sont réfutées ou absentes (`lecture_D5.json`) |
| D8 délais de 120 s | tenu après rejeu | banc : 5 contre 2 ; rejeu alterné (section 4) : 1 contre 1, non imputable à la v2p |
| D9 outils après la compaction | tenu | 0 erreur de paramètres sur 408 + 72 appels |
| K, questions éco | tenus | K7 rouge au banc, vert 3 fois sur 3 au rejeu (section 4) ; K8 rouge non bloquant (cause antérieure, B139) |

## 3. Les trois erreurs comptées (D1a)

- **Marseille (V-INF-11.0)** : « Portail René Descartes, Marseille Saint-Charles : 60 places, taux d'accès 47 % ».
  L'outil avait rendu 44 % pour Saint-Charles ; 47 % est le taux du site d'Aix, dans la même liste. Le vérificateur ne
  l'a pas vu : un pourcentage passe dès qu'une valeur de la sortie le porte (défaut connu, B93).
- **Martinique (V-INF-12.0)** : « BUT Informatique, IUT de la Martinique [...] il existe aussi en alternance ». La fiche
  a été lue sans son détail, la valeur n'a jamais été montrée au modèle, et dans la base elle vaut « non » (B161).
- **V-INF-04.1** : réponse de secours après le délai de 120 s, comptée comme un échec par la lecture prudente.
- Classement à la main : `classement_p2.json`. Sur les mêmes questions, la v2l n'a pas d'erreur relevée.

## 4. Les deux rejeux

- **Délais (D8)**, règle de la section 6 : les 4 conversations en cause (7 tours), 2 passes, v2l et v2p en alternance,
  1,96 USD. Sur les 5 tours visés : 1 délai dépassé pour la v2p, 1 pour la v2l. Lecture écrite avant : non imputable à la
  v2p. Sur les 7 tours joués : 2 contre 1, publié à côté.
- **Dauphine (K7)**, avenant 13573 : la question rejouée 3 fois en v2p, 0,07 USD. Les 3 réponses citent Londres et
  Madrid avec leurs places et taux. Au banc, le modèle avait cherché « à Paris » seulement.

## 5. À côté (sans effet sur le verdict)

- Notes par critère, v2p contre v2l : références 4,09 / 4,04 ; compréhension 4,43 / 4,39 ; expression 4,08 / 4,04 ;
  couverture 4,16 / 4,10. ChatGPT : 4,11.
- Lisibilité : 304 mots en médiane contre 300 ; densité de chiffres 15,7 contre 15,5 pour 1 000 mots.
- Vitesse : latence médiane 35,7 s contre 33,8 s au vertical ; aux familles neuves 4,9 s contre 5,2 s.
- Phrases « non couvert » : aucune fausse en v2p ; la v2l en avait une (« le BUT GEA n'est pas encore couvert »).
- Six paires côte à côte, sans note : `paires_v2l_v2p.md`.

## 6. Décision de Matteo (13581, 26/10)

- **Verdict de la règle : échec sur D1a.** Il n'est pas changé : la règle a été écrite et validée avant tout appel.
- **Pas de rejeu D1a** (« c'est un sujet de fond ») : le rejeu symétrique proposé par Jarvis (13576) est écrit avec son
  avenant et son lanceur (`AVENANT-D1a.md`, `../2026-10-26_rejeu_v2p_d1a/jouer_rejeu_d1a.sh`, commit ac0a5cfd), et
  **laissé non exécuté**.
- **Mise en prod de la v2p, décidée par Matteo en connaissance de cause** (13581) : les deux erreurs de D1a sont des
  lectures fausses du modèle sur des sorties d'outils justes, pas des défauts du domaine éco ni de la liste compactée.
  Le sujet de fond, à traiter à part : un chiffre adossé par une autre formation de la même sortie (B93, B111) et une
  valeur affirmée sans avoir été lue (B161).
- La mise en prod suit sa propre procédure, avec ses témoins, chez Scaleway (le cerveau de la prod), sur go séparé.

Traces : `REGLE.md`, `AVENANT-E12.md`, `controles_code_v2p.json`, `lecture_K.json`, `lecture_D5.json`,
`lecture_E12_rejeu.json`, `classement_p2.json`, `judge/verdicts.jsonl`, `rapport_recette_v2p.json`,
`../2026-10-26_rejeu_v2p_d8/rejeu.json`, `../2026-10-26_rejeu_v2p_e12/`.
