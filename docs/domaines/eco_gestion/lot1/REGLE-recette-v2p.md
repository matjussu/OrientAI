# Banc de recette v2p (éco-gestion + liste d'outils compactée) : règle de décision (projet, écrite AVANT tout appel)

Ordre 2026-10-26-1800 (Jarvis), option A de Matteo (13542-13543) : la liste d'outils compactée (L2) du lot vitesse est
intégrée à l'éco, et un seul banc juge l'ensemble. Règle de Matteo pour les bancs (13542) : on compare à la référence
existante (v2l du 13/10), sans rejouer la prod en entier ; si un point dur tombe sur des délais, rejeu ciblé alterné des
seules questions en cause avant de conclure (section 6). Une fois validé par Jarvis, ce texte est copié tel quel dans
`results/multiversion/<date du go>_recette_v2p/REGLE.md`, commité et poussé, et plus rien n'y change après le premier
appel. Il reprend les règles des bancs v2n (`results/multiversion/2026-10-26_recette_v2n/REGLE.md`) et v2o
(`results/multiversion/2026-10-26_recette_v2o/REGLE.md`) ; ce qui change est marqué **[v2p]**.

## 0. Ce que ce banc mesure, et ce qu'il ne mesure pas

- **Ce qui change entre la v2l (en prod) et la v2p** : le domaine économie-gestion du lot 1 (base neuve, consigne v8 dont
  seule la phrase de périmètre change, outils de l'éco), les décisions de Matteo 13521 (insertion des masters éco
  validée, référence de dérive complète), et la liste d'outils compactée L2 (mêmes textes, environ 2 800 jetons d'entrée
  de moins par appel). Le plafond avec repli (L3) est codé mais **éteint** (`PLAFOND_ACTIF = False`), comme au rejeu
  ciblé du lot vitesse.
- **Cerveau servi par Mistral** (`zai-glm-5-3`), comme la référence v2l : le verdict vaut pour la v2p servie par Mistral.
  La prod sert le cerveau chez Scaleway ; une mise en prod se ferait par la procédure habituelle et ses témoins, sur un
  go séparé de Matteo.
- **Ce que les bancs précédents ont déjà dit**, pour lire celui-ci :
  - v2n (éco sans L2, 26/10) : échec sur D1a, 2 contre 0 (une erreur du modèle seul, diagnostiquée hors ligne ; un
    secours vide) ; 6 échéances au vertical dont 4 secours, contre 2 dont 0 pour la v2l ;
  - v2o-L2 (L2 sans l'éco), rejeu ciblé alterné du 26/10 : 3 échéances contre 6 pour la v2l jouée le même après-midi sur
    les mêmes 16 tours ; 0 erreur d'outil sur 399 appels.
  - Les délais dépassés varient beaucoup d'une passe à l'autre chez Mistral (B150) : c'est pourquoi la règle prévoit le
    rejeu ciblé (section 6) avant tout verdict qui reposerait sur eux.

## 1. Ce qui est joué

- **Version** : `v2p` du lanceur (`src/eval/multiversion/versions/v2p.py`), construite par `src.api.v2.demarrer()` :
  refus de démarrer si une empreinte diffère d'`ATTENDU_V2P`. Relevé du 26/10 sur l'arbre fusionné : code
  `1fdc4860dbb1`, prompt v8 `6cc3df7891b4`, corpus `d23a444806cd`, base `2389eda134b9` (canonique `1fe4c7040102`, reconstruite le 26/10 avec 13521 : contre la base du lot
  2e84c02478c2, seuls changent 1 829 liens et 1 111 insertions, rien d'autre au diff table par table) ;
  relevé final juste avant le run. Filtre mistral-small-2603, échéance 120 s, un fil. Gate Mistral FERMÉ, aucun levier
  `ORIENTIA_SABOTAGE_*` posé.
- **Cerveau** : `ORIENTIA_CERVEAU=mistral` posée explicitement (sans elle, `railway run` hérite de `scaleway`). Témoin
  AVANT le premier appel de chaque lanceur, gratuit : `src.api.cerveau.choix()` rend `actif = mistral`, `anomalie =
  None`. Témoin APRÈS chaque tour : `usage` porte `zai-glm-5-3`, jamais `glm-5.3`.
- **Date figée** : `ORIENTIA_DATE_FIGEE=2026-10-13`, celle de la référence ; relue dans la trace de chaque tour.
- **Trois bancs**, joués dans cet ordre :
  - banc éco : les 16 questions E1 à E16 de l'éclaireur du 22/10, texte inchangé (lanceur du banc v2n, version v2p) ;
  - banc 1, vertical : `battery_verticale.json` (sha f467374be3d7), 57 conversations, 79 tours ;
  - banc 2, familles neuves : `docs/v2/banc/banc_lot_v2.json` (sha a1efb73e2b55), 63 conversations, 64 tours.
- **Budget [v2p]** : plafond dur **8,00 USD** facturés pour les trois bancs, plus **3,50 USD au plus** pour le rejeu
  ciblé de la section 6, soit 11,50 au plus, dans le budget du lot éco (22 USD, 9,159663 dépensés, 12,840337
  restants). Réserve de garde **0,42 USD** par conversation (décision de Matteo 13521, B92 : 0,336101 x 1,25).
- **Références** (copies à l'octet, aucun appel) : v2l = `v2l__vertical.jsonl` et `v2l__lot_v2.jsonl` du banc du 13/10 ;
  ChatGPT = `chatgpt_web__vertical.jsonl` (34 tours, 25/09). Pour le banc éco, à côté seulement : les réponses de la v2n
  chez Mistral du 26/10 (`reponses_recette_eco_v2n.json`).

## 2. Juge (vertical seulement)

Agent `juge-aveugle`, Sonnet 5.5 (`claude-sonnet-5-5`), effort medium, une passe, sur abonnement (refus si
`ANTHROPIC_API_KEY` présente), cartes **S** figées du 26/09, consigne de nommage, graine `recette-v2p-<date du go>`. Jugés
dans la même passe : `v2p` (79), la copie `v2l` (79), la copie `chatgpt_web` (34), soit 192 tâches. Gel des réponses
jugées (`GEL_JUGE.json`) avant la préparation du juge. Limites, écrites avant : la marge de 0,14 a été mesurée sur Opus
low ; le bruit de Sonnet medium n'est pas mesuré ; les cartes ne couvrent pas l'éco (le banc éco est lu par ses
critères K).

## 3. Ce qui fait « réussi » (tous les points DURS tenus)

**D1, justesse des domaines anciens**, lecture S, même passe : erreurs de fait sur les 59 tours hors recouvrement,
lecture prudente, v2p **au plus** v2l, chaque erreur v2p relue et classée à la main (P2) ; note « références » sur les
79 tours, v2p moins v2l : 0 ou plus tenu, baisse de 0,14 ou moins « non concluant », baisse de plus de 0,14 échec.

**D2, D2bis, D3, D4, D5, D6** : inchangés depuis le banc v2l, contrôlés par le code ; D6 aussi sur le banc éco.

**D7, cerveau** : aucun tour servi par Scaleway (`glm-5.3` absent de tous les `usage`). Un tour sans aucun appel abouti
(échéance avant la première réponse) ne porte aucun modèle : il compte en D8, pas en D7 (décision de Jarvis du 26/10 au
banc v2n).

**D8, échéances** : au vertical, le nombre de tours qui atteignent l'échéance (`trace.echeance`) est au plus celui de
la v2l sur les mêmes 79 tours (2 au banc du 13/10 : V-INF-07.0, V-SAN-09.0). Au lot v2 et au banc éco : lus à côté.

**D9, outils après la compaction** : appels d'outil refusés pour des paramètres invalides, au plus 2 sur le vertical et
le banc éco réunis. Mesure qui fonde le seuil : 0 sur 399 au banc v2o (L2 seule), 0 sur 390 en v2l, 0 sur 399 en v2n.

**K, banc éco** (critères de `RAPPORT-lot1.md`, section 7, texte inchangé ; `lecture_K.json` écrite avant tout verdict
du juge) : points durs K1, K2, K3, K4, K5, K6, K7, K9 ; K8 lu, non bloquant (B139, antérieur au lot) ; un K dur rouge est
un échec, sauf si sa cause est mesurée hors du lot (avec la mesure), et sauf la clause de la section 6.

## 4. Ce qui se lit à côté (non bloquant, publié)

(a) notes du juge par critère et les 5 plus fortes baisses ; (b) lisibilité contre la v2l ; (c) 6 paires (v2l, v2p)
pour Matteo, graine `paires-v2p-<date du go>` ; (d) familles neuves, lecture humaine ; (e) échéances et secours des trois
bancs, latence appariée décomposée en volume produit et débit (la méthode du banc v2n), débit par appel ; (f) coût par
tour, facturé et au tarif plein, et jetons d'entrée moyens par appel (attendu : environ 2 800 de moins qu'en v2n) ; (g)
phrases « non couvert » dans les domaines anciens ; (h) taux de plafond des recherches ; (i) année de rentrée.

## 5. Verdicts

- **réussi** : D1 à D9 et les K durs tenus (le cas échéant après la section 6). Proposition soumise à Matteo, avec la
  procédure de prod chez Scaleway sur un go séparé.
- **échec** : un point dur manqué pour une cause qui n'est pas un délai, ou confirmé par le rejeu ciblé. Rien en prod.
- **non concluant** : baisse des « références » de 0,14 ou moins, arrêt sur le plafond de budget, dérive du juge (v2l
  rejugée à plus de 0,20 de sa note du 13/10, 4,23), ou rejeu ciblé dans la zone grise (section 6) : Matteo tranche.

## 6. Rejeu ciblé alterné avant verdict (règle de Matteo 13542)

**Quand.** Après les contrôles du code et avant le juge pour D8 ; après le juge pour D1 et les K. Un point dur « tombe
sur des délais » si, une fois retirés les tours de la v2p qui ont atteint l'échéance, il serait tenu : D8 manqué ; D1a
dont au moins une des erreurs comptées est un tour en échéance ou en secours ; D1b qui passerait de « échec » ou « non
concluant » à « tenu » sans ces tours ; un K dur rouge sur un tour en échéance. Un point dur manqué pour une autre cause
ne passe pas par le rejeu : il fait l'échec.

**Quoi.** Les seules conversations en cause : celles des tours de la v2p en échéance qui font tomber le point (une
conversation entière : un tour .1 exige son tour .0). Chacune jouée **deux fois par version, v2l et v2p, en alternant**
conversation par conversation (v2l puis v2p, puis v2p puis v2l), comme au rejeu du lot vitesse
(`results/multiversion/2026-10-26_rejeu_v2o_l2/jouer_rejeu.sh`), même environnement que le banc, un seul registre de
budget, plafond 3,50 USD. Les questions éco sont jouées aussi par la v2l, qui ne couvre pas l'éco : on y compare les
délais, pas les réponses. Le code de la v2l : `git archive` de main b6e512e1 sur la base de prod 8f1827b322de.

**Lecture, écrite avant.** E = tours à l'échéance sur les tours visés, sommés sur les deux passes.
- **Délais non imputables à la v2p** : E(v2p) au plus E(v2l) + 1. Le point dur est alors relu sans les tours en
  échéance de la v2p au banc, **sur le même ensemble de tours des deux côtés** (amendement de Jarvis du 26/10) : les
  tours retirés de la v2p sont retirés aussi de la v2l pour D1a et D1b, et l'effectif comparé est publié (par exemple
  « 59 - n tours ») ; D8 tenu ; K relu sur le tour rejoué par la v2p sans échéance s'il existe. Le verdict suit cette
  relecture, publiée avec la lecture d'origine.
- **Délais imputables** : E(v2p) au moins E(v2l) + 3 : échec confirmé.
- **Entre les deux** : non concluant, Matteo tranche.
Limite, dite avant : deux passes sur peu de tours ; un écart de 1 ou 2 échéances est dans le bruit (diagnostic v2m,
`docs/v2/mesures/DIAGNOSTIC-echeances-v2m.md` : deux passes du même code, 6 échéances chacune, 2 tours communs sur 10).

## 7. Chiffrage (soumis avant tout appel)

Coûts mesurés chez Mistral (facturés, cache compté) : banc v2n du 26/10, éco 0,704179, vertical 5,342973, lot v2
0,796927, soit 6,844079 USD. L2 retire des jetons d'entrée surtout servis en cache chez Mistral : au rejeu de la v2o-L2,
pas de baisse lisible de la facture (RAPPORT du lot vitesse). Estimation [E] : **~6,9 USD** pour les trois bancs,
plafond **8,00** (+16 %) ; rejeu ciblé au plus **3,50** (au rejeu de la v2o, 19 tours par version, 3,56 USD). Total au
plus 11,50 USD, sous les 12,84 restants du lot. Si le plafond arrête un banc : « non concluant » sur ce banc, rien de
rejoué sans go.

## 8. Déroulé

1. Go : Matteo 13542-13543 (banc), 13553 (banc éco chez Mistral) ; texte relu et validé par Jarvis le 26/10 (relecture de
   ce80bf6f), avec l'amendement de la section 6 (mêmes tours des deux côtés), 2 passes et v2l sur l'éco pour les délais validés.
2. Copie dans `results/multiversion/<date du go>_recette_v2p/` avec les références à l'octet et le lanceur éco ; commit et
   push AVANT le premier appel ; C: au-dessus de 10 Go (seuil de la génération, décision de Jarvis du 26/10).
3. Génération sous `railway run ... env ORIENTIA_CERVEAU=mistral ORIENTIA_BASE_C_PATH=<base v2p> ORIENTIA_V2_VERSION=v2p
   ORIENTIA_DATE_FIGEE=2026-10-13`, témoin `choix()` d'abord : banc éco, puis vertical et lot v2
   (`python -m src.eval.multiversion run --version v2p --plafond-mistral <8,00 moins l'éco> --reserve-mistral 0.42`).
4. Contrôles gratuits D2 à D9, K (`lecture_K.json` avant le juge) ; si D8 tombe sur des délais, rejeu ciblé (section 6)
   sur le go de Jarvis.
5. **STOP AVANT LE JUGE** : rapport des contrôles à Jarvis ; juge sur son feu vert ; puis, si D1 ou un K tombe sur des
   délais, rejeu ciblé avant le verdict.
