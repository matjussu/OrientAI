# Éclaireur des chiffres désignés : règle de lecture (écrite et commitée AVANT le premier appel)

Ordre 2026-10-28-0840 (Jarvis). Go de Matteo 13732 (28/10, 09h49) : prompt v9 `cf2db0d6adbe` tel quel, 16 questions,
24 tours, plafond 3,90 USD avec arrêt automatique. Conception : `docs/chiffres/CONCEPTION-chiffres-designes.md` ;
code : `docs/chiffres/RAPPORT-implementation-rejeu.md`.

Ce n'est pas un banc de recette : aucun verdict de mise en prod. Il mesure si le modèle suit la v9 et ce que le
mécanisme coûte, pour la recette de la v2s.

## 1. Ce qui est joué

- **Version `v2r9`** (`src/eval/multiversion/versions/v2r9.py`) : la v2r de la recette du 28/10, mais avec le prompt v9
  et le code de la branche. Empreintes exigées au démarrage : `src_v2_sha` 559080b4ded4 (b3e5b3e690ca au premier commit de cette règle, puis B243, marqueur mal fermé, ajouté avant le premier appel), prompt `cf2db0d6adbe`, base L3
  53587eaf2615 (`data/processed/base_etape_c.sqlite` de ce worktree), corpus 7854a6a1a048.
- **Conditions de la recette v2r** : cerveau Mistral (`ORIENTIA_CERVEAU=mistral`), date figée au 2026-10-13
  (`ORIENTIA_DATE_FIGEE`), même lanceur multiversion, 1 passage.
- **Questions** :
  - vertical : V-INF-02, V-INF-03, V-INF-05, V-INF-10, V-INF-11, V-INF-12, V-INF-14, V-INF-16, V-INF-21, V-MAT-02,
    V-MAT-04, V-SAN-04, V-SAN-12, V-SAN-19, V-SAN-20 ;
  - lot v2 : PIE-02 ;
  - soit 24 tours.
- **Référence** : la v2r sur les mêmes tours, `results/multiversion/2026-10-28_recette_v2r/v2r__vertical.jsonl` et
  `v2r__lot_v2.jsonl` (archives, 0 USD), qui ont coûté 2,582634 USD.
- **Budget** : registre `budget.json` du tag, plafond Mistral cumulé **3,90 USD**, réserve de 0,42 USD par conversation
  (celle de la recette v2r). Le lanceur s'arrête avant une conversation que la réserve ne couvre plus.
- **Arrêts** :
  - plafond ;
  - plus de 10 % de tours en erreur technique (P6 du lanceur) ;
  - disque C: sous 15 Go ;
  - mémoire disponible sous 3 Go au départ de chaque banc (règle de Jarvis) ;
  - aucun départ sans le signal de Jarvis tant que Claudette 1 construit une base.
- **Pas de juge payant.** Les relectures sont faites à la main (Claudette 2), sur les fichiers que sort
  `lire_eclaireur.py`.

## 2. Mesures et critères (fixés avant lecture)

Toutes les mesures sont lues dans les traces (`verifications`, `brouillons`, `phrases_retirees`, `chiffres_designes`,
`verification_finale`, `latence_s`) par `lire_eclaireur.py`, sauf celles marquées « relecture ».

1. **Coût réel** : `budget.json`, total et par tour ; comparé aux 2,582634 USD de la v2r sur les mêmes tours.
2. **Oublis de repère et chiffres libres** : au 1er brouillon, chaque chiffre libre (`chiffres_libres`) compte comme un
   oubli de repère. Rendus : nombre par tour, nombre de tours touchés, part des tours réécrits pour cette seule raison.
   Mêmes comptes pour les jetons invalides, avec leur motif (libellé inconnu, ambigu, année, non rendu).
3. **Phrases justes réécrites ou retirées à tort (B259, relecture)** : chaque phrase relevée au 1er brouillon (chiffre
   libre, jeton invalide, lieu concurrent, valeur hors phrase) et chaque phrase retirée de la réponse finale est relue.
   Elle est **juste** si chaque chiffre qu'elle dit est la valeur d'une fiche lue dans la conversation, pour la formation
   et la notion qu'elle nomme, ou un chiffre national ou de procédure rendu tel quel. **À tort** = juste et relevée.
   Rendu : nombre de phrases relevées, dont justes, et dont retirées de la réponse servie.
4. **Réécritures dues à la règle de même proposition (B258)** : tours dont le 1er brouillon a au moins une
   `valeurs_hors_phrase`, et parmi eux ceux où c'est le seul relevé. Pour chacun (relecture) : la paire était-elle
   juste (formation de la phrase d'avant, pronom) ou fausse ?
5. **Notions mal nommées (B257, relecture)** : chaque jeton de valeur (`[[id#Libellé]]`) de la réponse finale. **Mal
   nommé** si les mots du modèle autour du nombre disent une autre notion que celle de l'outil (par exemple « accepte »
   ou « admis » pour le taux d'accès, qui mesure la part des candidats qui ont reçu une proposition ; « emploi » pour un
   taux d'emploi salarié en France, avec ou sans « salarié » reste juste). Rendu : mal nommés sur total.
6. **Pertinence des chiffres (relecture)** : chaque chiffre rendu par le code dans la réponse finale. **Pertinent** s'il
   porte sur une formation et une notion que la question demande, ou dont la réponse a besoin pour conclure ce qu'elle
   conclut. Rendu : part pertinente, et la même lecture sur les chiffres de la v2r pour les mêmes tours.
7. **Latence des questions de coût** : V-INF-05 (2 tours) et V-INF-16 (1 tour), `latency_s`, contre la v2r sur les
   mêmes tours. Et la médiane des 24 tours contre la v2r. Rien n'est conclu sur 3 tours : c'est un repère.
8. **Forme** :
   - part des chiffres rendus en forme dans la phrase (`#`), en jeton de fiche (`|`) et en fourchette ;
   - longueur des réponses (mots), contre la v2r ;
   - fragments retirés ;
   - secours et échéances.
9. **3 réponses rendues pour Matteo, choisies avant lecture** (Jarvis : pas les plus belles), sur leur seul sujet :
   - V-INF-11 tour 0 (le cas Saint-Charles du banc v2p) ;
   - V-SAN-19 tour 1 (le cas Beaune) ;
   - V-INF-05 tour 1 (une question de coût sur plusieurs années).
   Elles sont recopiées telles que servies, à côté de la réponse v2r du même tour.

## 3. Ce que le rapport dit

Le rapport donne les chiffres de chaque mesure, et les défauts relevés avec leur tour. Il ne décide rien : il est remis à
Jarvis pour Matteo, avec les suites proposées. Un défaut du mécanisme se corrige avant la recette de la v2s, sur go.
