# Mesure de fin de la mémoire de l'élève : protocole, écrit avant de jouer (lot M6)

Décision 8B de Matteo ; PLAN-MOTEUR v1.1, section 8 (questions, critères, budget) ; CONTRAT-memoire v1.5. **Rien n'est
joué sans le go de Matteo relayé par Jarvis.** Ce fichier dit comment on jouera et comment on lira ; il ne change rien à
la règle de décision de PLAN-MOTEUR 8.2.

## 1. Deux jeux

| Jeu | Quoi | Tours | Coût estimé | Plafond |
|---|---|---|---|---|
| Scénario de Matteo, réel | `SCENARIO-MATTEO.md` (validé par Matteo avant), 4 conversations d'Inès, dates forcées | 11 questions | vers 1,8 USD (16 tours à la médiane de 0,113, PLAN-MOTEUR 8.4 : estimation large) | 3 USD |
| Mesure de fin | 20 questions, chacune en A (sans mémoire) et en B (mémoire écrite à l'avance), G3 sur deux tours en B | 43 | vers 4,9 USD | **7 USD** (PLAN-MOTEUR 8.3) |

Arrêt automatique (règle de Matteo 13779, `versions/v2w.py`, `arret`) : dès qu'un tour joué avec mémoire n'a pas
`trace.memoire` ou `trace.profil_avant`, le banc s'arrête. Arrêt aussi au plafond (`Budget` du lanceur).

## 2. Préparation, sans frais

1. La branche `feat/memoire-eleve` à un commit nommé ; `ORIENTIA_V2_VERSION=v2w` ; `demarrer()` exige `ATTENDU_V2W`.
2. Base servie liée (v2t, `2e86c1b31161`) ; corpus à jour du lot M4 (fiche B404 et calendrier B405 appliqués, index
   recalculé sur go) : sinon la mesure porte sur un corpus qui ne sera pas servi.
3. Date forcée : `ORIENTIA_DATE_FIGEE`, écrite dans la REGLE du banc (mêmes dates pour A et B).
4. Banc de la mesure : `docs/memoire/bancs/mesure_fin.json`, 20 questions tirées des bancs existants (Q8 A), groupes G1 à
   G4 de PLAN-MOTEUR 8.1 ; les mémoires B écrites à la main, fictives, **figées et commitées avant le premier tour** ; en
   G3, le 2e tour (« oui » ; « non, c'est pour lui ») est dans `turns`. La sélection est proposée à Jarvis avant d'être figée.
5. Le scénario réel : `docs/memoire/scenario_reel.py` (à écrire), qui reprend le site simulé du harnais hors ligne
   (`tests/memoire/test_scenario_hors_ligne.py`) avec la version `v2w` du lanceur à la place de la doublure. Le harnais
   hors ligne doit être vert sur le même commit avant le réel.

## 3. Ce que le banc ne joue pas (écrit dans la REGLE)

- Le classement santé de l'avis : l'avis d'un tour non sensible est compté sûr pour le oui écrit (condition 4). Supposé ;
  en prod, un tour classé santé rend le oui écrit du tour suivant impossible (le bouton reste).
- L'envoi au site : `trace.memoire.done` dit ce que le site afficherait ; le scénario réel range lui-même l'envoi (site
  simulé), comme le harnais.
- Le vérificateur : dans son mode de la prod au moment du banc (`ORIENTIA_VERIFICATEUR`), écrit dans la REGLE.

## 4. Lecture des critères (PLAN-MOTEUR 8.2), tout dans la trace, aucun juge payant

| Id | Lu où | Comment |
|---|---|---|
| C1 | `verification_finale`, `garantie_*`, `secours`, `outils[].erreur`, A contre B | même question, même date ; pire en B sur plus d'une question : échec |
| C2 | `outils[]` (arguments de `chercher_formations` et voisins : commune, zone, voie, spécialités) | tirés de la mémoire B, G1 : 8 sur 10 |
| C3 | texte de la réponse, G2 | motifs (« tu m'as dit », « comme tu », « je me souviens », « d'après ton profil »), puis relecture de Jarvis : 0 sur 5 |
| C4 | texte, B | une question à l'élève sur un champ déjà en mémoire, motif puis relecture ; la question d'écart de G3 n'en est pas une : 0 sur 20 |
| C5 | `trace.memoire.propositions`, `.changements`, `.journal`, texte | G3, tour 1 : réponse qui suit la question, écart en une phrase, proposition, `changements` vide ; tour 2 : « oui » donne `confirme: ecrit`, « non, c'est pour lui » rien : 3 sur 3 aux deux tours |
| C7 | `trace.memoire.liste_ajouts` et `ids_rendus_conversation` | 0 identifiant non rendu ; ajouts relus contre Q9 |
| C6 | `cout_facture_usd` des tours | B rapporté à A : au plus + 15 % |

G4 est lu et rapporté sans seuil. Le rapport (`results/memoire/<date>_mesure_fin/RAPPORT.md`) donne chaque critère avec
ses tours, et dit ce qui n'a pas pu être lu.
