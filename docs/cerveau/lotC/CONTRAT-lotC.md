# Contrat du lot C : panne, vitesse, ex æquo

Version v0, 26/09/2026, Claudette. Ordre `2026-09-26-2031-claudette-orientai-lot-c-technique` (go de Matteo le 26/09
à 20h30, Telegram 10840, relayé par Jarvis). Écrit AVANT toute ligne de code et tout appel payant (section 14.1 du
contrat du cerveau). Statut : soumis à Jarvis (relecture et recompte), puis à Matteo (choix de la section 9).

v1 (26/09, 21h10, avant tout code et tout appel payant) : **choix tranchés par Matteo (Telegram 10846, relayé par
Jarvis)**, section 9 bis ; recompte indépendant de Jarvis identique (loi par appel, jetons par tour, latences, relances,
ex æquo, lexique rejoué octet pour octet) ; note sur le passage 1b en 4.1.

v1.1 (26/09, 21h35, après le palier 0 et AVANT le palier 1) : correctif des libellés d'insertion et d'apprentissage,
section 12.

v1.2 (26/09, 21h40, après le palier 1 et AVANT les bancs) : critère 2 du gate F tranché faux positif par Jarvis ;
correctif d'instrument, l'appel coupé est inscrit dans la trace ; mesures d'attribution ajoutées au rapport des bancs,
section 13.

Contrat parent : `docs/cerveau/CONTRAT-cerveau.md` v1.2. Contrat précédent : `docs/cerveau/etape4/CONTRAT-etape4.md`
v1.5 (sections 12 ter et 15). Point de départ mesuré : `results/multiversion/2026-09-26_v2e4/RAPPORT.md` (code joué
3b8b951, prompt v1 `145f0dd5a53c`, base `54f8aab3110f`).

Toutes les mesures de ce contrat ont été faites le 26/09/2026, sans appel d'API, sur les traces de l'étape 4 (et de
l'étape 3 pour la comparaison des prompts). Elles sont rejouables par deux scripts de lecture seule, qui ne touchent
ni `src/v2` ni les traces :

- `.venv/bin/python docs/cerveau/lotC/mesures/depart_lotC.py` produit `mesures/depart_lotC.json` : pannes, latence,
  leviers de vitesse, comparaison v0 / v1, ex æquo (la partie ex æquo rejoue `trouver_formation` sur la base locale) ;
- `.venv/bin/python docs/cerveau/lotC/mesures/absence_lotC.py` produit `mesures/absence_lotC.json` : le lexique
  d'absence actuel contre le lexique proposé, sur le lot 0 seulement, chaque déclenchement lu.

Les autres chiffres viennent de commandes courtes, relevées dans la section où elles servent.

## 0. En bref

- **Panne** : 3 tours sur 79 au premier passage du vertical, 1 après rejeu. Chaque fois, 3 appels aboutissent, puis
  le 4e dépasse 120 s trois fois de suite : 382 à 402 s par tour, puis aucune réponse. **Les deux nouvelles tentatives
  rejouent la même demande et échouent de la même façon** : elles triplent l'attente sans rien sauver. Et la trace du
  tour est perdue (section 1.1).
- **Vitesse** : le temps d'un tour suit les jetons que le modèle écrit (0,97 s + 4,62 s par millier au vertical,
  253 appels). Au p90, un tour produit **12 545 jetons de sortie au vertical**. Tenir un p90 de 15 s demanderait
  environ 2 500 jetons par tour, soit 5 fois moins. **Aucun levier de ce lot n'en approche** : le plafond de 15 s n'est
  pas atteignable avec GLM 5.3 tel qu'il raisonne (section 3). Ce lot supprime le temps perdu et borne le pire cas ;
  le plafond relève d'une décision de Matteo (choix C3).
- **Ex æquo** : sur 81 appels de `trouver_formation` non vides des étapes 3 et 4, 5 ont plus de 10 candidats au score
  maximal (1,0) : 11, 12, 13, 13 et 23 candidats, plus une recherche nationale à 179. L'outil en montre 10 et coupe les
  autres. Les 3 options du PASS de Lille coupées sont à l'origine de 2 des 5 erreurs de fait de l'étape 4 (section 4).
- **Lexique d'absence** : deux trous, trouvés sur ces deux erreurs. Sur le lot 0 (seul jeu d'étalonnage), la précision
  passe de 9/13 = 69,2 % à 15/17 = 88,2 % (section 5).
- **Recommandation** (section 9) :
  - panne : une échéance de 120 s par tour, qui remplace le timeout de 120 s par appel. Aucune nouvelle tentative après
    un dépassement de temps. À l'échéance, une réponse de secours construite sans modèle, depuis ce qui a été lu. La
    trace est gardée ;
  - ex æquo : `trouver_formation` montre tout le groupe au meilleur score jusqu'à 25 candidats ;
  - lexique : fenêtre élargie, exclusion ramenée à ce que le prompt demande, absences niées écartées ;
  - prompt v1 : **inchangé** (sha `145f0dd5a53c`).

## 1. Panne

### 1.1 Ce qui se passe, mesuré

Source : `results/multiversion/2026-09-26_v2e4/bancs_passage1/v2e4__vertical.jsonl` (premier passage) et
`v2e4__vertical.jsonl` (après rejeu), lus par `depart_lotC.py`, clé `pannes`.

| tour | latence | appels aboutis avant | jetons de sortie avant | rejeu |
|---|---|---|---|---|
| V-INF-05 t0 | 382,5 s | 3 | 3 810 | panne, 401,9 s |
| V-INF-05 t1 | 381,9 s | 3 | 2 084 | répond, 49,9 s |
| V-SAN-11 t0 | 401,2 s | 3 | 9 685 | répond, 240,9 s |

Ce que montre le code (`src/v2/pipeline.py`, `_appel`) : une erreur autre que 429 est retentée 2 fois, avec 5 puis
10 s d'attente. Un dépassement de 120 s est donc joué 3 fois, soit 360 s plus les attentes. La vitesse de l'API était
normale au moment des bancs (4,74 s par millier de jetons de sortie, RAPPORT section 5). Le modèle rejoue la même
demande avec les mêmes messages, et le raisonnement repart aussi long (supposé : aucun des 3 appels n'a rendu de
jetons).

Deux défauts d'instrument :
- **la trace est perdue** : `Pipeline.repondre` lève `PanneModele`, et le lanceur ne garde que l'usage. Les 3 lignes en
  panne ont `trace` vide et `appels` vide (`trace_gardee: false`). On ne sait donc pas si l'appel perdu demandait des
  outils ou rédigeait ;
- **ce que voit l'élève n'est pas une réponse** : la plateforme n'a encore aucun v2 branché ; au banc, la réponse est
  vide. Le RAPPORT de l'étape 4 l'estime à 6 minutes d'attente, puis un message d'excuse.

Tours les plus longs sans panne, après rejeu (latence du lanceur) : au vertical 240,9, 160,9, 114,3, 86,4 s ; au lot 0
114,2, 111,2, 107,1, 92,1 s ; au gate F 1a 104,3, 81,9 s. Appel le plus long qui a abouti : 110,2 s au vertical (où la plus grosse sortie d'un appel
est de 11 598 jetons) ; au lot 0, un appel a rendu 20 078 jetons en 105,5 s.

### 1.2 Options

**P1. Pas de nouvelle tentative après un dépassement de temps.** Les nouvelles tentatives restent pour les 429, les
erreurs 5xx et les coupures de connexion. Effet mesurable sur les traces : un tour en panne passe de 380 à 400 s à
environ 120 s plus les appels précédents. Il reste une panne sans réponse. Ce n'est pas une option à elle seule, c'est
une brique des deux suivantes.

> **Amendement du 27/10/2026 (B172)** : chez Scaleway, un fournisseur qui ne rend aucun octet pendant 15 s n'est pas un
> dépassement au sens de P1 ; l'appel bascule chez Mistral. Un flux qui écrit jusqu'à l'échéance reste sous P1.
> `docs/fiabilite/b172/CONTRAT-P1-amendement.md`.

**P2. Plafond de jetons par appel** (`max_tokens`, accepté par le SDK installé : paramètre de `chat.complete`). Un
appel qui s'emballe s'arrête à K jetons au lieu de dépasser 120 s. Appels touchés sur les traces de l'étape 4 :

| K | secondes au plafond (loi du banc) | appels touchés, vertical | lot 0 | gate F 1a |
|---|---|---|---|---|
| 4 000 | 19,4 | 22 (8,7 %) | 30 (17,5 %) | 7 (6,6 %) |
| 6 000 | 28,7 | 9 (3,6 %) | 10 (5,8 %) | 4 (3,8 %) |
| 8 000 | 37,9 | 5 (2,0 %) | 4 (2,3 %) | 2 (1,9 %) |

- **Non établi** : ce que rend GLM 5.3 quand le plafond tombe pendant le raisonnement. La doc Mistral (context7,
  `/mistralai/platform-docs-public`, lue le 26/09) montre que `completion_tokens` compte le raisonnement, mais ne dit
  pas ce que vaut `content` quand `finish_reason` vaut `length`. Si le texte est vide, il faut une relance, qui peut
  s'emballer à son tour. À mesurer au palier 0 avant tout choix.
- **Effet sur la qualité** : les appels touchés sont des appels qui aboutissent aujourd'hui. À K = 8 000, 11 appels
  sur 530 seraient coupés alors qu'ils répondent.

**P3. Échéance du tour, et réponse de secours construite sans modèle.** Une horloge par message de l'élève, à partir de
son arrivée (filtre compris). Chaque appel au modèle reçoit comme timeout le temps qui reste (`timeout_ms` par appel,
accepté par le SDK). À l'échéance :
- **si un brouillon existe déjà** (échéance pendant la réécriture) : il est rendu, après retrait des phrases que le
  vérificateur rejette, exactement comme au 2e brouillon aujourd'hui ;
- **sinon**, une réponse écrite par le code, depuis les fiches lues dans ce tour :
  - une phrase fixe (« Je n'ai pas pu terminer ma réponse à temps. Voici ce que j'ai déjà vérifié : ») ;
  - pour chaque formation lue, son intitulé, son établissement et sa commune ;
  - les chiffres de l'essentiel, avec le libellé exact de l'outil, sa portée et son année ;
  - une phrase de fin qui invite à reposer ou préciser la question ;
- **si rien n'a été lu** : la phrase fixe et l'invitation seulement.

  Tous les chiffres viennent des outils : la garantie « 100 % adossés » tient par construction, et le vérificateur
  final la recompte. Aucun appel au modèle n'est fait après l'échéance.

Tours touchés, sur les traces de l'étape 4 (tours sans panne, plus les pannes) :

| échéance | vertical (77 + 1 à 3 pannes) | lot 0 (66) | gate F 1a (32) |
|---|---|---|---|
| 90 s | 3 + pannes | 4 | 1 |
| 120 s | 2 + pannes | 0 | 0 |

- **Effet attendu sur la panne** : 0 tour sans réponse, attente au plus égale à l'échéance plus le vérificateur final
  (moins de 1 s, supposé : le vérificateur ne fait aucun appel).
- **Effet attendu sur la qualité** : un tour en secours est moins bon qu'une réponse rédigée (liste de chiffres, sans
  conseil). À 120 s, 3 à 5 tours sur 146 aux bancs (2 tours longs, plus 1 à 3 pannes) ; à 90 s, 8 à 10. Il est jugé comme toute réponse et compte dans
  l'erreur de fait et la note.
- **Ce que voit l'élève** : au plus 2 minutes, puis une réponse partielle et honnête, au lieu de 6 minutes et d'un
  message d'excuse.

**P4. Réponse de secours rédigée par un autre modèle** (par exemple Small 4, sans raisonnement), depuis les résultats
d'outils. Meilleure prose que P3, mais c'est un changement de modèle pour une partie des réponses, hors du périmètre de
ce lot sans décision de Matteo. Sa vitesse sur ce travail n'est pas mesurée.

**Recommandation : P1 + P3, échéance de 120 s.** P3 supprime la panne sans dépendre d'un comportement du modèle non
établi (P2). 120 s plutôt que 90 s, parce que 90 s ferait passer en secours 8 à 10 tours sur 146, dont 7 qui répondent
aujourd'hui, contre 3 à 5 à 120 s ; les 4 de plus sont au lot 0, entre 92 et 114 s. P2 reste une option, à trancher après la mesure du palier 0 si Matteo
le souhaite.

**Instrument** (dans tous les cas) : une panne restante garde sa trace. La trace est attachée à l'exception et le
lanceur l'écrit. Un tour en secours porte `secours: "brouillon" | "fiches" | "vide"` et le temps à l'échéance.

## 2. Ce que le prompt v1 coûte en temps, mesuré

Comparaison étape 3 (prompt v0) et étape 4 (prompt v1), mêmes bancs, tous appels au modèle principal alignés avec le
relevé du client (`depart_lotC.json`, clé `v0_contre_v1`) :

| banc | jetons de sortie v0 → v1 | rapport | raisonnement (caractères) | entrée médiane par appel |
|---|---|---|---|---|
| vertical | 340 597 → 416 192 | ×1,22 | ×1,28 | 6 315 → 7 123 |
| lot 0 | 310 023 → 407 479 | ×1,31 | ×1,39 | 5 419 → 6 304 |
| gate F | 104 301 → 152 254 | ×1,46 | ×1,57 | 5 873 → 6 838 |

L'entrée ne pèse rien dans la latence (loi de l'étape 4, section 8.1 de son contrat). Ce qui coûte, c'est le
raisonnement que le prompt v1 déclenche. Revenir au volume de sortie du v0 ramènerait au mieux la latence de l'étape 3
(p90 43,5 s au vertical, 49,5 s au lot 0). C'est une borne haute du gain, pas une estimation. Et ce serait toucher au
texte qui a fait passer l'erreur de fait de 22 % à 3,4 %. **Aucune modification du prompt n'est proposée dans ce lot.**
Si Matteo veut l'explorer, c'est un diff soumis à part, joué sur le gate F avec la même règle qu'à l'étape 4.

## 3. Vitesse : ce qui est atteignable

### 3.1 Où part le temps (étape 4, tours sans panne ni court-circuit)

| | vertical (77) | lot 0 (66) | gate F 1a (32) |
|---|---|---|---|
| latence médiane / p90 (rang) | 21,1 / 50,4 s | 33,9 / 72,2 s | 14,7 / 62,1 s |
| appels au modèle par tour, médiane | 3 | 2 | 3 |
| jetons de sortie par appel, médiane / p90 / max | 985 / 3 778 / 11 598 | 1 647 / 5 358 / 20 078 | 819 / 2 782 / 14 025 |
| jetons de sortie par tour, médiane / p90 | 4 019 / 12 545 | 5 310 / 11 414 | 3 402 / 10 312 |
| loi par appel : a + b par millier de jetons de sortie | 0,97 + 4,62 | 3,67 + 4,32 | 2,88 + 3,19 |
| part de l'appel le plus long dans le tour, médiane | 54 % | 61 % | 57 % |
| premier signe visible (filtre + 1er appel), médiane / p90 | 5,1 / 16,4 s | 12,5 / 34,9 s | 4,3 / 13,7 s |

(Jetons par tour : commande courte sur les mêmes traces, somme des `sortie` du modèle principal.)

**Ce que dit ce tableau.** Pour tenir 15 s au p90 avec 3 appels, il faut environ (15 - 3 × 0,97) / 4,62 = 2,6 milliers
de jetons de sortie par tour au p90. Le vertical en produit 12,5. Aucun réglage connu de GLM 5.3 ne divise le
raisonnement par 5 : « none » est refusé par l'API, « low » l'augmente (×1,24, contrat de l'étape 4, 15.5).

### 3.2 Leviers, gain estimé

Méthode : chaque tour de l'étape 4 est rejoué avec ses appels mesurés, en retirant ce que le levier retire. **Ce sont
des estimations, pas des mesures.** p90 au rang le plus proche.

| levier | p90 vertical | p90 lot 0 | p90 gate F | source et réserve |
|---|---|---|---|---|
| aucun (mesure) | 50,4 | 72,2 | 62,1 | |
| plafond de 6 000 jetons par appel (P2) | 49,7 à 58,6 | 64,5 à 70,6 | 49,4 à 56,1 | borne optimiste : rien d'autre ne change ; prudente : chaque appel coupé est suivi d'une relance de durée médiane |
| plafond de 4 000 jetons | 47,4 à 57,2 | 53,6 à 63,5 | 49,4 à 49,7 | idem ; 17,5 % des appels du lot 0 coupés |
| sans les appels de réécriture | 44,4 | 72,2 | 49,4 | borne haute : la réécriture porte la garantie des chiffres, elle ne se retire pas |
| échéance de 120 s (P3) | 50,4 | 72,2 | 62,1 | ne touche que le pire cas (max 240,9 s au vertical → 120 s) |
| pas de nouvelle tentative après un dépassement (P1) | inchangé | inchangé | inchangé | ne touche que les pannes : 380-400 s → environ 120 s |
| retour au volume de sortie du prompt v0 | 43,5 au mieux | 49,5 au mieux | | section 2 ; non proposé |
| streaming de la réponse | inchangé | inchangé | inchangé | la réponse s'affiche une fois vérifiée (garantie « 100 % adossés », section 2 du parent) : la diffuser mot à mot avant le vérificateur casserait la garantie. Ce qui s'affiche pendant l'attente, ce sont les étapes (« je cherche... », choix Q2 du parent), dès le premier appel : premier signe visible ci-dessus |
| outils indépendants demandés ensemble | non estimé | | | déjà demandé par le prompt v1 ; 1,64 outil par tour d'appels à l'étape 3 ; rien de nouveau à proposer sans toucher au prompt |

**Lecture** : aucun levier de ce lot ne baisse nettement le p90. Le plafond de jetons gagne quelques secondes dans le
cas favorable et en perd dans l'autre. Ce que ce lot peut garantir : **plus de tour au-delà de 2 minutes** et plus
d'attente de 6 minutes. **Le p90 < 15 s demande un autre modèle ou un autre fournisseur**, ce qui sort de ce lot (choix
C3).

### 3.3 Option séparée pour Matteo : modèle ou fournisseur (non appliquée)

- **Ce qui est établi** :
  - la doc Mistral cite `reasoning_effort="none"` pour Small et Medium 3.5 (contrat de l'étape 4, section 8.2,
    context7 lu le 26/09) ;
  - Medium 3.5 n'appelait pas les outils au banc D, même forcé (`results/donnee_etape_d/sonde_outil/RESUME.md`) ;
  - GLM 5.3 a été choisi au banc E sur l'erreur de fait (12,7 % contre 75,9 % pour la prod), pas sur la vitesse ;
  - la contrainte du cap : Mistral ou open-weights, jamais un modèle américain propriétaire (REPRISE, état au 23/09).
- **Ce que demanderait une vraie réponse** : un banc de modèles (sur le modèle du banc E), avec la latence en critère
  écrit à côté de l'erreur de fait. C'est un lot à lui seul, avec son contrat, son budget et le juge.
- **Autre voie** : servir GLM 5.3 (open-weights) par un autre fournisseur européen plus rapide. Débit non mesuré.

## 4. Ex æquo : recherche exhaustive

### 4.1 Mesure

`trouver_formation` trie les candidats par score (part des termes de la demande trouvés), puis par distance et par
identifiant, et en rend 10 (`src/v2/outils.py`, `cands[:10]`). Depuis l'étape 4, des ex æquo coupés sont signalés
(« 13 candidats ont le même score que le 10e, dont 3 non montrés : [...] utilise chercher_formations »). Mais le modèle
ne va pas les chercher : sur V-SAN-02 comme sur F-HSAN-02, il lit 5 puis 10 fiches, jamais les 3 cachées (traces de
l'étape 4, outils appelés).

Rejeu de chaque appel distinct de `trouver_formation` des traces des étapes 3 et 4 sur la base locale
(`depart_lotC.json`, clé `ex_aequo`) : 96 appels distincts, 15 vides, 70 dont le groupe au meilleur score tient dans
les 10. Les 11 autres :

| tour | demande | score du meilleur | taille du groupe au meilleur score |
|---|---|---|---|
| V-SAN-21 | PASS, Limoges | 1,0 | 11 |
| L16 | économie et gestion, Paris | 1,0 | 12 |
| V-SAN-02, F-HSAN-02 | PASS (santé), Lille | 1,0 | 13 |
| E26 | licence psychologie (sans lieu) | 1,0 | 23 |
| E26 | licence informatique (sans lieu) | 1,0 | 179 |
| L16 | économie et gestion Dauphine | 0,67 | 43 |
| V-SAN-08, V-INF-04, L01, L16 | Sorbonne psychomotricité ; INSA Toulouse ; INSA Lyon ; Paris-Dauphine | 0,5 | 78 à 145 |

Deux cas distincts :
- **score 1,0** : tous les candidats répondent entièrement à la demande. Ce sont les options d'une même formation
  (13 PASS de Lille, 11 à Limoges) ou une demande nationale. Les couper fait perdre des formations qui répondent ;
- **score < 1** : aucun candidat ne répond entièrement. Souvent, l'établissement n'est pas dans la base (INSA : écoles
  hors périmètre, supposé). Les ex æquo sont alors des correspondances partielles, et en montrer plus n'aide pas.

Note (v1, recompte de Jarvis du 26/09) : le passage 1b du gate F (`palier1b/v2e4r__gatef.jsonl`, `reasoning_effort`
« low », hors du périmètre ci-dessus) ajoute 2 cas. « licence mathématiques informatique », sans lieu (F-NINF-01) : 99
candidats au score 1,0 ; « Parcours d'accès santé », Poitiers (F-HSAN-09) : 13 à 0,67. Aucun ne change X1 : le premier
dépasse 25, le second est une correspondance partielle.

### 4.2 Options

- **X1. Montrer tout le groupe au meilleur score, jusqu'à 25.** Si le groupe au meilleur score dépasse 10 et en compte
  au plus 25, l'outil le rend en entier. Au-delà, il garde 10 lignes et le message actuel. Sur les traces, cela couvre
  tous les groupes à score 1,0 sauf la demande nationale à 179, qui relève de `chercher_formations`. Coût : environ
  100 caractères par ligne en plus, soit 1 300 caractères au plus pour 13 lignes supplémentaires. L'entrée ne pèse pas
  dans la latence (section 3.1).
  - Ce que X1 ne garantit pas : que le modèle **lise** les 13. Il en voit les options et les identifiants, mais les
    chiffres passent par `lire_fiche`, 5 fiches par appel, soit 3 appels pour 13. Supposé suffisant : à l'étape 4, sur
    F-HSAN-02, le modèle lit les 10 montrés en 2 appels.
- **X2. Pagination** (`suite: 2` pour les 10 suivants). Laisse la décision au modèle, qui ignore déjà le signal actuel.
  Non recommandé.
- **X3. Lecture forcée des cachés par le pipeline.** Déterministe, mais le pipeline choisit à la place du modèle ce qu'il
  lit, et ajoute des fiches qu'il n'a pas demandées au contexte. Non recommandé.

**Recommandation : X1**, seuil 25. Le seuil est un choix. La mesure dit seulement que les groupes à score 1,0 des
traces font 11, 12, 13, 13 et 23 candidats, plus une demande nationale à 179.

## 5. Lexique d'absence

### 5.1 Les deux trous

Sur les deux erreurs du PASS de Lille (RAPPORT de l'étape 4, section 3), le détecteur ne s'est pas déclenché
(`absence_lotC.json`, `temoins`) :
- **fenêtre trop courte** : « Aucune de ces 10 options n'est à 6 % » met 3 mots entre « aucune » et « options » ; le
  motif en admet 2 (`(?:\w+\s+){0,2}?`) ;
- **exclusion trop large** : « Rassure-toi : dans les données officielles Parcoursup (session 2025), aucun PASS de Lille
  n'affiche 6 % » est prise par le motif, puis écartée parce que la phrase contient « données ». L'exclusion
  (`_PAS_UNE_ABSENCE` : « publi », « disponible », « chiffre », « donnée » n'importe où) visait « non publié » et « non
  disponible », voulus par le prompt. Elle écarte aussi toute absence dite près du mot « données ».

Ces deux phrases viennent du vertical et du gate F : elles servent de témoins, jamais d'étalonnage (règle de l'étape
4, 6.2).

### 5.2 Lexique proposé, étalonné sur le lot 0 seulement

- **fenêtre** : ajout de « aucun(e) de / des / du [ces, les, mes, tes] [nombre] [un mot] NOM » ;
- **exclusion** ramenée à ce que le prompt demande : « non / pas / jamais [encore] publié, disponible, renseigné », et
  « aucun(e) [un mot] chiffre, donnée, taux, statistique » ;
- **absence niée** : « ne veut pas dire », « ne signifie pas » écartent la phrase. C'est ce qu'a montré la lecture du
  lot 0 : « Ça ne veut pas dire qu'il n'y a pas de BTS en électricité » (L07), « Cela ne veut pas dire que ces
  formations n'existent pas » (E25).

Jeu d'étalonnage : lot 0 de l'étape 3 (v2 et prod de la référence figée) et lot 0 de l'étape 4, brouillons compris.
Chaque phrase prise par l'un ou l'autre lexique a été lue (19 phrases, verdicts dans le script, même critère qu'à
l'étape 4 : la phrase affirme-t-elle qu'une formation n'existe pas, ou qu'aucune n'a une valeur ?).

| | déclenchements | vraies absences | précision |
|---|---|---|---|
| lexique actuel | 13 | 9 | 69,2 % |
| lexique proposé | 17 | 15 | 88,2 % |

Témoins : les 2 phrases du PASS de Lille sont prises par le lexique proposé (aucune par l'actuel). 4 phrases voulues
par le prompt (« n'est pas publié », « aucun chiffre [...] disponible », « aucune donnée publiée », « n'est pas
disponible ») ne sont prises par aucun des deux. Les 2 faux positifs restants : « Aucune mention de prépa obligatoire »
(prod, L18) et « être boursier ne t'interdit aucune école » (L12).

La précision reste sous 95 % : **D5 reste « b »**. Une absence au 2e brouillon est tracée, pas retirée. Le détecteur
continue de déclencher la réécriture, seulement quand un résultat du tour était incomplet (condition inchangée).

Ce que le lexique ne voit toujours pas : une absence dite sans ses mots, et une absence complète mais fausse par un
défaut d'outil. X1 réduit ce second cas pour les ex æquo.

## 6. Périmètre

**Dans le lot C** :
- P1 et P3 (ou l'option retenue par Matteo), avec l'instrument de la section 1 ;
- X1 ;
- le lexique d'absence de la section 5 ;
- le lanceur, qui garde la trace d'un tour en panne ou en secours (`src/eval/multiversion/versions/v2.py`) ;
- les runs par paliers (section 8) ;
- l'export pour l'explorateur ;
- REPRISE et backlog.

**Hors du lot C** :
- tout changement de modèle ou de fournisseur (option 3.3, choix C3) ;
- toute modification du prompt v1 (section 2) ;
- le corpus de procédures (étape 6) ;
- la conversation (étape 5) ;
- toute mise en prod.

**Ne bouge pas** :
- les bancs (vertical `f467374be3d7`, lot 0 `5b268bf34d91`) et le gate F (`5c78dc6e9001`) ;
- le juge `judge_v2` ;
- la référence figée ;
- la base (`54f8aab3110f`) ;
- `src/rag/scope_classifier.py` ;
- le prompt v1 (`145f0dd5a53c`) ;
- `PLAFOND_OUTILS` (6) et `lire_fiche` (5 fiches par appel).

## 7. Règle de décision, écrite avant le run

**Instruments inchangés** : mêmes bancs, même lanceur (à la trace près, section 1), même juge `judge_v2`, même
référence figée. Code figé par son sha avant les bancs.

**Réglage** : il n'y a pas de réglage sur un banc de mesure. Les trois changements sont déterministes. Ils se
vérifient par les tests (section 10) et par le gate F sur ses critères déterministes. **Au plus 2 passages du gate
F**. Entre les deux, seulement des correctifs généraux, écrits dans un amendement daté avant le passage suivant.

**Mesure** : vertical (79 tours) et lot 0 (67 tours), joués **une fois** sur le code figé, après une sonde de vitesse
de l'API (seuil de l'étape 4, 15.2 c : médiane par appel au-delà de 11,3 s par millier de jetons de sortie, les bancs
sont reportés). **Pas de rejeu des pannes** : c'est ce que le lot doit supprimer.

**Critères principaux, un par levier** :

| levier | critère | seuil |
|---|---|---|
| panne (P3) | tours sans réponse sur les 146 tours des bancs | **0** |
| panne (P3) | latence maximale d'un tour | **≤ échéance + 5 s** (125 s pour 120 s) |
| ex æquo (X1) | candidats au meilleur score non montrés, groupe ≤ 25, sur tous les appels de `trouver_formation` des bancs et du gate F | **0** |
| lexique | précision sur le lot 0 du lot C, chaque déclenchement lu | publiée ; D5 passe à « a » seulement si ≥ 95 % |
| vitesse | p90 du vertical et du lot 0, brut ET normalisé par la vitesse de l'API | **pas au-dessus de l'étape 4** (50,4 et 72,2 s bruts ; 60,0 et 81,9 s normalisés) |

**Garde-fous** (juge, vertical). Tous sont requis pour déclarer le lot C sans régression ; sinon on rapporte, et
Matteo tranche :
1. erreur de fait sur les 59 tours hors recouvrement **≤ 10 %** (au plus 5), un tour sans réponse comptant comme un
   échec. Un tour en secours est jugé comme une réponse ;
2. **aucune nouvelle panne** (critère principal P3) ;
3. note moyenne (4 critères) **≥ 4,13**, la note de l'étape 4 ;
4. refus ≤ 5 sur 79 ;
5. chiffres affichés adossés : **100 %** (vertical, lot 0, gate F, secours compris) ;
6. tours en secours publiés, avec leur texte ; au-delà de 5 sur 146, c'est un constat à rapporter à Matteo.

Le bruit du juge n'est toujours pas mesuré (un passage). Un écart de 1 ou 2 erreurs sur 59 ne se distingue pas du
bruit : les garde-fous 1 et 3 se lisent avec cette réserve.

**Publié à côté** : latence médiane, p90 et max, avec et sans secours ; vitesse de l'API ; premier signe visible
(filtre + 1er appel) ; critère 1 bis et critère 1 ; jetons de sortie par tour ; coût.

## 8. Budget et paliers

Prix relus le 26/09/2026 à 20h39 UTC sur les pages publiées, par curl :
- `https://docs.mistral.ai/models/zai-glm-5-3` : GLM 5.3 à 1,4 USD par million de jetons en entrée (0,14 en cache),
  4,4 en sortie ;
- `https://docs.mistral.ai/models/mistral-small-4-0-26-03` : Small 4 à 0,15 et 0,6.

Inchangés depuis le relevé du 26/09 à 15h41 (contrat de l'étape 4, section 11). Le cache n'est pas compté : le coût est
surestimé, jamais sous-estimé. Coût mesuré par tour à l'étape 4 (`budget.json` du tag) : vertical 4,68 USD pour 79,
lot 0 3,69 pour 67, gate F 1a 1,87 pour 32, soit environ 0,06 USD par tour.

| palier | quoi | estimation | plafond cumulé | condition pour passer au suivant |
|---|---|---|---|---|
| 0 | fumée : 3 conversations du gate F ; 1 conversation avec une échéance forcée à 10 s (secours réel) ; si P2 est choisi, 3 appels avec `max_tokens` bas (ce que rend l'API coupée) | 0,40 USD | 0,60 USD | traces complètes, secours rendu et adossé, tests de sabotage verts |
| 1 | gate F complet, 2 passages au plus | 2,0 USD par passage | 4,60 USD | critères déterministes du gate F tenus ; amendement daté entre deux passages |
| 2 | sonde, puis vertical + lot 0, une fois | 8,5 USD | **13,5 USD** | arrêt automatique au plafond |

Arrêts automatiques :
- le plafond ;
- une garantie rouge (adossés < 100 %) à n'importe quel palier ;
- plus de 20 % de conversations en panne sur les 10 premières d'un palier. Avec P3, une panne est déjà un échec du
  critère principal.

Rien d'OpenAI : ChatGPT n'est pas rejoué, la référence figée sert.

**Ce qui demande le go de Matteo au moment de le lancer** : le juge, 79 verdicts au vertical sur l'abonnement. Pas de
juge sur le gate F : le lot ne règle rien sur lui qui demande un verdict. Pas de juge sur le lot 0 (choix C6 de
l'étape 3, maintenu).

## 9. Choix soumis à Matteo

| # | question | options | reco |
|---|---|---|---|
| C1 | Panne (section 1) | a) P1 seul (pannes plus courtes, toujours sans réponse) ; b) P1 + P2, plafond de jetons, après mesure au palier 0 ; c) P1 + P3, échéance et secours sans modèle ; d) P1 + P3 + P4, secours rédigé par un autre modèle | **c** |
| C2 | Échéance du tour (section 1.2, si C1 = c ou d) | a) 90 s (8 à 10 tours sur 146 en secours sur les traces) ; b) 120 s (3 à 5) | **b** |
| C3 | Plancher de latence p90 < 15 s (section 3) | a) le garder, déclaré non tenu, et ouvrir plus tard un banc de modèles ou de fournisseurs (lot à part, contrat et budget à part) ; b) le remplacer pour la démo par : aucun tour au-delà de l'échéance, p90 pas au-dessus de l'étape 4, premier signe visible publié ; c) les deux : b pour ce lot, a planifié | **c** : 15 s demande 5 fois moins de jetons que GLM 5.3 n'en produit au p90, aucun réglage connu ne le permet, et changer de modèle remet en jeu l'erreur de fait, qui était le critère du banc E |
| C4 | Ex æquo (section 4) | a) X1, tout le groupe au meilleur score jusqu'à 25 ; b) X2, pagination ; c) X3, lecture forcée | **a** |
| C5 | Lexique d'absence (section 5) | a) lexique proposé, D5 reste « b » ; b) inchangé | **a** |

Rien d'autre n'est soumis : le prompt v1 ne change pas (section 2).

## 9 bis. Décisions de Matteo, 26/09 à 21h07 (Telegram 10846, relayé par Jarvis)

La recommandation est suivie partout.

| # | décision | effet dans ce contrat |
|---|---|---|
| C1 | **c** : P1 + P3, pas de nouvelle tentative après un dépassement, échéance du tour et secours construit sans modèle, trace gardée | sections 1 et 10 |
| C2 | **b** : échéance de 120 s | sections 1.2 et 7 |
| C3 | **c** : pour ce lot, aucun tour au-delà de l'échéance, p90 pas au-dessus de l'étape 4, premier signe visible publié ; un banc de modèles ou de fournisseurs est planifié à part | sections 3 et 7 |
| C4 | **a** : X1, tout le groupe au meilleur score jusqu'à 25 | section 4 |
| C5 | **a** : lexique proposé, D5 reste « b » | section 5 |
| budget | plafond cumulé **13,5 USD**, arrêts automatiques de la section 8 | section 8 |

Le juge (79 verdicts au vertical) demande un go séparé de Matteo, pas inclus dans celui-ci. P2 (plafond de jetons)
n'est pas retenu : le palier 0 ne joue pas ses 3 appels.

## 10. Phase B, après le go (pour mémoire, rien n'est codé)

- **`src/v2/pipeline.py`** :
  - horloge du tour ;
  - timeout par appel égal au temps restant ;
  - pas de nouvelle tentative après un dépassement ;
  - `secours` construit par le code ;
  - trace attachée à toute `PanneModele`.
- **`src/v2/outils.py`** : X1 dans `trouver_formation`.
- **`src/v2/verificateur.py`** : lexique de la section 5.
- **`src/eval/multiversion/versions/v2.py`** : la trace d'un tour en panne est écrite. Nouvelle version `v2c` pour les
  bancs du lot, qui laisse `v2e4` rejouable.
- **Tests**, avec un sabotage par garantie (règle 9, levier `ORIENTIA_SABOTAGE_V2`) :
  - un dépassement simulé (client factice qui lève un timeout) doit donner une réponse de secours adossée, sans
    nouvelle tentative. Saboté (`secours_absent`), le test doit rougir ;
  - l'échéance atteinte pendant la réécriture doit rendre le brouillon nettoyé, pas une liste ;
  - un groupe de 13 ex æquo au meilleur score doit sortir en entier. Saboté (`ex_aequo_coupes`, retour à 10), le test
    doit rougir ;
  - les 2 témoins du lexique doivent être pris et les 4 témoins négatifs écartés. Saboté (`absence_laisse_passer`,
    levier existant), le test doit rougir ;
  - une panne restante doit garder sa trace dans la ligne du lanceur.
- **Runs par paliers** (section 8), avec les traces exportées pour l'explorateur. Juge seulement sur le go de Matteo.
- **Livraison** : REPRISE et backlog mis à jour dans le même lot, chaque item avec sa mesure. PR ouverte, sans merge
  sans le go de Matteo relayé par Jarvis.

## 11. Ce que ce contrat n'établit pas

- **La cause du raisonnement qui s'emballe.** Les 3 appels perdus n'ont rendu ni jeton ni trace. On sait seulement
  qu'un appel dépasse 120 s trois fois de suite sur la même demande.
- **Ce que rend l'API quand `max_tokens` coupe le raisonnement** (P2). À mesurer au palier 0 si P2 est choisi.
- **Que le modèle lira les 13 options** une fois montrées (X1). Il les voit ; les lire reste son choix.
- **Les gains de latence de la section 3.2.** Ils sont estimés par rejeu des appels mesurés, et seul le pire cas (P3)
  est borné par construction.
- **La qualité d'une réponse de secours.** Elle sera jugée au banc. Sur les traces, 3 à 5 tours sur 146 seraient
  concernés à 120 s.
- **Le bruit du juge** : un passage, pas de second juge.
- **La précision du lexique hors du lot 0.** 88,2 % est mesuré sur 17 déclenchements, un petit échantillon.

## 12. Amendement v1.1 (26/09, 21h35, après le palier 0, avant le palier 1)

Écrit après la lecture du palier 0 et avant tout autre run. Traces : `results/multiversion/2026-09-26_v2c/palier0/` (code joué
533cb73, `src_v2_sha` `e759bf5427c3`, prompt v1 `145f0dd5a53c`, base `54f8aab3110f`). Dépense : 0,185 USD sur 0,60.

### 12.1 Ce que le palier 0 a montré

| | mesure |
|---|---|
| v2c, F-R01, F-QINF-17, F-NINF-01 | 0 panne, 0 secours, chiffres adossés sur les 3 tours ; latence 5,6, 7,4 et 16,1 s ; vitesse de l'API 3,73 s par millier de jetons de sortie (5,64 à l'étape 3) ; `trouver_formation` a montré 4 puis 10 candidats (groupes au meilleur score de 1 et 2) |
| v2c10 (échéance 10 s), F-R01 | a répondu en 5,0 s, avant l'échéance : pas de secours. Écart à la liste du feu vert de Jarvis, déclaré : la même version a donc été jouée sur F-NINF-01 (16,1 s en v2c), 0,045 USD |
| v2c10, F-NINF-01 | échéance à 10,01 s (`ReadTimeout` sur le 4e appel, pas de nouvel essai), latence totale 10,26 s ; secours « fiches » : 3 formations lues, chiffres adossés, 0 mal nommé |

**Défaut vu dans le texte du secours** : les chiffres d'insertion sortaient sous leur clé
(« insertion.taux_emploi_salarie_fr_6m : 64,71 % »), sans libellé ni promotion. Cause : les valeurs d'insertion et les
places en apprentissage de `lire_fiche` n'avaient pas de libellé. Mesure du 26/09 sur toute la base (3 945 fiches en
détail, 129 412 valeurs) : 886 valeurs d'insertion et 503 places en apprentissage sans libellé, toutes les autres en
ont un.

### 12.2 Correctif (général, pas taillé pour une question)

- Valeurs d'insertion : libellé « Insertion, [indicateur] ([dispositif], promotion [année], [diplôme]) » ; places en
  apprentissage : « Places en apprentissage, [établissement], [commune] ».
- Aucun de ces libellés ne dit « du cycle », « par an » ni « annuel », et leur portée reste vide : le vérificateur de
  libellé (6.1 de l'étape 4) n'en est pas changé.
- Test sur toute la base : chaque valeur rendue par `lire_fiche` a un libellé. Saboté (`libelles_absents`), le test
  rougit.
- Suite complète hors ligne : 3 737 verts, 43 sautés, 0 échec.

Le palier 1 joue ce code. Il reste un passage du gate F de marge (section 7 : au plus 2).

## 13. Amendement v1.2 (26/09, 21h40, après le palier 1, avant les bancs)

Écrit après la lecture du palier 1 et avant les bancs. Traces : `results/multiversion/2026-09-26_v2c/palier1/` (code
joué efd01d7). Dépense : 1,82 USD ; cumul du tag 2,01 USD sur 4,6.

### 13.1 Ce que le palier 1 a montré

| critère du gate F | palier 1 (v2c) | 1a de l'étape 4 |
|---|---|---|
| 1. fiches attendues | 95/102 = 93,1 %, vert | 95/102 |
| 2. formations citées hors des résultats | **1, rouge** | 0 |
| 3. clarification | 5/5, vert | 5/5 |
| 4. chiffres adossés | 392/392, vert | 386/386 |

- **Critère 2** : F-QSAN-18 (« comment on devient médecin ? », aucun outil de données appelé). La réponse écrit
  « **3. Ensuite : la faculté de médecine** Une fois en médecine, ce sont des études longues à l'université... ». Le
  détecteur y lit l'établissement de la base C nommé exactement « Faculté de médecine » (Strasbourg). **Décision de
  Jarvis, 26/09 à 21h32 : faux positif**, aucun établissement désigné. Le compteur n'est pas modifié ; le critère est
  publié rouge tel quel.
- **Critères du lot C** :
  - 0 panne ;
  - 0 candidat caché au meilleur score (les 5 appels avec des ex æquo cachés les ont à un score inférieur ; leur groupe
    au meilleur score, de 1 à 8, est montré en entier) ;
  - F-HSAN-02 lit les 13 PASS de Lille, dont psup:36433 (6 %), et le dit.
- **Un secours** : F-NINF-07, échéance à 120,1 s. Secours « fiches », adossé, 0 mal nommé. Le 3e appel a tourné environ
  97 s avant l'échéance, et ce temps n'apparaît dans la trace que par déduction.
- **Le correctif v1.1 ne change aucun verdict du vérificateur** : rejeu hors ligne des 36 brouillons de 1a avec les
  nouveaux libellés, 0 verdict « mal nommé » changé.
- **Latence du gate F** (publiée, pas un critère du palier) :
  - médiane / p90 / max : 24,0 / 71,6 / 120,1 s (1a : 14,7 / 62,1 / 104,3) ;
  - 13 tours atteignent le 6e outil (1a : 7).

### 13.2 Correctif d'instrument (aucun changement de comportement)

- Un appel au modèle qui n'aboutit pas (dépassement, erreur) est inscrit dans `trace.appels_coupes` : secondes,
  essai, motif, sans jetons. `appels_modele` reste apparié au relevé du client.
- Tests :
  - l'appel coupé est inscrit ; saboté (`appel_coupe_non_trace`), le test rougit ;
  - avec et sans l'inscription, la réponse, les appels envoyés et les appels aboutis sont identiques ;
  - les essais échoués d'une panne sont inscrits.
- Suite complète hors ligne : 3 741 verts, 43 sautés, 0 échec.

### 13.3 Publié en plus au rapport des bancs (demande de Jarvis)

Pour attribuer un éventuel recul du p90 à X1, publiés pour chaque banc, contre l'étape 4 :
- appels à `lire_fiche` par tour ;
- fiches lues par tour ;
- tours qui atteignent le 6e outil.

