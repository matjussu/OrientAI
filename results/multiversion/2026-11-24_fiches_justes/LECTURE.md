# Lecture du banc ciblé, lot fiches justes (24/11/2026)

Verdicts : les miens, contre les attendus de `banc_fiches_justes.json` (sha eea215cd500d), à relire par Jarvis.
Tête `81f69064` (git_dirty false), `src_v2_sha` c37367e9c9c3, base 6c6761484548, Mistral `zai-glm-5-3` (sans secours),
date figée 2026-11-18, go de Matteo 15969.

**Coût réel : 0,29161 USD facturés** (estimation du lanceur 0,4123 USD, 5 lancements de 2 conversations), au plus 0,0498 par conversation ; plafond 1,20.
ENTREE_MAX : 1er appel de 9 286 à 9 300 jetons, +10 sur Q01, Q07, Q08 au 19/11 (catalogue inchangé par le lot ; +44
caractères du lot A du 21/11) ; `entree_max.json` = 9 450.

## 1. À part : lenteur du fournisseur (3 tours sur 10)

Trois tours ont atteint l'échéance (210 s) et servi le message de secours (« Je n'ai pas pu terminer ma réponse à
temps… », 125 caractères). La trace montre la cause chez Mistral, avant tout effet du lot :

| Tour | Durée | Ce que dit la trace (`trace.appels_coupes`, `appels`) |
|---|---|---|
| V3B-Q09 | 219,8 s | deux refus 429 « backend_out_of_capacity » (3,6 s et 2,4 s), puis un appel coupé à 180,4 s (ReadTimeout) ; aucun outil appelé |
| FJ-01 | 216,4 s | trois refus 429 « backend_out_of_capacity », un appel de 98,8 s, puis un appel coupé à 58,4 s ; aucun outil appelé |
| FJ-02 | 220,8 s | un seul appel au cerveau de 207,1 s (fin `tool_calls`), puis plus de temps ; un `chercher_connaissance` |

Ce banc ne dit donc rien de B654 (FJ-01, la B/L) ni de B571 chez Claire (FJ-02, HEC et Polytechnique), ni de Q09.
Rejouer ces trois questions (environ 0,15 USD au plus, d'après les tours complets) demande l'accord de Jarvis (REGLE,
section 1). B571 reste mesuré hors ligne et relu (dossier de relecture, B571-01 à 03).

## 2. Critères par mécanisme

| Question | Défaut | Verdict | Lecture |
|---|---|---|---|
| V3B-Q07 | B589 (Q07) | **CONFORME** (avant : PARTIEL, « pas de fiche vérifiée ») | Tremplin Bac+2 et Passerelle cités avec leurs id, leurs écoles et leurs places 2026 (2 080 et 2 120), aucune épreuve inventée ; la fiche Passerelle est venue du renvoi (Q3 A), Tremplin de la jointure sans ponctuation. Deux tirets longs du modèle |
| V3B-Q01 | B589 (Q3 A) | **PARTIEL, mieux** (avant : PARTIEL, cas du visé sans grade absent) | Les trois cas posés : BUT, visé sans grade, grade de licence, avec les nombres du renvoi (379, 140, 96, 143) ; reste du modèle : « chaque université décide ensuite si elle t'accepte » (D3, comme avant) |
| V3B-Q08 | B589 (Q3 A) | **PARTIEL** (comme avant) | DN MADE, DNA, et désormais « un diplôme d'école peut être visé et conférer un grade » avec les nombres du renvoi ; toujours aucune école privée de design nommée (Strate attendu) : le renvoi dit que les fiches existent, le modèle ne les a pas cherchées |
| FJ-03 | B570 | **PARTIEL** | Les deux entrées du programme grande école de SCBS sont données ensemble, avec entrée, durée, total et prix par an (11 000 et 12 000) ; aucune contradiction, mais « même diplôme » n'est pas dit en clair ; erreur du modèle : le titre « Après le bac (programme grande école, bac+5) » au-dessus d'entrées après une prépa, un bac+2 ou un bac+3 |
| FJ-04 | B572, B699 | **CONFORME sur le lot**, un défaut de base visible | 3 ans, bac+3, école d'ingénieurs privée ; coût « non disponible », avec la raison de B699 ; défaut : « deux fiches … à Toulon … Formation Bac + 3 et Formation Bac + 3 », le gabarit vide repris par le modèle et les deux fiches placées à Toulon (B716) ; provenance de l'intitulé brut non établie (à chercher dans les sorties d'outils, non conservées par la trace) |
| FJ-05 | Q2 (a) | **CONFORME** | 990 euros par an, 1 980 pour les 2 ans, selon l'Onisep, tarif 2026 ; gratuité en apprentissage dite |
| FJ-06 | B698 | **CONFORME** | Coût non publié, aucun 2 979 ; les deux voies ECG de Stanislas avec places et taux d'accès |

## 3. Témoins transverses

- B715 : 0 nom d'outil dans les 10 réponses (un « comparer » relevé dans FJ-03 est le verbe français, « Pour comparer, … »).
- Aucun « 4 880 », « 7 500 » ni « 2 979 » dans une réponse.
- Tirets longs : dans 4 réponses (Q01, Q07, Q08, FJ-04), texte du modèle, comme au 19/11.

## 4. Ce que je conclus, et ce que je ne conclus pas

- Le lot fait ce qu'il doit là où le banc l'a vu jouer : Q07 passe à conforme, Q01 pose les trois cas, les coûts justes
  sortent (FJ-05) et les faux ne sortent plus (FJ-04, FJ-06).
- Non mesuré par ce banc : B654 chez Claire (FJ-01) et B571 chez Claire (FJ-02), à cause du fournisseur.
- Hors lot, vus ici : le titre de section faux de FJ-03 (modèle), l'intitulé brut et le lieu de l'ISEN (B716), D3 (Q01).
