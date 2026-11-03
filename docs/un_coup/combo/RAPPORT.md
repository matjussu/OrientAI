# Combo corrigé face à la prod v2v

Claudette 2, 03/11/2026. Ordre 2026-11-03-1116 et avenant 14101. Rien en prod, PR #306 en brouillon. Règle écrite avant : `REGLE.md`.

**Dépense : 6,81 USD au prix de la doc, 7,22 USD au prix haut de Large 4, sur 8 USD** : 85 tours 6,5913 (6,9852 au prix haut), sonde 0,2032, appel B383 0,0179. Estimations par jetons, pas la facture. 0 panne, aucun arrêt automatique.

## En bref

- **Les deux trous mesurés sont bouchés sur les 12 anciennes, sauf le fond de V-INF-17.** Les 4 points durs passent sur `ch` et `cm`. V-INF-05 lit EPITA et l'Efrei, plus de « je n'ai pas lu ».
- **Mais le combo n'est plus le montage de 17 s et 0,03 USD.** L'appel de décision explique tout l'écart : sur les 15 tours neufs, `ch` fait 45,4 s et 0,078 USD, contre 63,0 s et 0,127 USD pour la prod. `cm` est plus lent que la prod.
- **Sur les nouvelles, aucun verdict** : c'est la lecture de Matteo. Ci-dessous, des compteurs.

## 1. Chiffres sur les 15 tours neufs

`prod`, `ch`, `cm` en alternance, à la même heure. **`l4` a joué après, à une autre heure : sa durée ne se compare qu'avec cette limite.**

| | prod v2v | ch (Flash high) | cm (Flash max) | l4 (Large 4 high) |
|---|---|---|---|---|
| Durée médiane | 63,0 s | 45,4 s | 76,9 s | 49,8 s |
| 1 tour sur 10 au-delà de | 110,7 s | 139,1 s | 115,5 s | 73,8 s |
| Durée max | 212,3 s | 214,0 s | 131,8 s | 129,3 s |
| Premier mot médian, flux du modèle (prod : fin du tour) | 63,0 s | 41,1 s | 71,7 s | 45,0 s |
| Coût moyen d'un tour | 0,127 USD | 0,078 USD | 0,080 USD | 0,025 USD ; 0,050 au prix haut |
| Réponses de secours, à l'échéance | 1 (N-03.0) | 1 (N-09.0) | 0 | 0 |
| Réponses vides ; pannes | 0 ; 0 | 0 ; 0 | 0 ; 0 | 0 ; 0 |
| Tours sans recherche | 0 | 0 | 0 | 0 |
| Appels finis sur `length` | 1 (N-03.0) | 0 | 1 (N-11.1) | 0 |

Réponses, durées et coûts pour la page à l'aveugle : `results/un_coup/2026-11-03_combo/reponses.json` (15 tours, 4 bras, champs `conversation` et `tour` en plus du format du 02/11). Le détail par tour et par appel : `lire.txt`.

## 2. Les 12 anciennes, combo seul

La prod ne les a pas rejouées. Référence : l'essai du 02/11, vérificateur actif, 120 s, ce n'est pas la v2v.

| Point dur, écrit avant le banc | ch | cm |
|---|---|---|
| 0 recherche sautée | oui | oui |
| 0 secours, 0 échéance | oui | oui |
| 0 réponse vide | oui | oui |
| Écoles nommées lues | oui, V-INF-05 : 15 fiches | oui, V-INF-05 : 10 fiches |

| Trou du 02/11 | ch | cm |
|---|---|---|
| V-INF-05.0, aucun chiffre EPITA ni Efrei | bouché | bouché |
| V-SAN-07.0, « pas de DTS dans ta ville » (observé, non forcé) | bouché, La Martinière citée | **non** : filtre refusé pour une majuscule, série consommée, « je n'ai pas les chiffres des DTS près de Lyon ». Pas faux, mais incomplet (B389) |
| V-INF-17.0, réponse de mémoire | **à la lettre seulement** | **à la lettre seulement** |

**V-INF-17 : mon point dur est trop faible.** Les deux bras cherchent, mais seulement la procédure Parcoursup, et la liste des voies reste de mémoire, sans formation ni chiffre. `a1` et `a2` faisaient pareil le 02/11. La repasse n'y change rien : ces plans ne sont pas vides.

**Filtre B** (b2, 12 anciennes) : `ch` 3 phrases retirées, 19 % de chiffres sans formation ; `cm` 0, 25 % ; bras m du 02/11, 0, 16 %. Les chiffres vus montent (123, 110, contre 88) : plus de fiches lues.

**Faute à part, signalée** : V-SAN-03.0 `ch`, première phrase, « environ 7 candidats sur 2 ». Taux réel de 72 %. Déjà vue en Flash le 02/11 (B390). Le filtre la relève, rien ne l'arrête dans le chemin servi.

**Ce qui n'a pas été exercé** : **la repasse a tourné 0 fois sur 54 tours du combo.** GLM a cherché dès le plan à chaque fois, y compris sur V-INF-17, où il n'avait demandé que le profil le 02/11. Elle n'est mesurée qu'à la sonde (un passage par cas) et aux tests.

## 3. Pourquoi le combo est lent

**Mêmes 12 questions, sans décision le 02/11, avec le 03/11, somme des durées** (`lenteur.txt`) :

| | m, 02/11 | ch, 03/11 | Écart |
|---|---|---|---|
| Total | 271 s | 462 s | **+191 s** |
| Décision | 0 | 197 s | **+197 s** |
| Plan | 104 s | 139 s | +35 s |
| Rédaction | 150 s | 102 s | -48 s |
| Reste (filtre, outils) | | | +6 s |

- **L'appel de décision : l'essentiel.** 43 % du temps de `ch` sur les anciennes, 48 % sur les neuves, 27 et 41 % pour `cm`. Médiane 11 à 19 s, jusqu'à 111 s. Il consomme jusqu'à 16 384 jetons de réflexion, alors qu'il ne rédige pas. Il coûte 0,0465 USD par appel, soit 59 % du coût du combo (2,51 USD sur 4,27) ; ma sonde disait 0,033, sur 3 cas, et mon estimation par tour était trop basse (0,063, mesuré 0,079). 19 de ces 54 décisions ne demandent rien, et 4 écrivent du texte que personne ne lira (B391).
- **Les questions plus difficiles : une part modeste.** Même bras, même jour : `ch` 37,6 s sur les anciennes, 45,4 s sur les neuves ; `cm` 58,3 et 76,8 s. Autant de séries demandées dans les deux jeux en `ch` (9 sur 12, 11 sur 15).
- **La réflexion de GLM au plan : surtout de la queue, et du tirage.** Plan médian 5,7 s le 02/11, 8,2 à 11,0 s le 03/11 sur les mêmes questions, à débit égal (183 et 177 jetons par seconde sur `m` et `ch`). N-11.0 `cm` : 57,0 s, 10 657 jetons de sortie. Mais la même question varie autant d'un bras à l'autre : V-INF-05, 4,0 s en `ch`, 36,1 s en `cm` ; V-INF-17, 27,1 s et 8,7 s. Sans lien établi avec la question : ce sont deux tirages du même plan. La somme des plans ne pèse que +35 s.
- **Flash `max`** ajoute le reste de l'écart de `cm` : rédaction médiane 33,0 s contre 7,2 s en `high`, sur les anciennes.
- **À ne pas sur-lire** : 20 % du temps de `ch` sur les neuves tombe hors des appels aboutis : c'est surtout l'appel coupé de N-09.0 (156 s), qui ne compte pas comme un appel fini.

**Un levier possible, non mesuré** : la décision à un réglage plus bas, ou seulement quand un résultat le demande. Le premier a déjà fait sauter des recherches au plan (sonde du 26/10) : il faudrait le rejouer, pas le supposer.

## 4. Large 4 et B383

- **B383 corrigé** : au plafond, la rédaction reçoit `NOTE_FIN` et plus la promesse d'une recherche. Test, levier `consigne_fausse_au_plafond`, témoin rouge sur 72bf4a26 (`temoin_b383.txt`).
- **Ce que l'appel réel prouve** : sur le vrai plan à 6 recherches du 02/11, Large 4 écrit 2 009 caractères et ne demande aucun outil (31,1 s, 0,018 USD ; `sondes/sonde_b383.json`). **Ce qu'il ne prouve pas** : un seul tirage ; et ce n'est pas un tour entier. Le rejeu du tour complet répond aussi (2 940 caractères), mais par un autre chemin : 3 recherches au plan.
- **Aucune réponse vide ni de secours sur `l4`** sur ses 16 tours. Sur les 15 neufs : aucune réponse à l'échéance, durée max 129,3 s (N-04.0), tous les autres sous 74 s.
- **Son coût dépend d'un prix non tranché** : 0,025 ou 0,050 USD par tour, donc 1,6 à 3,1 fois moins que `ch`. Seule la facture le dira.

## 5. Comportements inattendus

- **Décision coupée, comptée « rien »** : N-11.1 `cm`, `length` à 16 384 jetons, 103 s, sans erreur visible (B388).
- **N-09.0 `ch`** : la rédaction Flash `high` écrit encore à 156 s ; échéance à 214 s ; l'élève reçoit la liste de secours (B385). `cm` et `l4` répondent sur la même question.
- **N-03.0 prod** : appel fini sur `length` à 117,6 s, secours à 212 s. Le mécanisme déjà vu au rejeu à 210 s.
- **Décisions** : 35 séries et 19 sans demande, soit 15 `PRET`, 3 réponses entières écrites pour rien et 1 coupée. Le code ignore ce texte.
- **Les écoles non lues, relevé sans jugement** : N-03.0, l'école des Gobelins n'est lue sur aucun des 4 bras ; à la lecture de voir si la base la porte. D'autres noms non lus varient selon le bras (`lire.txt`).

## 6. Limites

- Un tirage par tour : un écart d'une ou deux réponses n'est pas un effet établi. Plusieurs écarts de durée ci-dessus sont du tirage, comme le montre le plan de V-INF-05.
- Le pipeline, pas la route : ni relais du site. La garde de rendu n'aurait rien changé (`lire.txt`, relevé hors ligne).
- `l4` à une autre heure, et fournisseur différent : Mistral seul, contre Scaleway pour GLM. L'écart mêle modèle, fournisseur et heure.
- La suite complète n'a pas tourné (règle machine) : 95 tests verts sur `tests/un_coup` et le flux, témoins rouges sur la version fautive. `src/v2` n'a pas changé (`src_v2_sha` e9f4e54923d4 relu au démarrage du banc). Aucun juge indépendant.

## 7. Traces

| Quoi | Où (`OrientIA-wt-uncoup/`) |
|---|---|
| Règle, avenant | `docs/un_coup/combo/REGLE.md` |
| Code | `src/un_coup/pipeline.py`, `eclaireur_combo.py` ; `tests/un_coup/test_combo.py` |
| Témoins, sondes | `docs/un_coup/combo/temoin_*`, `sondes/`, `controle_questions.txt` |
| Chiffres | `results/un_coup/2026-11-03_combo/` : `lire.txt`, `lenteur.txt`, `filtre_b.txt`, `tours.jsonl`, `runs.jsonl` |
| Réponses | `reponses.json` (neuves, 4 bras), `reponses_anciennes.json` |
