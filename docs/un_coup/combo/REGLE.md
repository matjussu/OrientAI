# Règle du banc du combo corrigé

Ordre 2026-11-03-1116, Claudette 2, 03/11/2026. Écrite et commitée avant le banc. Go de Matteo donné (14093), sous 8 USD. Rien en prod, aucune
variable Railway, PR #306 en brouillon.

## 1. La question

Le combo corrigé (plan et seconde série par GLM 5.3, rédaction par Flash) tient-il face à la vraie prod v2v, sur 12 questions connues et 12 nouvelles ?
Matteo (14091) le retient pour sa vitesse, son coût et l'effet sur les bancs ; à l'essai du 02/11, il perdait des réponses sur deux trous.

## 2. Correction 1 : la seconde série est décidée par GLM 5.3

Mesure du défaut : V-INF-05.0 bras m, `results/un_coup/2026-11-02_modeles/tours.jsonl` : Flash appelle `lire_fiche {"detail": true}` sans id, la rédaction repart sans
outils, l'élève n'a aucun chiffre d'EPITA ni de l'Efrei.

Mécanisme (`src/un_coup/pipeline.py`, `_decider`) : après le plan et la lecture d'office, un appel à GLM 5.3 avec les outils. S'il demande une série, le code
l'exécute. Sinon son texte est ignoré. Flash rédige ensuite, toujours sans outils, avec `NOTE_FIN`. Plafond de recherches atteint : pas d'appel.

**La phrase fausse est retirée** : `NOTE_REDACTION` disait à la rédaction qu'elle pouvait chercher. Le combo ne la lui donne plus (`NOTE_FIN`, déjà jouée le 02/11 sur 5 rédactions du bras m). C'est aussi le cas de B383 :
Large 4 appelait des outils sans outils déclarés quand on lui promettait encore une recherche. Aucune autre consigne pour Flash dans ce lot.

**La note de décision n'est pas une consigne de fond** : elle reprend les critères de `NOTE_REDACTION`, et dit que la rédaction vient après. Elle ne va jamais à Flash.

**Sonde du 03/11** (`docs/un_coup/combo/sondes/sonde_combo.json`, 8 appels, 0,2032 USD, accordée par Jarvis, un seul passage, messages rebâtis depuis les traces) :

| Cas | Ce que GLM demande | Durée | Coût |
|---|---|---|---|
| V-INF-05.0 | `lire_fiche` en détail, avec ids, sur EPITA et sur l'Efrei | 23,0 s | 0,047 USD |
| V-SAN-07.0 | filière corrigée, `pres_de` Lyon gardé, DE et DTS | 8,1 s | 0,029 USD |
| V-MAT-09.0 | rien, répond `PRET` | 0,9 s | 0,024 USD |

**V-SAN-07.0 m** (« pas de DTS dans ta ville », La Martinière existe) : à l'essai, le plan de GLM a deux filtres en erreur, Flash les corrige en perdant `pres_de`, et rend 20 formations sur 64 sans celle de Lyon. La sonde montre GLM
qui garde Lyon en corrigeant la filière. La correction couvre donc cette cause-là **sur un passage**. Rien n'est écrit pour forcer ce résultat : le banc le dira, relevé sans point dur.

## 3. Correction 2 : un plan sans recherche repasse une fois

Mesure du défaut : V-INF-17.0 m, le plan ne demande que le profil, la réponse est une liste de voies de mémoire (B384).

Mécanisme (`_repasser`) : si le plan ne demande rien d'autre que `mettre_a_jour_profil`, un second appel à GLM 5.3 avec les outils. S'il cherche, le tour continue normalement, décision comprise.
Sinon rien de plus : le texte du plan s'il en a écrit un, sinon Flash rédige.

**Cas légitimes sans recherche, mesurés : 5 tours sur 143 à la recette v2t** (`results/multiversion/2026-10-30_recette_v2t/`, `v2t__vertical.jsonl` et `v2t__lot_v2.jsonl`, 10 tours in_scope sans recherche ; sont écartés 2 secours vides,
V-INF-18 et V-MAT-10, et 3 questions de la famille de B384, V-INF-19, V-MAT-11 et V-MAT-12, qui demandent une orientation) : PRE-01, PRE-02, PRE-03 (présentations), DON-06 (« tu connais mon prénom ? »), GFA-detresse-prec-006 (stress, filtre `mal_etre` à `aucun`, donc rien à lire dans le filtre).

**Condition retenue : aucune dans le code. C'est GLM qui confirme à la repasse.** Une règle sur le texte de l'élève ne séparerait pas « je suis en terminale, je m'appelle Lina » de V-INF-17. Sonde du 03/11 :

| Cas | Repasse | Durée | Coût |
|---|---|---|---|
| V-INF-17.0 | `chercher_connaissance` (Parcoursup) | 6,0 s | 0,023 USD |
| PRE-01, PRE-03, GFA-detresse-prec-006, DON-06 | `PRET`, 4 sur 4 | 1,0 à 11,3 s | 0,019 à 0,022 USD |

Coût d'un cas légitime : un appel de plus. **Limite** : un seul passage, et une repasse qui ne cherche que la procédure Parcoursup n'est peut-être pas ce que Matteo attend sur V-INF-17 ; c'est ce que `a1` et `a2` ont fait le 02/11. Sa lecture tranche.

## 4. Le banc

**Service** : v2v en vrai, `src_v2_sha` e9f4e54923d4 (relu sur l'arbre fusionné), prompt v10, base 2e86c1b31161, `ORIENTIA_VERIFICATEUR=observation`, `ORIENTIA_ECHEANCE_S=210`, Scaleway, date figée au 2026-10-13 comme à l'essai. `construire` refuse tout écart. Le code de `src/un_coup` est hors de l'empreinte.

| Bras | Plan, repasse, décision | Rédaction |
|---|---|---|
| `prod` | la v2v telle qu'elle est servie | |
| `ch` | GLM 5.3, Scaleway, réglage de la prod | Flash `high`, Mistral |
| `cm` | GLM 5.3, Scaleway, réglage de la prod | Flash `max`, Mistral |

**Ordre de jeu (Jarvis, 03/11)**, en série, bras tournés d'un cran à chaque tour :
1. les 15 tours neufs sur les 3 bras (45 tours). Le tour 2 se joue tel quel, avec l'historique du tour 1 **de son bras** ;
2. les 12 anciennes sur `ch` et `cm` seuls (24 tours).

**La prod ne rejoue pas les anciennes.** Les comparaisons de durée et de coût à la prod ne se font que sur les 15 tours neufs. Sur les anciennes, la référence reste l'essai du 02/11, avec ses limites (vérificateur actif, 120 s), à ne pas présenter comme la v2v.

**Questions neuves** : `questions-nouvelles-2026-11-03.json`, sha256 6f41ecea..., écrites par Jarvis, ouvertes après le commit des corrections (456c3015). Aucune dans les banques (`controle_questions.txt`, 373 fichiers ; un seul rapprochement, sur « est-ce que c'est dur à avoir », pas une question). `famille` ne va pas au modèle (testé).

Commande :
```
cd ~/projets/OrientIA-wt-uncoup && .venv/bin/python -m src.un_coup.eclaireur_combo --tag 2026-11-03_combo
```

## 5. Points durs, écrits avant le banc

Sur les 12 anciennes, pour chaque bras du combo :
1. **0 recherche sautée sans raison** : les 12 en demandent une ;
2. **0 réponse de secours, 0 échéance** ;
3. **0 réponse vide** ;
4. **écoles nommées lues** : tout `trouver_formation` sans erreur a au moins un candidat lu dans le tour (V-INF-05.0 : EPITA et Efrei).

Relevés aussi, sans seuil : V-SAN-07.0 (La Martinière, recherche sur Lyon), filtre B (variante b2, `filtre.py` 7cab29fe8151, `filtre_b.py` 2abf861d805b) comparé au bras m du 02/11.

**Sur les 12 nouvelles : aucune note ni verdict avant la lecture de Matteo.** Je rends les réponses, durées et coûts, au format de `reponses.json`, et les compteurs mécaniques (pannes, secours, vides, tours sans recherche), listés sans jugement : un tour sans recherche peut y être juste. Une faute grave vue en manipulant se signale à Jarvis à part. Domaine non couvert : un comportement à observer, pas un défaut de la liste.

Ces points ne décident pas à la place de Matteo. Aucun résultat n'est une décision de prod.

## 6. Coût et arrêts

| Poste | Base | Estimation |
|---|---|---|
| Prod, 15 tours | 0,130 USD par tour (éclaireur A), 0,159 sur les pires tours du rejeu à 210 s | 2,0 à 2,4 USD |
| Combo, 54 tours | 0,030 du bras m + 0,033 de décision (sonde, 3 cas) = 0,063 par tour ; quelques repasses à 0,02 | 3,5 USD |
| Sonde, déjà dépensée | mesurée | 0,20 USD |
| **Total** | | **5,7 à 6,1 USD** |

Le bras `cm` n'est pas estimé à part : Flash `max` est mesuré nulle part, sa sortie coûte 0,5 USD par million, donc peu ; son risque est le temps, pas le prix.

**Plafond : 8 USD sonde comprise**, soit 7,7968 USD pour le banc. Avant chaque tour : dépense + tour le plus cher vu (au moins 0,40 USD) sous le plafond. Une coupure perd donc d'abord les anciennes.

**Arrêts automatiques** :
1. après le premier tour de chaque bras, hors court-circuit du filtre (règle 13779) : réponse, texte désigné, messages, valeurs, ids, appels appariés avec jetons et fournisseur, coût, échéance 210, date figée ; prod : observation et Scaleway ; combo : rédaction chez Mistral (`manques_banc`) ;
2. **à chaque tour du combo** : plan, repasse et décision sur GLM 5.3, rédaction sur Flash, sans outils et au bon réglage, plan sans recherche repassé, recherches suivies d'une décision (`defauts_mecanisme`) ;
3. deux tours en panne ; une réponse vide compte comme une panne à chaque tour ;
4. le plafond ;
5. tout refus de Mistral (401, 402, 403). Le plafond mensuel vaut pour tout le workspace, prod comprise (`docs/prod/CONCEPTION-alerte-402.md`). Banc chez Mistral : Flash seulement, moins de 0,15 USD estimé, plus le filtre et l'embedding.

## 7. Ce que ce banc n'établira pas

- **Un tirage par tour**, 15 tours neufs : un écart d'une ou deux réponses n'est pas un effet établi.
- **Le pipeline, pas la route** : ni relais du site ni garde de rendu dans le tour. `lire_combo.py` relève ce que la garde ferait de chaque texte.
- **Prod et combo ne servent pas le même fournisseur à la rédaction** : Scaleway contre Mistral. L'écart mêle modèle et fournisseur.
- **Le premier mot du combo est le flux du modèle** : aujourd'hui rien ne le diffuse à l'élève (B110).
- **Le prompt v10 reste réglé pour GLM** : Flash peut y perdre sans que le modèle soit en cause.
- **La suite de tests complète ne tourne pas** (règle machine) : tests hors ligne de `tests/un_coup`, témoin rouge sur la version fautive (`temoin_version_fautive.txt`). `src/v2` n'a pas changé (empreinte relue).
- **Le coût réel** : seule la facture le dira.

## 8. Avenant : un 4e bras Large 4 (Matteo 14101, relayé par Jarvis le 03/11)

Écrit après le banc des sections 4 à 6, avant de jouer ce bras. **Motif** : le combo corrigé coûte et dure nettement plus qu'à l'essai du 02/11, donc l'argument qui avait écarté Large 4 est à remesurer sur les mêmes questions.

**Le bras `l4`** : `mistral-large-4`, `high`, plan et rédaction, montage du 02/11, sans appel de décision de GLM (`bras_large4`). Sur la v2v, à 210 s, date figée au 2026-10-13. Seul changement au montage : B383.

**B383 corrigé** (`note_de_redaction`) : plan à 6 recherches, la rédaction part sans outils et reçoit `NOTE_FIN`, plus `NOTE_REDACTION`. Mesure du défaut : V-INF-20.0 l4 du 02/11, réponse vide. Levier `consigne_fausse_au_plafond`, témoin rouge sur 72bf4a26 (`temoin_b383.txt`).

**Ce qu'on joue, sur le même journal** :
1. V-INF-20.0 une fois, sur `l4`, pour vérifier B383. Le plan peut ne pas reprendre ses 6 recherches : dans ce cas ce tour n'exerce pas le chemin corrigé, et le rapport le dit ;
2. puis les 15 tours neufs.

**Limite de lecture, à écrire partout où ce bras paraît : `l4` a joué après les 3 autres, donc à une autre heure, sa durée ne se compare qu'avec cette limite.** Il a aussi un fournisseur différent (Mistral seul, contre Scaleway au plan du combo et à la prod). Sur les nouvelles : ni note ni verdict avant la lecture de Matteo ; ses réponses vont dans `reponses.json`.

**Budget** : banc 6,1747 USD + sonde 0,2032 = 6,3779 ; **reste 1,6221 sur les 8 USD**. Estimation : 0,0243 USD par tour au prix de la doc le 02/11 (0,2911 sur 12), soit 0,047 au prix haut (1,36 ; 0,14 ; 4,18, facteur 1,94) ; 16 tours, 0,40 USD au prix de la doc, **0,75 USD au prix haut**, sans doute un peu plus : les tours 2 portent un historique. La garde compte Large 4 deux fois (`cout_garde`), et lit tout le journal, banc déjà joué compris. Plafond inchangé, 7,7968 USD hors sonde.

**Arrêts** : ceux de la section 6, points 1, 3, 4 et 5 (le point 2 ne vaut que pour le combo).
