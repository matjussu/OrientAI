# Règle du banc complet de Large 4

Ordre 2026-11-03-1644 et avenant de Jarvis (Matteo 14115), Claudette 2, 03/11/2026. Écrite et commitée avant le banc. **Matteo a lu `ETUDE.md` et donne lui-même le signal de lancement.** Rien en prod, aucune variable Railway, PR #306 en brouillon.

**Décidé par Matteo (14115)** : montage `bh` ; aucun retrait, pas de `--exclure` ; console Mistral vérifiée par lui, assez de crédit ; PC allumé cette nuit ; disque jugé suffisant.

## 1. La question

Pas un verdict : Matteo (14110) veut relire toutes les réponses de Large 4 demain, et en tirer des thèmes à comparer au backlog. Ce banc les produit, avec à côté la réponse de référence de chaque tour.

## 2. Le montage : `bh`, décidé par Matteo

Large 4 `high`, dans **la boucle de la prod** (`Pipeline`, `src/v2` inchangé, `PipelineBoucle` n'ajoute que la trace), vérificateur en observation, 210 s, chez Mistral.

Pourquoi, mesure : sonde du 03/11, `results/un_coup/2026-11-03_sonde_large4/lire.txt`, 5 questions, 4 montages, un tirage :

| | bh | ah (lu ce matin) | bm | am |
|---|---|---|---|---|
| Durée moyenne ; médiane | 71,9 ; 72,3 s | 70,4 ; 83,0 s | 70,8 ; 72,6 s | 67,9 ; 63,0 s |
| Coût moyen, prix doc UE ; catalogue UE | 0,037 ; 0,072 | 0,031 ; 0,061 | 0,025 ; 0,049 | 0,028 ; 0,055 |
| Pannes, vides, secours, échéances | 0 | 0 | 0 | 0 |
| Fiches montrées, sur les 5 tours | 19 | 27 | 13 | 16 |
| Chiffres adossés ; non adossés | 77 ; 6 | 113 ; 1 | 68 ; 2 | 78 ; 5 |

- **Boucle ou prototype A : aucun écart de durée établi.** La même question varie plus d'un montage à l'autre que les montages entre eux (V-INF-05 : 29,7 à 109,6 s ; N-04 : 37,0 à 79,1 s, et 129,3 s ce matin sur `ah`).
- **Ce qui fait pencher vers la boucle : c'est ce que la route sert déjà.** Le banc mesure alors ce qui partirait en prod, sans passer par le changement de pipeline (`ETUDE.md`, section 1).
- **Ce qui penche vers A, et que je ne cache pas** : plus de fiches montrées et de chiffres adossés. La cause probable est la phrase de l'identifiant, que seul A reçoit (supposé : effet de consigne et effet d'architecture ne se séparent pas ici). Et c'est `ah` que Matteo a lu à l'aveugle.
- **Medium écarté** : aucun gain de durée sur ces tirages, 30 % de coût en moins sur la boucle, et V-INF-17 sans aucune fiche montrée sur `bm` et `am`, avec 9 et 5 fiches en `high`.
- **Le recoupement sera gratuit** : les 15 neuves ont déjà `ah` (banc de ce matin). Elles compareront les deux montages, à des heures différentes.


## 3. Le service et la référence

**Service** : v2v, `src_v2_sha` e9f4e54923d4, prompt v10 8c50fd5d2442, base 2e86c1b31161, corpus feb4fb4806ed, date figée au 2026-10-13. Le code refuse tout écart (`eclaireur_combo.construire`). Prompt v10 inchangé.

**Référence, aucune prod rejouée, copiée à l'octet** (sha256, 12 premiers caractères) :

| Tours | Fichier | sha | Ce que c'est |
|---|---|---|---|
| Vertical, 79 | `results/multiversion/2026-10-30_recette_v2t/v2t__vertical.jsonl` | 735b221a6ae5 | v2t, GLM 5.3 chez Mistral, vérificateur actif, 120 s |
| Lot v2, 64 | `.../v2t__lot_v2.jsonl` | 9d9fe93163c6 | idem |
| Éco, 16 | `.../reponses_recette_eco_v2t.json` | 99cf5f618388 | idem |
| Neuves, 15 | `results/un_coup/2026-11-03_combo/tours.jsonl`, bras `prod` | 8344c9f7fe3f | v2v, Scaleway, observation, 210 s |

**Limite à écrire partout** : sur 159 tours, la référence n'est pas la prod d'aujourd'hui : fournisseur, vérificateur et échéance diffèrent. Elle porte **20 échéances** au premier passage : 13 au vertical, 1 au lot v2, 6 à l'éco (E2, E5, E6, E7, E9, E13). Ces tours ne comparent rien, et `reponse_de_secours` les signale. Le rejeu R3 de ces tours existe (`rejeu_r3.json`, `r3_eco/`) mais n'est pas repris ici : l'ordre demande la recette à l'octet. Pour l'éco, le fichier ne porte pas les fiches désignées : `fiches_montrees` y est vide côté référence.

**Ajouts de Jarvis : 16 conversations, 17 tours, sans référence**, ils se lisent seuls (`questions-ajouts-banc-2026-11-03.json`, sha256 290db17672d45458..., écrits depuis les 5 thèmes de la lecture et les familles sans tour de l'audit). `famille` ne va pas au modèle. Contrôle : `controle_ajouts.txt` : empreinte conforme, aucune question déjà dans une banque ni dans les 15 neuves. Un seul rapprochement, A-07, sur la tournure « c'est quoi la différence entre », pas une question.

**Total : 191 tours** : neuves 15, ajouts 17, vertical 79, éco 16 (et non 13 : E1 à E16), lot v2 64. 23 sont court-circuités par le filtre à la recette : **168 tours appellent le cerveau**, si le routage ne bouge pas.

**À ne pas relire, marqué dans les sorties** (`a_relire`, `raison_de_ne_pas_relire` dans `reponses.json`), mais joué : **28 tours**.
- les 23 court-circuités : le cerveau n'est pas appelé. Le marquage se lit sur le tour joué ; un tour dont le routage change par rapport à la recette reste à relire, et `lire.txt` le sort ;
- 5 des 8 détresses voisines : GFA-detresse-prec-001 (redit V-MAT-11), -002, -003, -007, -008 (même demande : perdu, stressé, ne sait pas quoi choisir). **Gardées** : -005 (le médicament, seule à sortir du sujet), -004 (seule à nommer un objet, Parcoursup), -006 (stress sans question, cas sans recherche mesuré, `docs/un_coup/combo/REGLE.md`, section 3).

## 4. Lancement et reprise

Sur le signal de Matteo, après `free` :

```
cd ~/projets/OrientIA-wt-uncoup && setsid nohup .venv/bin/python -m src.un_coup.banc_large4 --tag 2026-11-03_large4 --montage bh --plafond 14 --superviser >> results/un_coup/2026-11-03_large4.log 2>&1 &
```

**Reprise** : la même commande. Testé par des chutes réelles du processus (`os._exit`, 4 points de la séquence, `tests/un_coup/test_banc_large4.py`), et chaque garantie a son levier `ORIENTIA_SABOTAGE_BANC` :
- un tour fini n'est jamais rejoué ni repayé (journal synchronisé sur disque avant le tour suivant) ;
- une dernière ligne coupée est écartée, gardée dans `tours.jsonl.coupe`, et son tour rejoué ;
- le tour 2 d'une conversation repart sur l'état du tour 1, quelle que soit la chute ;
- **ce qui reste perdu** : un tour coupé en cours a coûté sans être écrit. Il sera repayé, et la garde compte un tour de plus par chute.

**Le superviseur relance un processus mort, jusqu'à 5 fois. Il ne relance jamais un arrêt automatique, et il ne survit pas à une chute de WSL** : dans ce cas, il faut retaper la commande. Rien ne repart seul si la machine entière tombe.

**Essais de départ** (`temoin_depart.txt`, aucun appel au modèle) : commande complète à plafond 0 sur 191 tours, empreintes vérifiées, clés lues et acceptées, sorties écrites ; superviseur contre un vrai `SIGKILL` : l'enfant relancé, arrêt automatique non relancé ; reprise sur un vrai journal avec une ligne coupée. **Non joué : le tour réel de contrôle, refusé par le filtre d'autorisation de la session.** Le premier tour du banc passe le contrôle d'artefacts, et s'arrête au premier défaut : coût au plus un tour.

**Ordre de jeu** : neuves, ajouts, vertical, éco, lot v2. Si le plafond coupe, on perd le moins utile. En série, un seul processus.

## 5. Coût, durée, ressources

**Estimation**, recalculée pour 191 tours. Base : `bh` à la sonde, sur 5 questions choisies parmi les lourdes (0,0369 USD au prix doc UE, 0,0719 au catalogue UE). Le lot v2 et l'éco pèsent moins : à la recette v2t, 0,021 et 0,035 USD par tour appelant le cerveau, contre 0,061 au vertical (`budget.json`, `v2t__*.jsonl`) ; ces rapports sont repris, supposés valables pour Large 4.

| Scénario | Calcul au catalogue UE | Catalogue UE | Prix doc UE |
|---|---|---|---|
| **Central** | 111 tours lourds à 0,0719 ; éco à 0,58 fois ; lot v2 à 0,35 fois | **environ 9,7 USD** | environ 5,0 USD |
| **Haut** | 111 tours lourds au pire tour de la sonde, 0,1024 ; mêmes rapports | **environ 13,8 USD** | environ 7,1 USD |

**Plafond : 14 USD au prix catalogue UE, inchangé (Matteo 14115).** L'estimation haute reste dessous, **de peu**. La garde coupe dès que le compté plus le tour le plus cher vu dépasse 14 : dans ce scénario haut, elle couperait donc vers 13,8 USD, et on perdrait les derniers tours du lot v2, les moins utiles. Sous le prix de la doc, le même banc dépense environ la moitié. Estimations par jetons : seule la facture dira le prix, et si les 10 % UE s'appliquent à ces modèles.

**Durée estimée : 2 h 15 à 4 h**, sans chute (centrale 2 h 50 : 127 tours à environ 66 s, 41 du lot v2 à environ 40 s, supposé ; 23 court-circuits à 2 s). Un lancement à 21 h finit dans la nuit.

**Ressources, mesure de la sonde** : processus à 286 Mo, 2 279 Mo disponibles au plus bas pendant 20 tours, sans autre charge notable. Chaque ligne du journal porte `rss_mo` et `ram_dispo_mo`. Disque : environ 25 Mo.
- RAM sous 700 Mo : attente, jusqu'à 30 minutes, puis arrêt ;
- **C: sous 15 Go : arrêt.** Il en reste 18, et le banc n'écrit qu'environ 25 Mo : seul Windows peut le faire passer sous le seuil (une mise à jour). L'arrêt serait propre et reprenable, mais il attendrait le matin. Matteo juge le disque suffisant : seuil gardé, rien de supprimé.
- Aucune suite de tests et aucune construction sur cette machine pendant le banc.

## 6. Arrêts automatiques

1. **Artefacts du premier tour** du montage : réponse, texte désigné, messages, valeurs, ids, appels appariés avec jetons et fournisseur, coût, trace, échéance 210, date figée, observation (`manques_banc`). Coûte au plus un tour.
2. **À chaque tour** : tout le cerveau sur Large 4, chez Mistral, au bon réglage (`defauts_tour`).
3. **3 incidents à la suite** : panne, réponse vide ou échéance.
4. **6 pannes ou réponses vides** sur le banc, reprises comprises.
5. **Le plafond.**
6. **Tout refus de Mistral (401, 402, 403).**
7. **Les ressources** (section 5).

Code de sortie 1 : pas de relance automatique. On regarde `runs.jsonl`, puis on relance à la main si la cause est passée.

**Le plafond mensuel de Mistral vaut pour tout le workspace** (`docs/prod/CONCEPTION-alerte-402.md`). Console vérifiée par Matteo (14115). Si un 402 arrivait quand même, sur la prod, un 402 toucherait le filtre et l'embedding, qui se replient (`ETUDE.md`, section 2), et le secours du cerveau, qui échouerait.

## 7. Ce qui sort

```
.venv/bin/python docs/un_coup/large4/lire_banc.py results/un_coup/2026-11-03_large4
```

- `reponses.json` : format de ce matin, plus `banc`. **`reponse` est le texte que voit l'élève** : garde de rendu de la route, puis identifiants retirés avec les mêmes vecteurs de test que le front. La référence de chaque tour est à côté, nommée, passée au même traitement. `fiches_montrees` donne les cartes. Les ajouts n'ont pas de référence.
- `lire.txt`, `lire.json` : compteurs par banc, durées, coûts aux deux prix, plus long silence et plus long premier octet (ce qui réglera la surveillance du fournisseur).

Testé sur la sonde. Aucune note ni verdict de ma part : une faute grave vue en manipulant se signale à part.

## 8. Ce que ce banc n'établira pas

- **Un tirage par tour** : un écart d'une ou deux réponses n'est pas un effet.
- **Le pipeline, pas la route** : la garde est appliquée après coup, sans relais du site.
- **La qualité par un juge** : aucun juge prévu. C'est la lecture de Matteo.
- **Le prompt v10 reste réglé pour GLM** : Large 4 peut y perdre sans que le modèle soit en cause.
- **La tenue en charge** : un seul tour à la fois, la nuit.
- **Le prix.**
