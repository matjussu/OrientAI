# Recette du lot du vérificateur des chiffres : règle (écrite et commitée avant le premier appel)

**Go de Matteo 13766 (29/10, 09h13), relayé par Jarvis** : trois bras le même jour chez Scaleway, en alternance par
conversation, 24 tours par bras, plafond 11 USD facturés, réserve 0,40 USD par conversation, arrêt automatique.

Proposition : `docs/chiffres/PROPOSITION-recette-lot.md`, présentée par Jarvis à Matteo le 29/10 (recommandation :
complète, 24 tours par bras, plafond 11 USD). Rapport du lot :
`docs/chiffres/RAPPORT-lot-verificateur.md`.

## 1. Ce qui est joué

| Bras | Version du lanceur | Racine | Code | Prompt |
|---|---|---|---|---|
| A | `v2r` | `git archive` de `origin/main` (la prod, `src_v2_sha` bcfb243c8b67 relevé le 29/10) | v2r | v8 6cc3df7891b4 |
| B | `v2r9` | ce worktree | code du lot | v9 b403fa4aefd9 |
| C | `v2r9l` | ce worktree | code du lot | v9l ebf0a7091930 (expérimental, validé par Jarvis comme bras C seulement) |

- **Empreintes exigées au démarrage** (`demarrer()` refuse toute autre), relevées le 29/10 avant le premier appel et
  témoins verts (`temoins_demarrage.jsonl`, sous `railway run`, cerveau actif Scaleway sans anomalie, date figée
  2026-10-13, aucun levier) :
  - A : `src_v2_sha` bcfb243c8b67, prompt 6cc3df7891b4 (archive de `origin/main` a0726e11) ;
  - B : `src_v2_sha` 4a28dbe601bf, prompt b403fa4aefd9 ;
  - C : `src_v2_sha` 4a28dbe601bf, prompt ebf0a7091930 ;
  - les trois : base 53587eaf2615 / d85f7f1d4d0c, corpus 7854a6a1a048.
- **Conditions** : cerveau **Scaleway** (`ORIENTIA_CERVEAU=scaleway`, comme la prod), clés de la prod par `railway run`,
  date figée 2026-10-13, base L3 53587eaf2615 (`data/processed/base_etape_c.sqlite` de ce worktree), corpus
  7854a6a1a048, 1 passage.
- **Tours (24)** :
  - vertical : V-INF-02, V-INF-03, V-INF-05, V-INF-10, V-INF-11, V-INF-12, V-INF-14, V-INF-16, V-INF-21, V-MAT-02,
    V-MAT-04, V-SAN-04, V-SAN-12, V-SAN-19, V-SAN-20 ;
  - lot v2 : PIE-02.
  Ce sont les tours de l'éclaireur du 28/10.
- **Ordre** (`jouer.sh`) : en série, conversation par conversation, les trois bras pour chaque conversation, l'ordre
  tournant (A B C, B C A, C A B). Une seule conversation à la fois : Scaleway refuse au-delà de 2 ou 3 simultanées (B113).
- **Budget** : un seul registre `budget.json` pour les trois bras (même tag), au coût facturé. **Plafond 11,00 USD**,
  réserve de 0,40 USD par conversation. Estimation sur tours mesurés : ~8,4 USD (proposition, section 4).
- **Arrêts** : plafond ; C: sous 15 Go ; mémoire disponible sous 1 500 Mo avant chaque conversation (seuil de Jarvis
  pour cette recette, Claudette 1 jouant sa suite fichier par fichier); premier échec d'un lanceur, sans enchaîner la suite ; aucun
  départ sans le signal de Jarvis tant que Claudette 1 construit une base.

## 2. Avant le premier appel (pré-vol, gratuit)

1. Archive du bras A : `git archive origin/main` dans le scratchpad. `results/multiversion/2026-10-29_recette_lot_chiffres`
   y est un lien vers ce dossier (un seul registre).
2. Témoins de démarrage, sous `railway run`, un par bras (`temoins.py`, ligne dans `temoins_demarrage.jsonl`) :
   - cerveau actif `scaleway`, sans anomalie ;
   - empreintes attendues ;
   - date figée 2026-10-13 ;
   - aucun levier.
   Un témoin rouge et rien ne part.
3. Ces empreintes recopiées dans cette règle, commitées et poussées.

## 3. Critère (proposition, section 3 ; fixé ici avant tout appel)

Pour B et pour C, chacun contre A, sur les mêmes tours, le même jour :
1. **0 phrase juste retirée, hors chiffres libres.** Chaque phrase retirée et chaque repère « chiffre à vérifier sur sa
   fiche officielle » sont relus par Claudette 2 (`a_relire.md`).
2. **Aucune perte de contenu due au mécanisme face à A**, relue par Claudette 2 puis par Jarvis. Une échéance de B ou
   de C ne compte comme perte du mécanisme que si A n'en a pas sur le même tour.
3. **Paire 0 fausse** : chaque chiffre rendu par le code relu (formation, notion, portée).
4. **Latence** (`lire_recette.py`, `lecture.json`, `critere_4`) :
   - pas plus d'échéances que A ;
   - durée médiane de la 1re rédaction au plus 1,3 fois celle de A.
5. **Choix** :
   - C est retenue si elle tient 1 à 4 et que sa 1re rédaction médiane est plus courte que celle de B ;
   - sinon B, si elle tient 1 à 4 ;
   - sinon le lot n'entre pas.
   C retenue : Matteo voit le texte de la v9l avant toute prod.

## 3 bis. Trois réponses choisies avant lecture (demande de Jarvis), montrées A, B, C côte à côte

- V-INF-11.0 : le cas Saint-Charles (lieu concurrent, B285, noms écrits) ;
- V-INF-05.1 : le coût sur plusieurs années (citation, fourchette, valeurs calculées) ;
- PIE-02.0 : la fraction de l'élève (B283) et les chiffres nationaux (portée, B287).
Choisies sur leur seul sujet, pas sur leur forme.

## 4. Ce que le rapport dit

Les mesures de `lecture.json` par bras, chaque relecture avec son tour, et le verdict tel qu'écrit à la section 3. Il
ne décide rien de la prod : il est remis à Jarvis pour Matteo.
