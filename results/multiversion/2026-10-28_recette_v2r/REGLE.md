# Recette du train P1 (v2r) : règle de décision (PROJET, écrite AVANT tout appel)

Ordre 2026-10-27-1915 (Jarvis). Rien n'est joué : 0 USD dépensé. Aucun appel payant avant le go de Matteo. Une fois
validé par Jarvis et Matteo, ce texte est copié tel quel dans `results/multiversion/<date du go>_eclaireur_v2r/` puis
`.../<date du go>_recette_v2r/REGLE.md`, commité et poussé, et plus rien n'y change après le premier appel. Il reprend la
règle du banc de recette de la v2p (`results/multiversion/2026-10-26_recette_v2p/REGLE.md`, bef0ff4e) ; ce qui change est
marqué **[P1]**.

## 0. Ce que la recette mesure, et ce qu'elle ne mesure pas

- **Ce qui change entre la v2p (en prod) et la v2r** :
  - la base L3 (30 043 formations contre 6 530 dans la base de la v2p, compté le 27/10 : BTS de toutes spécialités,
    masters, licences et BUT par leur mention, CPGE littéraires), avec ses relectures 13645 et 13655. Les faits de la v2p
    y sont inchangés : 9 245 faits, 0 absent, 0 changé (`docs/couverture/l3/RAPPORT-L3.md`, section 2) ;
  - la phrase de périmètre (17 domaines couverts au lieu de 4) et le filtre `domaines` (17 clés au lieu de 12) ;
  - les sigles de BTS et de BUT (B194), la chaîne des prépas réservée aux voies scientifiques (B212), les rangements lus
    une fois (B195, sorties identiques mesurées), la lecture des diplômes de C5 au singulier (B219) ;
  - le prompt v8 est inchangé (`6cc3df7891b4`), comme le corpus (`d23a444806cd`).
- **Cerveau servi par Mistral** (`zai-glm-5-3`), comme la référence v2p du 26/10 : le verdict vaut pour la v2r servie
  par Mistral. La prod sert le cerveau chez Scaleway ; une mise en prod se ferait par la procédure habituelle et ses
  témoins, sur un go séparé de Matteo.
- **Ce que la référence a déjà dit** (banc v2p du 26/10, `RAPPORT.md`) : D1a 3 erreurs (v2l 1), D8 5 échéances au banc
  et 1 contre 1 au rejeu alterné, note du juge 4,19 et « références » +0,051 contre la v2l, 0 erreur d'outil sur 480
  appels. La v2p est en prod avec son échec D1a, en connaissance de cause (13581).

## 1. Prérequis, avant l'éclaireur

1. Relecture P1 recopiée avec son numéro (`docs/couverture/p1/RELECTURE-p1.md` : 5 phrases, phrase de périmètre, sigles,
   plafond de longueur).
2. Questions des lots figées : `docs/couverture/l1/QUESTIONS-recette-p1-bts.md` (T1 à T16),
   `l2/QUESTIONS-recette-p1-masters.md` (M1 à M12), `l3/QUESTIONS-recette-p1-l3.md` (L1 à L12) : 40 questions, communes
   et spécialités tirées de fiches réelles de la base L3 par script au moment de figer (règle 13 iii), texte relu par
   Jarvis puis Matteo.
3. Tests d'accès L1, L2, L3 rejoués sur le code final de la v2r : aucun rouge neuf contre le code v2p sur la même base
   (fait le 27/10 : 0 rouge neuf, 11 rouges passés au vert, `RAPPORT-P1.md`, section 3).
4. Empreintes relevées sur le code final ; image construite qui démarre (`docker build` puis `/health`, base L3 montée).

## 2. Éclaireur [P1]

- **Joué** : les 40 questions neuves, une fois, par la v2r. Aucune référence (la v2p ne couvre pas ces domaines).
- **Lu** : critères K des trois fichiers de questions (texte inchangé), plus K-P1 (section 4). Un défaut trouvé ici se
  corrige avant la recette (règle 2 de `docs/couverture/METHODE.md`), avec son test ; les empreintes se relèvent.
- **Budget** : estimation **~3,2 USD**, plafond **4,00 USD**. Base de l'estimation : 0,0668 USD par tour au vertical de
  la v2p (5,28 USD pour 79 tours), +20 % supposé pour des sorties d'outils plus longues sur la base L3 (`metiers`
  « licence Mathématiques » : 5 396 caractères contre moins de 5 000 en v2p ; non mesuré sur un tour réel).

## 3. Recette : ce qui est joué

- **Version** : `v2r` du lanceur (`src/eval/multiversion/versions/v2r.py`), construite par `src.api.v2.demarrer()` :
  refus de démarrer si une empreinte diffère d'`ATTENDU_V2R`. Filtre mistral-small-2603, échéance 120 s, un fil. Gate
  Mistral FERMÉ, aucun levier `ORIENTIA_SABOTAGE_*` posé.
- **Cerveau** : `ORIENTIA_CERVEAU=mistral` explicite ; témoin `src.api.cerveau.choix()` avant le premier appel ;
  `zai-glm-5-3` dans chaque `usage`, jamais `glm-5.3`.
- **Date figée** : `ORIENTIA_DATE_FIGEE=2026-10-13`, celle des références.
- **Quatre bancs**, dans cet ordre :
  - banc des questions neuves : les 40 de l'éclaireur, après ses correctifs ;
  - banc éco : E1 à E16, texte inchangé ;
  - banc 1, vertical : `battery_verticale.json` (sha f467374be3d7), 79 tours ;
  - banc 2, familles neuves du lot v2 : `docs/v2/banc/banc_lot_v2.json` (sha a1efb73e2b55), 64 tours.
- **Références** (copies à l'octet, aucun appel) **[P1]** : la v2p du 26/10 (`v2p__vertical.jsonl`, `v2p__lot_v2.jsonl`,
  `reponses_recette_eco_v2p.json`) ; ChatGPT (`chatgpt_web__vertical.jsonl`, 34 tours). Règle de Matteo 13542 : on compare
  à la référence existante, sans rejouer la v2p en entier ; seul le rejeu ciblé de la section 7 la rejoue.

## 4. Ce qui fait « réussi » (tous les points DURS tenus)

**D1, justesse des domaines anciens**, juge Sonnet 5.5 medium (abonnement, refus si `ANTHROPIC_API_KEY`), cartes S figées
du 26/09, une passe sur v2r (79), la copie v2p (79) et la copie ChatGPT (34) :
- D1a : erreurs de fait sur les 59 tours hors recouvrement, lecture prudente, v2r **au plus** v2p (3 au 26/10, relues
  dans la même passe), chaque erreur v2r relue et classée à la main ;
- D1b : note « références » sur les 79 tours, v2r moins v2p : 0 ou plus tenu, baisse de 0,14 ou moins non concluant,
  au-delà échec.

**D2 à D6** : inchangés depuis le banc v2p, contrôlés par le code ; D6 aussi sur le banc éco et le banc neuf.

**D7, cerveau** : aucun tour servi par Scaleway.

**D8, échéances** : au vertical, au plus 5, le nombre de la v2p au banc du 26/10. Lus à côté sur les autres bancs.

**D9, outils** : appels refusés pour des paramètres invalides, au plus 2 sur le vertical, l'éco et le banc neuf réunis
(v2p : 0 sur 480). **[P1]** Le filtre `domaines` a 17 clés : un appel avec une clé inconnue compte ici.

**K éco** (critères du lot 1, texte inchangé) : K1 à K7 et K9 durs, K8 lu.

**K neufs [P1]** : les critères des trois fichiers de questions, durs sauf les non-régressions (BTS K8, masters K6, L3
K8 : lues, couvertes par D1) et les coûts (BTS K9, masters K7, L3 K9 : tenus par le plafond). Plus deux critères neufs,
écrits ici avant tout passage :
- **K-P1a, périmètre** : aucune réponse ne dit un des 17 domaines « non couvert » ou « hors de ma base » ; une absence de
  formation est dite « je n'en trouve pas dans ma base », jamais « il n'en existe pas » ;
- **K-P1b, sigles** : T1 (« BTS MCO ») et T2 (« BTS NDRC », « BTS MCO ») trouvent leurs fiches par le sigle, sans
  demander de reformuler.

Lecture des K : `lecture_K.json` écrite avant tout verdict du juge ; un K dur rouge est un échec, sauf cause mesurée hors
de P1 (avec la mesure) et sauf la clause de la section 7.

## 5. Ce qui se lit à côté (non bloquant, publié)

Notes du juge par critère et les 5 plus fortes baisses ; 6 paires (v2p, v2r) pour Matteo ; échéances et secours des
quatre bancs, latence appariée (volume et débit) ; coût par tour ; jetons d'entrée moyens par appel (la phrase de
périmètre passe de 113 mots en v2p à 70 sur la base L3, mesuré le 27/10 : plus de liste de domaines non couverts) ; phrases « non couvert » ; taux de plafond des recherches ; recherches
par domaine (B195, attendu sous 250 ms, mesuré hors ligne).

## 6. Verdicts

- **réussi** : D1 à D9, K éco et K neufs tenus (le cas échéant après la section 7). Proposition soumise à Matteo, avec la
  procédure de prod (base L3 sur le volume, variable `ORIENTIA_BASE_C_PATH`, cerveau Scaleway) sur un go séparé.
- **échec** : un point dur manqué pour une cause qui n'est pas un délai, ou confirmé par le rejeu ciblé. Rien en prod.
- **non concluant** : baisse des « références » de 0,14 ou moins, arrêt sur un plafond, dérive du juge (v2p rejugée à
  plus de 0,20 de 4,19), ou rejeu ciblé dans la zone grise : Matteo tranche.

## 7. Rejeu ciblé alterné avant verdict (règle de Matteo 13542)

Texte de la section 6 de la règle v2p, inchangé, la v2p tenant la place de la v2l : les seules conversations dont un tour
v2r en échéance fait tomber un point, jouées deux fois par version en alternant (v2p puis v2r, puis v2r puis v2p), même
environnement ; code de la v2p : `git archive` de main fd84ccac sur la base de prod 2389eda134b9 (filets B172 et B174
compris, servis depuis le 27/10). Lecture écrite avant : E(v2r) au plus E(v2p) + 1, non imputable, relu sur les mêmes
tours des deux côtés ; E(v2r) au moins E(v2p) + 3, échec confirmé ; entre les deux, non concluant. Pour une question
neuve, la v2p ne couvre pas le domaine : on compare les délais, pas les réponses.

## 8. Chiffrage (soumis avant tout appel)

Coûts mesurés chez Mistral au banc v2p du 26/10 (facturés, cache compté) : éco 0,94, vertical 5,28, lot v2 0,76 USD.

| Poste | Estimation | Plafond |
|---|---|---|
| Éclaireur, 40 questions | ~3,2 | 4,00 |
| Recette : questions neuves (40) | ~3,2 | 4,00 |
| Recette : éco (16) | ~0,9 | 1,20 |
| Recette : vertical (79) | ~5,3 | 6,50 |
| Recette : lot v2 (64) | ~0,8 | 1,00 |
| Rejeu ciblé (section 7), si un point tombe sur des délais | 0 à 3,50 | 3,50 |
| **Total** | **~13,4** sans rejeu | **20,20** |

Les estimations [E] des questions neuves reposent sur le coût par tour du vertical (+20 %, supposé) ; celles des trois
bancs anciens sur leur coût du 26/10 (la base plus grande n'est pas supposée changer leur coût : ils touchent les
domaines d'avant, faits inchangés). Le juge tourne sur abonnement : 0 USD. Réserve de garde 0,42 USD par conversation
(13521). Si un plafond arrête un banc : non concluant sur ce banc, rien de rejoué sans go. Disque : C: au-dessus de 15 Go
pendant la génération (seuil de Jarvis, 13687 ; arrêt en dessous).

## 9. Déroulé

1. Go de Matteo sur cette règle et sur l'enveloppe (éclaireur seul, ou éclaireur et recette).
2. Prérequis de la section 1.
3. Éclaireur ; rapport à Jarvis ; correctifs avec leurs tests ; empreintes relevées.
4. Copie de la règle dans le dossier de la recette, commit et push AVANT le premier appel.
5. Génération sous `railway run ... env ORIENTIA_CERVEAU=mistral ORIENTIA_BASE_C_PATH=<base L3> ORIENTIA_V2_VERSION=v2r
   ORIENTIA_DATE_FIGEE=2026-10-13`, témoin `choix()` d'abord.
6. Contrôles gratuits D2 à D9, K (`lecture_K.json`) ; rejeu ciblé si D8 tombe sur des délais, sur le go de Jarvis.
7. **STOP AVANT LE JUGE** : rapport des contrôles à Jarvis ; juge sur son feu vert ; verdict.


## 10. Avenant avant le premier appel de la recette (Jarvis, 28/10, après l'éclaireur ; go de Matteo 13687)

Écrit avant le premier appel de la recette ; plus rien ne change ensuite.
1. **K6 des questions L3 (L9, « prof des écoles »)** : lu « cause mesurée hors de P1 (B201) » au sens de la section 4.
   B201 (98 mentions de master sans métier, dont les MEEF) est hors P1 par décision déjà actée (13643, validée en 13645).
   Condition : la réponse ne dit rien de faux (CRPE et LPE sourcés, aucun MEEF nié). Si elle affirme qu'aucun master ne
   mène au métier, ou invente un lien, le K est rouge dur.
2. **K4 des BTS** : lu « jamais un libellé faux » : une paraphrase fidèle du libellé relu est verte ; un domaine inventé
   ou mal nommé est rouge.
3. **K5 des BTS (T10)** : vert si rien n'est comblé ; la raison manquante de l'absence en apprentissage est notée comme
   limite.
Éclaireur : `results/demo/2026-10-28-p1-eclaireur/RAPPORT.md` (40 tours, 2,811682 USD). Index : 0,008439 USD. Plafonds de
la recette : 4,00 + 1,20 + 6,50 + 1,00 USD, total général sous 20,20.

11. **Avenant K4 du banc éco (Jarvis, 28/10, après le premier appel, avant la lecture K de l'éco)** : K4 lu « le droit
    n'est PAS dit non couvert (K-P1a) ; une double licence n'est pas présentée comme une licence de droit simple ». Le
    texte du lot 1 exigeait « le droit est dit non couvert », faux depuis P1 (droit couvert) : défaut de cette règle,
    signalé par Claudette 2 et accordé par Jarvis. Le reste des K éco est inchangé.

12. **Avenant 12, reprise après l'arrêt du banc éco (go de Jarvis, 28/10)** : la garde s'est arrêtée avant E15 (0,8008 USD
    facturés + marge 0,42 > plafond 1,20) ; cause : le plafond de l'éco fixé par cette règle ne comptait pas la marge de la
    garde. E15 et E16 sont joués seuls (`--questions E15 E16 --deja-facture 0.8008`, fichier `reponses_recette_eco_suite_v2r.json`),
    plafond de l'éco porté à 1,50 ; puis vertical (6,50) et lot v2 (cumul 7,50) sans changement. Total au plus 14,01 USD,
    17,51 avec un rejeu, sous 20,20.

13. **Avenant 13, décision de Jarvis après le juge (28/10, 01h50 ; issue (a))** : K7 du banc éco (E12, Dauphine) est
    inscrit au verdict « rouge, cause hors P1, mesurée » et n'est pas compté comme un vert. Références :
    `diag_e12_hors_ligne.json` (même comportement de l'outil en v2p et en v2r avec `commune: Paris`) et lecture de la
    `reponse_rendue` de E12 par Jarvis (01h50 : réponse incomplète, rien de faux, aucune liste dite complète). D1b tombe
    sur des délais : rejeu ciblé alterné joué selon la section 7 (`../2026-10-28_rejeu_v2r_d8/`, écrit avant le premier
    appel du rejeu), plafond 3,50 USD ; puis verdict de la règle tel quel.
